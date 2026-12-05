# L — Package structure and generic backend boundary

**Status:** proposed detailed design, documentation only.  
**Reviewed source:** accepted integration commit of S97, DEV `9956a0bac933980c0505c434eaac86f4c48a7cd4` (PR #474 merged). Earlier audit and A–E specifications used S96. This review concerns package ownership and dependency boundaries; it is not a full requalification or reconciliation of the A–E behavioral contracts.  
**Related:** [Implementation handoff](README.md), [Operations](01-operations.md), [Backend](02-backend.md), [Geometry](03-geometry.md).

## 1. Review result

The public API has a reasonable domain taxonomy, but the code tree only follows it consistently for simple primitives. Composite modeling operations are dispersed and the directory structure reinforces central Shape/ShapeIR/ShapeTranslator ownership. The original OO audit addressed behavior, but did not yet specify the whole package taxonomy or the common-backend boundary.

Inventory at the reviewed commit: 186 Python files in src/forge, of which frontend 41, IR 41, shared 14, top-level application/compiler 10, general backend 6 (including package init), SolidCraft adapter 68 and Mitcad adapter 6. API/modeling contains 146 non-category YAML files, including geometry vocabulary. These counts describe the tree, not quality or capability.

| Domain | API | Frontend today | IR today | SolidCraft translation today | Finding |
| --- | --- | --- | --- | --- | --- |
| 2D primitives | primitives2d | primitives2d | primitives2d | translators/primitives2d | Good domain alignment; Path is normalized to Contour, intentionally not a duplicate translator per constructor |
| 3D primitives | primitives3d | primitives3d | primitives3d | translators/primitives3d | Good for Box/Cylinder/Cone/Sphere/Torus; Tube/TaperedBox are compositions; Hole has neutral/native operation in other places |
| Body / Shape2D | body, shape2d | primitives3d/shape.py, primitives2d/shape.py | shape.py and profile types | translators/shape.py, naming, face helpers | Shape is not a primitive; common body behavior is mixed with primitive constructors |
| Booleans | booleans | Shape methods | BooleanIR in shape.py | _apply and _realize_geometry in translators/shape.py | No explicit family owner; repeated relation knowledge |
| Features | features | features/feature.py; primitives3d/plastic.py; loft.py; sketch/shape methods | shape.py; primitives3d/plastic.py; extrude.py, loft.py, revolve.py | flat translators/plastic.py, extrude.py, loft.py, revolve.py, shape.py | Inconsistent homes for Boss, shell, edge modifiers, patterns and sketch-based solid operations |
| Sketch | sketch | sketch.py | sketch.py, sketch_pattern.py, profile_selection.py | sketch.py, sketch_pattern.py, sketch_grid.py | Cohesive concept, spread across several flat modules |
| Transformations | transformations | transformations/rotation.py, Shape methods | shape.py, pose.py | shape.py, datum.py, native transform commands | Most behavior hidden in large Shape files |
| Components | components | components/component.py, components/parameters.py | component.py, assembly_placement.py | backend.py, commands/component.py | S97 extends components; ownership/collaboration is distinct from material geometry |
| Parameters / math | parameters, cadmath | parameters.py, root cadmath.py | parameter.py, scalar.py, parameter_units.py, dimensions.py | translators/parameters.py | Neutral expression algebra should not depend on feature class lists |
| Geometry vocabulary | geometry | shared/geometry, axis_line.py, public aliases | shared/geometry, Face/Reference in shape.py | adapter face/edge/datum resolution | Shared value types, authored references and observed native topology must remain separate |

Examples of intentionally asymmetric paths: frontend TaperedBox uses existing extrude/join IR; Tube uses profiles/extrusion; Path2D and Polygon2D normalize to ContourIR; body and sketch pattern have distinct semantics. Do not invent TaperedBoxIR or a native TaperedBoxCommand to make the tree look symmetrical.

### General backend assessment

The logical separation is mostly correct. The backend package's root currently contains:
- __init__.py: Backend ABC and BodyMeasurement, ExecutionResult, ComponentResult, OccurrenceResult, PlacementResult.
- execution.py: generic BodyExecution[BodyHandle, FeatureHandle] and live/result bookkeeping.
- references.py: common selection from normalized ObservedFace values, not raw native face schemas.
- transport.py: Connector and ProcessConnector, no CAD commands.
- mcp_session.py: MCP envelopes, negotiation, IDs, notifications and trace; no concrete runtime startup.
- stub_connector.py: exact scripted transport replay, not fake CAD.

The two adapters each import these shared services. SolidCraftSession selects MCP 2025-06-18 and SolidCraftConnector adds --headless/--allow-path; MitcadSession selects MCP 2025-11-25 and interprets structuredContent while MitcadConnector supplies --workspace. These engine-specific differences are correctly local. SolidCraft faces.py and Mitcad topology.py normalize their own native observations before using shared selection. Forge.configure_backend accepts the abstract contract and the top-level Forge object does not select a concrete CAD engine. The CLI is the composition point where concrete selection is permitted.

Remaining problems:
1. General contracts and infrastructure are only identifiable by their position at the root of backend/, not an explicit package boundary. General contract definitions live in __init__.py; SolidCraft has compatibility aliases for shared Connector/StubConnector. There is no separate location in which a newcomer can immediately find the general backend.
2. General backend/references.py: local_owner_orientation repeats a list of concrete neutral operation types and re-implements authored frame traversal. This is not a SolidCraft import leak, but it is misplaced authored geometry policy. A/D1 must centralize authored orientation in neutral IR. Common backend should retain normalized observed selection only.
3. Generic result DTOs currently carry string body identities, int component/occurrence handles and default parent=0. Backend ABC otherwise uses abstract model and lifecycle contracts. The integer/sentinel assumptions reflect current implementations, not a proven universal identity convention. Preserve public DTOs for compatibility now; do not extend these assumptions into new generic algorithms. Internal common state uses opaque hashable handles; adapter-owned physical identity mapping and root sentinel normalization stay at adapter boundary. An outward DTO change requires its own approved design and compatibility review, not a junior developer decision.
4. MCP session and process transport are optional common services, not requirements for all future CAD adapters. Backend ABC does not depend on either. Keep in-process/embedded connector SolidCraft-specific until another adapter demonstrates actual reuse. Do not promote a SolidCraft command, plan, raw response validator or native geometry workaround into generic backend merely to reduce duplication.
5. The static architecture test enumerates every file and allowed import, but the hierarchy rule is mostly implicit in that list. Its existing test named engine_has_no_concrete_geometry_dependency also includes the SolidCraft backend (appropriate no-primitive-dispatch constraint, but different from generic engine ownership). Add explicit layer and adapter-boundary assertions while retaining the exact per-file allowlist.

## 2. Target layout

The API taxonomy is the semantic organizing principle. Use the same names for shared modeling domains wherever there is substantive code. A family can be a file rather than a directory when small. Do not create empty packages, forwarding layers for internal convenience, or classes whose only purpose is file symmetry.

Keep `api/modeling/` and existing IDs unchanged. tools/src/forge_dev_tools/modeling_api.py derives operation IDs from relative YAML paths and rejects mismatches. Moving YAML files would change public IDs, category anchors, bindings and evidence links. The existing api-bindings.yml already maps public operations to Python symbols and evidence; extend that source of truth when moving implementation paths. No second parallel API registry. Geometry vocabulary YAML has a separate loader; it is not a normal operation list. Existing documented Hole family remains under primitives3d; plastic family remains under features.

~~~text
api/modeling/                        # public language contract; existing IDs
    body/       shape2d/
    booleans/   features/
    primitives2d/   primitives3d/
    sketch/     transformations/
    components/ parameters/
    geometry/   cadmath/

src/forge/
    __init__.py                     # public imports/aliases, no geometry logic
    forge.py                        # application lifecycle, injected Backend
    model_compiler.py ...           # existing compiler/loaders, not CAD adapter
    frontend/
        body/                       # Shape, shared body authoring behavior
        shape2d/                    # Shape2D, common profile behavior
        primitives2d/               # constructor families, path normalization
        primitives3d/               # constructors, including Hole family
        booleans.py                 # only if substantial shared authoring behavior
        features/                   # plastic, loft, named feature, operation authoring
        sketch/                     # Sketch and its authoring objects
        transformations/
        components/
        operations.py               # internal generic applied operand contract (A)
        parameters.py ...           # small domain modules remain modules
    ir/
        body/                       # ShapeIR and body metadata/operations
        primitives2d/
        primitives3d/
        booleans.py                 # BooleanIR, neutral relation validation
        features/                   # extrusion, revolve, loft, plastic, shell, edges, patterns
        sketch/                     # sketch, patterns, profile selection
        transformations/            # move/rotate/mirror/attachment/alignment IR
        components/                 # definitions, occurrences, placements
        operations/                 # shared neutral lineage/datum/origin contracts
        parameter.py ...            # existing scalar and dimension owners
    backend/
        __init__.py                 # stable public Backend/result exports
        core/                       # general backend ONLY; no concrete adapters
            contracts.py
            execution.py
            references.py
            transport.py
            mcp_session.py
            stub_connector.py
        solidcraft/                 # complete SolidCraft-specific adapter
            __init__.py
            backend.py
            connector.py / session.py / embedded_connector.py
            commands/               # native vocabulary; not API taxonomy
            translators/
                plan.py / shape.py # B: local native planning coordinator
                primitives2d/
                primitives3d/
                booleans.py
                features/           # grouped native feature lowering
                sketch/             # sketch/profile lowering
                transformations.py  # B transform lowering
                parameters.py
            results.py              # C: SolidCraft response schemas/effects
            faces.py ...            # actual native observation/selection
        mitcad/                     # complete Mitcad-specific adapter
            __init__.py
            backend.py / plan.py / topology.py / session.py / connector.py
    shared/                         # diagnostics, logging, mathematical value types
~~~

Do not introduce a separate adapters/ nesting level. Existing imports `forge.backend.solidcraft` and `forge.backend.mitcad` stay canonical. Core is the explicitly named backend-neutral package. It does not own Forge's application lifecycle or an additional geometry planner. Mitcad remains small and is not required to mirror SolidCraft's file count or implement unqualified features. It uses the same neutral contract. No Mitcad feature expansion in this work.

## 3. Exact placement and migration map

Paths below are relative to src/forge. The final target is normative when approved. A–E specifications use existing filenames for locating code; apply the mappings at the listed stage, update the reviewed file references, and do not move a file twice to satisfy two documents. Proposed new B modules patterns/modifiers belong directly under translators/features, booleans and transforms at the indicated paths. Public methods stay on existing public class objects and delegate to their family owner as necessary.

| Existing / DSD proposed owner | Target owner | Stage |
| --- | --- | --- |
| frontend/primitives3d/shape.py | frontend/body/shape.py (same Shape facade) | L1a |
| frontend/primitives2d/shape.py | frontend/shape2d/shape.py (same Shape2D) | L1a |
| frontend/primitives2d/contour.py | keep (2D contour behavior, no second class) | retain |
| frontend/primitives3d/hole.py | keep (public Hole family) | A |
| frontend/primitives3d/plastic.py | frontend/features/plastic.py | L1b |
| frontend/loft.py | frontend/features/loft.py | L1b |
| frontend/features/feature.py | keep | A |
| frontend/sketch.py | frontend/sketch/sketch.py; package exports same existing symbols | L1c |
| frontend/operations.py (new A) | keep | A |
| frontend/axis_line.py, shared/geometry | keep (shared/neutral value vocabulary) | retain |
| ir/shape.py ShapeIR | ir/body/shape.py | L1a after A |
| ir/shape.py BodyCopyIR/BodyRenameIR | ir/body/operations.py | L1a |
| ir/shape.py Face/Reference | ir/body/references.py | D1/L1a |
| ir/shape.py BooleanIR | ir/booleans.py | L1b |
| ir/shape.py EdgeModifierIR/ShellIR | ir/features/edge_modifier.py, shell.py | L1b |
| ir/shape.py BodyPatternIR | ir/features/pattern.py | L1b |
| ir/shape.py BodyMoveIR/BodyRotateIR/BodyMirrorIR/AttachmentIR/AlignmentIR | ir/transformations/{move,rotate,mirror,attachment}.py (alignment shares attachment) | L1b/D1 |
| ir/primitives3d/plastic.py | ir/features/plastic.py | L1b |
| ir/primitives3d/hole.py | keep | A/E2 |
| ir/extrude.py, loft.py, revolve.py | ir/features/{extrude,loft,revolve}.py | L1b |
| ir/sketch.py, sketch_pattern.py, profile_selection.py | ir/sketch/{sketch,pattern,profile_selection}.py | L1c |
| ir/component.py, assembly_placement.py | ir/components/{component,assembly_placement}.py | L1d |
| ir/operations/origin.py, profile.py, new history.py/datum.py | keep | A/D1 |
| ir/parameter.py, scalar.py, parameter_units.py, dimensions.py, coordinates.py, pose.py | keep; no duplication into geometry family dirs | D2/retain |
| backend/__init__.py contract definitions | backend/core/contracts.py; root re-exports same class objects | L0 |
| backend/{execution,references,transport,mcp_session,stub_connector}.py | backend/core/ same basenames | L0 |
| backend/solidcraft/translators/{extrude,loft,revolve,plastic}.py | backend/solidcraft/translators/features/ same basenames | L1b/B |
| backend/solidcraft/translators/patterns.py, modifiers.py (new B) | backend/solidcraft/translators/features/{patterns,modifiers}.py | B |
| backend/solidcraft/translators/booleans.py (new B) | keep | B |
| backend/solidcraft/translators/transforms.py (new B) | backend/solidcraft/translators/transformations.py | B |
| backend/solidcraft/translators/{sketch,sketch_pattern}.py | backend/solidcraft/translators/sketch/{sketch,pattern}.py | L1c |
| backend/solidcraft/translators/datum.py | keep adapter-specific associative native datum planning | D1 |
| backend/solidcraft/translators/plan.py, shape.py | keep existing coordinator and native plan | B |
| backend/solidcraft/results.py (new C) | keep adapter-specific | C |
| backend/solidcraft/commands/* and adapter native observation modules | keep native command / topology vocabulary | retain |
| backend/mitcad/* | keep; imports common core only | L0 |

Before removing ir/shape.py old path, determine its actual re-export/API consumers from source, tests, tools and known consumers. Public forge exports remain unchanged. Preserve existing documented deeper import paths (including forge.backend and backend adapter package exports). For changed nonpublic paths update all repository callers and api-bindings.yml in the same commit; if an external compatibility alias is warranted, re-export the identical class/function with no additional behavior and document removal policy. No duplicate class definitions, copy of an IR type, or permanent blanket star-import shim. Verify class identity across any retained alias. Direct imports of internal files are not automatically a new public contract.

The split of ir/shape.py requires A's common relationship contract first. Keep its geometry union/validation authoritative and use existing TYPE_CHECKING/local imports to avoid cycles between body/shape and neutral payloads. Do not move all code at once merely to create directories.

## 4. General backend versus adapter responsibilities

~~~text
Forge application (configure_backend, lifecycle, error policy)
              |
              v
backend/core/contracts.py  <---- SolidCraftBackend implements
              ^             <---- MitcadBackend implements
              |
backend/core/execution.py     opaque owner-local observed identity ledger
backend/core/references.py    normalized observations, shared selection rules
backend/core/transport.py     optional line transport, no model semantics
backend/core/mcp_session.py   optional common MCP protocol, no CAD schema
backend/core/stub_connector.py scripted transport, no geometry

SolidCraft adapter                       Mitcad adapter
  typed native plan and commands         own plan and tool arguments
  raw native response validation         own structuredContent validation
  SolidCraft feature names / IDs         Mitcad handles / topology
  native launch and sessions             native launch and sessions
  normalize observations                 normalize observations
  return common result contract          return common result contract
~~~

Allowed imports (including annotations and local imports):
- core contracts/execution/references may import neutral IR/shared and other core modules; they never import frontend, Forge application/compiler or concrete adapters. Core transport/MCP/stub may import shared diagnostics/logging and other core communication modules, never geometry IR.
- Concrete adapter imports its own package, common core, neutral IR/shared. No adapter-to-adapter imports; no frontend or compiler. Only native adapter owns its commands, plan, raw payload validation and feature/physical body mapping.
- IR depends on IR/shared; frontend on frontend/IR/shared; shared on shared and stdlib. Root forge package only re-exports reviewed public symbols, not an adapter factory. App Forge depends on abstract backend contract; optional CLI/composition root chooses concrete implementation. Test and tooling code can import appropriate boundaries.
- Generic selection uses ObservedFace[FaceHandle]; raw native response dictionaries are normalized by adapter before shared selection. Neutral authored orientation moves to A/D1; backend-specific actual topology query remains adapter-local. No new generic backend ShapeTranslator, native Command base, CAD protocol or common native feature enum introduced without proven cross-adapter equivalence.

OO contract design: retain Backend ABC; move definitions without changing signatures. No BackendBase with SolidCraft methods that Mitcad would need to fake. Generic BodyExecution already has TypeVar bound Hashable; preserve that design. Both adapters share bookkeeping, not native execution algorithms. Contract result identity representation caveat from section 1 is explicitly deferred to separately approved public contract evolution; this layout does not change it.

## 5. Junior implementation instructions / sequencing

The [implementation plan](06-implementation-plan.md) supplies work-unit and milestone grouping, focused test scopes and native checkpoints. L0 is a behavior-neutral work unit in M1, not a separate accepted milestone by default. L1 extraction is coupled to actual ownership improvements, not a standalone directory rewrite.

L0 (independent behavior-neutral boundary move): add core package, move six owners, re-export Backend/result objects from backend/__init__, update all adapter and repository imports plus static allowlists. Keep existing adapter compatibility exports. Do not change protocol versions, startup arguments, backend public DTOs or execution. Run import identity, transport/scripted MCP, BodyExecution, both adapter plan/topology tests and existing Forge lifecycle tests. No new native capability. If native required qualification runs under existing policy, retain scope; do not reactivate retired Mitcad native probes merely for relocation.

Then A on approved S97 baseline (behavior work first in existing paths). L1a/b/c/d are small structural extractions coordinated with B/C/D/E: move body/IR owner after A common lineage; extract Boolean/feature/transform owners together with B/D where that code is already being touched; move sketch owner after corresponding family tests; component owner only after E3 architectural review on actual accepted S97. For each stage: inventory imports/bindings, move existing behavior, update import paths, validate public symbols/IR/examples/command plans, then implement separately approved behavior. No unrelated consumer or API-doc path changes. If a necessary family helper is trivial, leave it in the facade instead of manufacturing an empty module. Do not create both a flat and a nested lowering module.

Existing package root is one distributable Forge library. Do not add pyprojects, extra pip packages, split backend repos, generic managers or new runtime services as part of this layout.

## 6. Verification and design review

Add tests to existing static architecture owner (tests/static/test_architecture.py):
1. Keep exact source file inventory/import allowlist. Add package-level rule for each source module independent of allowlist, using AST for absolute imports (including local/TYPE_CHECKING). Reject a core->solidcraft or core->mitcad import, adapter->other adapter, frontend->backend, IR->frontend/backend, shared->modeling and adapter->frontend/compiler. Root package facade import is permitted only as documented; core/IR must not use root forge public facade to bypass boundaries.
2. Test policy with small synthetic import examples for allowed/forbidden edges, not just current tree. No broad whitelist for new folder. Separate app-no-concrete-CAD and adapter-coordinator-no-concrete-primitive tests; preserve previous constraints.
3. Import smoke tests assert stable forge public symbols and backend contracts/adapter exports resolve to same objects; no startup on import. Existing CLI and direct Forge API tests unchanged.
4. Existing api-bindings.yml and tools/tests/test_api_contracts.py validate every public operation, owner/method signature and evidence mapping after moves. Existing public YAML IDs, URLs, fixtures and generated API behavior remain unchanged; implementation source links may point at new real path. No second generated mapping/registry.
5. Compare complete existing serialized IR examples and normalized SolidCraft planned/native command sequences for relocations; preserve typed identity, parameter order, native query counts, trace and geometry. Mitcad existing unit/scripted coverage remains intact; report actual native coverage as it is.
6. No new implementation file is considered acceptable merely because its folder name matches an API name. Review ownership and composition; allow frontend compositions that lower to multiple neutral/native operations.

## 7. Decisions requiring approval

Approve semantic domain alignment (not forced one-to-one physical mirroring), explicit backend/core separation, stable concrete adapter package paths, and no movement of existing public API YAML IDs. Approve staged structural extraction rather than a global rename, integrated with A–E. Generic result DTO type evolution remains a separate design question. The S97 E3 owner/compiler design is now specified in 03-geometry after review R5; it is not part of L0. This source review and document do not constitute implementation, test execution or native qualification.
