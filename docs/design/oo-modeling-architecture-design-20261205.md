# Generic object-oriented modeling — proposed design and migration

**Status:** design proposal for maintainer review; no implementation authorized by this document.  
**Baseline:** Forge DEV `970050d9bc83789338ad2458719c7d80055ef9f5` (S96 lineage).  
**Parent:** [OO architecture audit A1–A9](oo-modeling-architecture-audit-20261205.md), PR #477.  
**Primary consumer:** Pi enclosure CAD #452; first work package #475.  
**Coordination:** active S97 PR #474 (static assemblies, owner-local body identity) must not be disrupted. Refresh design against accepted S97 before implementation.

All interfaces below are illustrative internal Python signatures, not production code, and all proposed native combinations require qualification. No new public class, step number, implementation PR or CI run is created by this design.

## Detailed software design and implementation handoff

The [DSD package](oo-modeling-dsd/README.md) fixes the proposed interfaces, package ownership, ordered changes and verification details for junior developer handoff. It supersedes the illustrative signatures here where more specific, subject to maintainer approval. S97 reconciliation and native feasibility gates remain explicit.

## 1. Design decision: behavior belongs to its owner

The public Shape is a facade over immutable geometry intent, not the owner of every possible operation. A new operation should implement its own small contract and supply its backend lowering. It should not teach every unrelated shape, pattern, feature, configuration or provenance class about itself.

Use existing abstractions before creating any: SourceOperationIR, AuthoredOriginIR, PrimitiveGeometryIR, ScalarIR, PrimitiveTranslator, EntityTranslator, Command, BodyExecution. Prefer composition and protocols where substitutability is real. Do not introduce a universal Geometry class with dozens of optional methods, a global plugin registry, a second IR, a parallel planner, or backend callbacks in neutral IR. A small exhaustive dispatch at a backend boundary is valid.

### Responsibility and dependency map

~~~text
Public authoring: Shape + operand, Shape - operand, Shape & operand
    | operand supplies neutral application intent (no CAD calls)
    v
Immutable IR: geometry + receiver / tool edges + authored identity
    | shared receiver history and exact operation references
    |-- pattern, feature selection, configuration, authored provenance
    v
Existing backend planner: per-operation lowering + ordered dependencies
    | command plan, authored operation -> native command indices
    v
Native executor: prepare/bind -> execute -> validate -> commit observed state
    | BodyExecution, owner-local physical identities, native feature bindings
    v
CAD runtime
~~~

A source relation and a geometry result are distinct. A Hole or Boss needs a receiver and does not have to masquerade as an independently realizable solid. The same source-selection interface nevertheless works for both a placed feature and a Shape.

## 2. Package A — applied operand and receiver history (A1/A2, P0)

### 2.1 Public contract (unchanged syntax)

~~~python
# Body pattern: no explicit source; distinct body results.
model = Box(10, 6, 4).rectangular_pattern(count=(2, 2), spacing=(20, 15))

# Additive geometry: one joined seed and a native feature pattern.
plate = Box(100, 60, 2, anchor=Anchor.BOTTOM)
post = Cylinder(d=6, h=4, anchor=Anchor.BOTTOM).move(x=-20, y=-10, z=2)
plate = plate + post
plate = plate.rectangular_pattern(post, count=(2, 2), spacing=(40, 20))

# Subtractive geometry: same pattern method, different preceding operation.
with Sketch("Opening", plane=plate.top) as opening:
    Rectangle2D(8, 4).move(x=-30, y=-20)
cut = opening.extrude(through_all=True)
plate = plate - cut
plate = plate.rectangular_pattern(cut, count=(2, 2), spacing=(60, 40))

# Target-dependent native operation, same pattern source semantics.
boss = Boss(d=6, h=4, hole_d=2.5).on(
    enclosure.face(Faces.INNER_BOTTOM), x=-39, y=-24.5,
)
enclosure = enclosure + boss
enclosure = enclosure.rectangular_pattern(boss, count=(2, 2), spacing=(58, 49))
~~~

Examples are separate design cases; the cut example uses a suitable plate and is not intended to extend the post example's face semantics without validation. Retain the current count, spacing, alignment, plane, direction, axis, reversal and path conventions. The plus/minus/and relationship is inferred from the original application, not selected again in the pattern call. Preserve Hole's established DEV `body + placed_hole` convention (a native subtractive operation), and explicit rejection of `body - placed_hole`. `&` records intersection; repeating an intersection as a feature is not automatically supported. No mandatory `feature()`, no new Boss-pattern method.

### 2.2 Internal authoring interface

Use one minimal internal applied-operand protocol (working name; not exported):

~~~python
class AppliedOperand(Protocol):
    def _apply_to(self, receiver: ShapeIR, relation: Relation) -> AppliedResult: ...
    def _source_key(self) -> SourceKey: ...
~~~

Shape supplies Boolean intent; PlacedHole and PlacedPlasticFeature supply receiver-dependent native intent. Unplaced objects are not valid applied operands and retain current actionable diagnostics. The protocol is a design sketch, not a requirement for runtime duck-typing arbitrary user objects. A small common base/protocol with explicit internal ownership checks is acceptable. Preserve the existing operators and aliases, immutable construction, authoring registration, error codes, consumed roots and source ownership rules. Keep public/high-level code before private helpers.

`AppliedResult` represents the ordered immutable resulting ShapeIR nodes and which authored operands are consumed as modeling roots. A normal application is a single node; existing composed PlacedHole may produce several nodes. The facade registers results once per existing ownership semantics. Do not call native operations here. Do not create a second root collector; use AuthoringScope and register/require_owned. For receiver-dependent placements, verify the exact receiver face and bind owner at placement/application without registering the placed operand as an independent geometry root.

Before: Shape.__add__, Shape._pattern_source, Feature.capture and ShapeIR validation repeat concrete class checks.  
After: the operand provides application intent and identity; Shape delegates and enforces common ownership/lifecycle invariants. A new feature family can implement the contract without changing four pattern signatures or unrelated operators.

### 2.3 Neutral operation graph: one vocabulary, different queries

Extend the existing SourceOperationIR foundation, not a new graph stored alongside the nested IR:

~~~python
class ReceiverOperation(Protocol):
    def receiver(self) -> ShapeIR: ...
    def operands(self) -> tuple[ShapeIR, ...]: ...
    def authored_sources(self) -> tuple[SourceKey, ...]: ...
    def relation(self) -> Relation: ...
    def continuity(self) -> Continuity: ...
~~~

Names are illustrative; existing source/left fields remain authoritative. The relation distinguishes join, cut, intersect, modifier, placement and repetition; native Hole is cut, Boss join, without pretending that either is a Boolean tool. Other semantic kinds remain explicit. A closed typed value for continuity distinguishes an operation continuing one material receiver, creation of a new logical result, and a distinct copy/dependency branch. A query may stop for valid semantic reasons, but an unrecognized concrete subtype is not a reason to silently lose history. SourceOperationIR's existing `source` default can supply most receiver relations; BooleanIR supplies left receiver and right tool explicitly. Nonmaterial dependency edges (sketch support, path, linked definition) must not be confused with material ancestry.

Provide one neutral receiver walk (newest first) and one explicit dependency walk. Implement them over the existing immutable nodes, with cycle rejection for malformed graphs and memoization only within a traversal/plan. Do not evaluate CAD geometry. Avoid introducing a per-operation manager or copying the graph into another data structure.

Illustrative shared query: `receiver_history(result)` yields immutable applied operation nodes; `resolve_applied(result, source_key)` returns one exact application or an error. Pattern, named feature selection, configuration and contour/shell provenance use this vocabulary. They retain separate eligibility rules: being in history does not prove that an edge survived, a native feature is suppressible, or a pattern is supported. Preserve the meaning of current `join_operands()` (ordered uninterrupted join spine) using a filtered view of common relationships, not by accepting arbitrary joins.

| Operation | Receiver lineage | Other relation / limit |
| --- | --- | --- |
| Primitive / standalone extrusion | Root; no earlier material receiver | Sketch/profile dependencies remain explicit |
| Boolean join/cut/intersect | Left receiver | Right operand is a tool; do not search its private history as if on receiver |
| Native Hole / Boss / plastic | Exact receiver | Applied operand token and face support; relation owned by operation |
| Shell / fillet / chamfer | Same receiver lineage | May change topology; does not erase authored identity |
| Move / rotate / rename | Same logical receiver | Frame or name changes; native repetition across transform requires proof |
| Feature pattern | Same receiver only when native contract preserves it | Pattern operation has its own identity and references earlier seed |
| Whole-body pattern / copy | New or multi-body result boundary | Original is dependency, not automatically a valid applied feature of a copy |
| Mirror / attachment / alignment | Explicit operation-specific continuity | No inference of preserved topology or interchangeable receiver |
| Component / occurrence | Different owner scope | Never traverse across component definitions to find a seed |

Keep current unsupported combinations fail-closed. In particular, history traversal may locate an operation through modifiers even when the backend cannot safely pattern it. Separate “source not in receiver history” from “valid source, unsupported native lowering.”

### 2.4 Identity: distinguish source, application and native realization

Three identities are necessary, not three separate user-facing classes:

| Identity | Scope | Representation / invariant |
| --- | --- | --- |
| Authored source | One in-memory modeling owner | Existing exact ShapeIR object reference or opaque placed-operand token; equality of dimensions never means identity |
| Application | One exact operation in the receiver graph | Exact immutable resulting node (plus ordered members if one authored application expands); selection must resolve once |
| Native realization | One backend execution/owner | Existing planned command indices -> observed feature handles and body handles; no native IDs in frontend or IR |

Reuse existing `HoleIR.authored_source` precedent but move its contract to common operation provenance. Token equality is identity, not dataclass value equality or Python hash of geometry. Tokens are not user names, not UUIDs and not serialized process addresses. Transforming or copying a placed operand yields a new authored source; a plain Python alias retains the same source. Applying the same source twice creates two distinct applications; source-only selection is ambiguous and must fail rather than choosing most recent. Selecting the exact applied result (existing supported Shape result form) is unambiguous. A sibling branch sharing an actual earlier application can select that application, but a separately constructed equal geometry or foreign component cannot.

A composed tool lowered to several native operations needs an ordered realization span for the one selected authored application. Retain existing composed cylinder/cone cut behavior. Composed PlacedHole already creates individual member identities on application; retain that behavior and its tests. A future group-selection extension may also record a distinct group token, but do not claim it supported in the first package without native and source-identity qualification. Arbitrary multi-source lists, pattern-of-pattern, suppressing copies and patterning consumed/intersected/independent bodies remain explicitly deferred unless separately designed.

**Serialization proposal:** keep the existing nested IR and current `source_step` semantics for already-qualified legacy cases. Do not silently reinterpret its “cuts first, then revolve joins” index as a new history ordinal. Store the exact selected operation reference in memory; for new source cases add a deterministic receiver-relative operation locator (working field `operation_ref`, integer receiver-spine offset including every receiver step, offset 0 = immediate receiver), derived from the exact selected node. Resolve against the retained receiver, never the final model root. No process address or backend name in JSON. Legacy `source_step` and named `feature` are normalized by one compatibility resolver over the common history; maintain legacy serialization for unchanged examples. Reject incompatible simultaneous selectors. A repeated exact old graph must emit identical inspection JSON; inserting a later step may change a receiver-relative locator, which is not a durable external ID. This is inspection IR, not a promised persistent editing/file format. Confirm the smallest viable schema change in change-first review; preserve all accepted snapshot trees.

### 2.5 Pattern binding and lowering

~~~text
source operand or exact applied result
  -> resolve exact operation on receiver (neutral)
  -> plan existing receiver and seed once
  -> record ordered native command indices for selected operation
  -> observe actual feature handles after validating each native response
  -> bind native pattern to those handles and exact live receiver
  -> validate pattern result; retain one body for supported feature cases
~~~

Replace the duplicated named/direct pattern lookup with a single normalized source binding. Keep whole-body pattern mode distinct. Extend existing `_CopyPlan.applied_results`, pattern_sources and `BodyExecution.feature()` rather than introduce another state store. The backend may use native numeric feature identity plus observed timeline name as required by the actual command schema. The current backend looks up timeline.inspect to obtain names; preserve verified physical-name resolution until a native ID-based alternative is proved. Avoid an extra query for operations that are not pattern/naming/configuration sources.

For a joined cylinder, lower directly as a native join when valid rather than create a separate body and pattern a transient combine tool. For a face extrusion preserve its exact attached source, through-all behavior and symbolic arguments. For Boss preserve native plastic.boss; do not lower to a cylinder plus hole. A native feature copy must reproduce operation behavior, not blindly copy body geometry. If the engine cannot do this for a valid neutral selection, return BACKEND_UNSUPPORTED_OPERATION with operation kind, pattern mode and reason. No Python loop or automatic solid substitution.

### 2.6 Capability and verification matrix

All modes share the source resolver; this is not a claim that every engine supports the Cartesian product.

| Source family | S96 known baseline | Package A target |
| --- | --- | --- |
| Whole body | Existing body patterns | Preserve existing accepted modes and result counts |
| Applied primitive cut / through-all sketch | Existing direct cuts | Preserve all existing modes; saved edit and exact feature identity |
| Applied native Hole | Existing direct patterns | Preserve all existing modes and Hole-family contracts |
| Applied native revolve join | Bounded existing support | Preserve qualified combinations |
| Additive Shape: cylinder and sketch extrusion | General selection missing | Prove representative native joins; rectangular mandatory, other modes native capability review |
| Applied face-relative Boss | Missing direct source binding | Rectangular native seed + pattern mandatory; other modes independently inspect/probe |
| Lip / Rest / SnapFit, loft / other modifiers | Native combinations not established in audit | Common structural source path; explicit native capability decision, not a family-specific frontend API |
| Intervening rigid move, shell, modifier | Bounded/inconsistent history | Neutral history resolution; native lowering only where proven |
| Foreign, unapplied, equal-but-distinct, ambiguous seed | Rejection expected | Cheap deterministic negative tests across all modes |

Use existing native fixtures and independently calculated expected geometry. For the Pi seed: 2 x 2 stations (-39,-24.5), (19,-24.5), (-39,24.5), (19,24.5); shell-floor thickness 2 mm, boss diameter 6, height 4, bore diameter 2.5. Boss volume increment = 4*pi*(3^2 - 1.25^2)*4 mm³ for the four disjoint annuli. Require one plastic.boss, one solid.pattern.rectangular with the observed single seed, no extra solid bodies, exact post centers, bore floor and top height. Edit wall 2 -> 3 -> 2, boss height 4 -> 5 -> 4, independent pitch X/Y and seed diameter/bore in a minimal test with adequate clearances. Reopen and verify again. Consumer model uses unchanged original STEP and existing saved edit contracts; no reference/tolerance updates to force success.

## 3. Package B — backend operation lowering (A3)

**Before:** ShapeTranslator._realize_geometry dispatches nearly every geometry class and _apply separately lists the excluded composite types.  
**After:** existing planner owns dependency ordering, owner scope, copy scheduling, identity mapping and emission. Each operation family owns its native lowering, with an explicit small adapter-local mapping, analogous to current PrimitiveTranslator and EntityTranslator.

~~~python
class OperationLowering(Protocol):
    def plan(self, node: ShapeIR, context: PlanContext) -> PlannedResult: ...
~~~

`PlanContext` is a narrow view of existing planner state (ordered commands, recursive realize/apply, exact feature selection); do not build a second execution graph or expose backend session. `PlannedResult` refers to final body-result index and ordered feature-producing indices, distinct from each other. A join may produce several commands; the final move/combine is not automatically its pattern source. Keep native capability checks in each lowering; unsupported combinations must fail before native dispatch where possible. Maintain explicit bounded composite-cylinder/cone pattern handling until generalized with proof.

Proposed ownership in existing backend/solidcraft/translators:
- primitive translators remain unchanged;
- Boolean application (direct tool vs realize-and-combine) and sketch-derived operations (reuse extrude/revolve/loft translators);
- receiver modifiers (Hole/plastic/shell/edge operations);
- pattern planning (whole body vs feature, mode arguments, ordered source span);
- rigid transforms and copy/mirror operations; existing dependency planning remains central.

Do not create a file or class for every five-line branch; choose family boundaries based on cohesive behavior and tests. Migrate one existing lowering at a time; compare exact normalized planned command sequences, symbolic expressions, feature bindings, temp body counts and native evidence against baseline. First behavior-neutral extraction should not add native capability; introduce capability in an approved package with tests. Keep `PlannedCommand` as the existing value; consider typed preparation payloads only when replacing the current optional-field combinations, not as a prerequisite to Package A.

## 4. Package C — native execution and result contracts (A4)

**Before:** SolidCraftBackend._execute_solids mixes support preparation, native call, per-command result checks, feature tracking, topology queries and body-state mutations.  
**After:** one coordinator executes a prepared plan; command families supply a small explicit response/effect contract. Reuse Command.bind/to_dict, BodyExecution and current native response parser.

~~~text
for planned_step in plan:
    resolve live operands and demanded feature handles
    prepare observed support / sketches / native command
    call native runtime exactly once for the command
    normalize response -> observed body transition + feature observation
    validate transition against step contract and live identities
    commit validated transition / feature mapping
    collect only demanded topology and presentation evidence
~~~

A native call may already have mutated the CAD document if validation fails. “Commit” refers to local bookkeeping, not a new transaction or undo promise. Stop on invalid response, retain original trace and existing failure/session recovery policy; no further commands on untrusted state. Do not add a silent retry.

| Result contract | Required validation |
| --- | --- |
| New independent body | Expected cardinality; new unique observed handle; explicit requested local name mapped by S97 policy |
| Preserve receiver (join/cut/Hole/Boss/fillet/shell) | Same live receiver, expected changed set, no unexpected bodies; feature identity if required |
| Consume tool / combine | Correct target/tool and removed sets; no unexplained surviving tool |
| Copy / mirror / whole-body pattern | Original remains when specified, exact number of new distinct bodies, no unrelated removals |
| Feature pattern | Exact previously bound seed feature(s), expected receiver retained and no new unrelated body in supported cases |
| Rename | Exact old handle -> new physical name mapping; no collision or unrelated changes |
| Move / rotate / align | Preserve correct body handles; validate allowed transition and observed feature when required |
| Remove | Exact consumed body; preserve only the specifically qualified dependent-mirror rebuild exception |

Start with pure response validation functions or small immutable policy values, not a hierarchy of response validators per native command. Keep physical native names separate from local authored names and component ownership; review S97 #474 first. A backend adapter owns SolidCraft-specific response schema and preparation. Shared BodyExecution owns liveness and result index bookkeeping only. Scripted malformed-response fixtures must reject wrong feature IDs, duplicate created handles, lost receiver, stale/foreign handles, unexpected body removals, pattern cardinality mismatch and incorrect rename. Native representative tests prove actual behavior; no increase in calls, topology queries, save/render operations or startup count for unchanged models.

## 5. Package D — frames/references and dimensional roles (A5/A6)

### D1. Authored frames, analytic datums and native faces

These are three different capabilities. Do not collapse into “get face from bounding box”.

| Concept | Owner | Meaning |
| --- | --- | --- |
| Authored frame/origin | Neutral operation/geometry | Symbolic design coordinate frame |
| Analytical support datum | Geometry with qualified analytic support | Exact plane/bounds supported by its authored definition |
| Actual B-rep face/edge | Backend observed topology | Identified native surface or edge, may be split, absent or ambiguous |

Extend existing AuthoredOriginIR / PrimitiveGeometryIR contracts as needed. A geometry capable of analytic support may answer a direction-specific support query, or explicitly report unsupported. A rigid operation composes its existing frame transform once, using existing matrix/vector helpers. A Boolean join computes a common support datum only where both operands have compatible proven support and composition rule; do not infer actual B-rep faces. Shell, fillet, holes and cuts retain operation lineage but native topology resolution still needs observed evidence. No arbitrary contour extrema or symbolic rotation support is claimed.

Illustrative query (neutral, not public): `authored_support(shape, normal) -> SupportDatum` delegates to geometry-specific support behavior, preserving symbolic origin and frame. No backend imports. Actual native face selection remains backend-owned; use source identity from A to locate lineage, not geometry type whitelists. Preserve `Face` versus `Reference` semantics and existing local/world owner coordinates, XZ orientation convention and explicit unsupported/ambiguous diagnostics.

Verification: anchored Box/Cylinder/Sphere; supported finite extrusion and loft; move/rotate/rename sequence; proven join support; shell inner/outer and actual named edge cases; negative ambiguous faces, oblique/unsupported datum; saved parameter edits. Compare exact frames/origins/axis direction, geometry and native support association. Keep both symbolic quantities and observed topology independent.

### D2. Unit metadata at the field owner

Current `_geometry_scalars` uses type and field-name lists to decide whether dimensions mean mm, deg or a count. Proposed minimal design: declare dimensional role on the owning typed field, using dataclass metadata or existing typed accessor where metadata cannot express the rule. One generic walker reads these declarations, including tuple/optional members and expression dependencies. It must not import each geometry subclass.

~~~python
# Illustrative internal field declarations, not public API.
@dataclass(frozen=True)
class ExamplePatternIR:
    counts: tuple[ScalarValue, ...] = field(metadata={"unit_role": ""})
    spacing: tuple[ScalarValue, ...] = field(metadata={"unit_role": "mm"})
    angle: ScalarValue = field(default=360, metadata={"unit_role": "deg"})
~~~

Keep mm as compatibility default during migration; inventory all existing scalar fields, and require explicit roles for new non-length or mixed-role fields. For nested typed nodes use their own declarations; propagate the role through tuple/list values. Memoize traversal by identity **and unit context** where a shared object can be reached with different roles; a seen-set must not suppress a conflicting use. Preserve existing parameter declaration identity, dependency-before-consumer order, explicit unit aliases, contextual ratios, name conflict/cycle checks and native expression output. Avoid adding a second units system or eagerly evaluating expressions. Leave scalar expression algebra as is unless a separately proven behavior gap warrants a change.

Unit tests: introduce test-local neutral typed node with count, angle, length and optional tuple; collector needs no geometry-specific edit. Shared parameter used in conflicting roles must fail. Same-role shared dependency resolves once; different same-name declarations fail. Test length/length ratios, atan and degree fields, count validation, nested references and existing saved tapered extrusion/rotation/pattern edits. Snapshot old parameter table ordering and values to verify behavior preservation.

## 6. Package E — focused follow-ups (A7/A8/A9)

Do these only after reusing A–D and rechecking real extension pressure.

| Finding | Concrete design | Preserve / acceptance |
| --- | --- | --- |
| A7 Path2D | LineTo/LineBy/ArcTo/ArcBy normalize relative to previous endpoint via one internal segment contract, returning typed endpoint/through/radius/label; path assembler owns Start/Close, ordering and vertex constraints | Named segments, corner radii, symbolic points, exact arcs, batched native straight runs; no command per segment regression |
| A7 Sketch patterns/text | One neutral profile/selection relationship; backend validates suppression and text support in context instead of unrelated validators duplicating concrete primitive checks | Preserve circle-grid suppression, existing text limitations and named profile identity; unsupported combinations fail explicitly |
| A8 Plastic/Hole specs | Specs own neutral dimension invariants and explicit semantic kind; backend exhaustive typed mapping; receiver-dependent cross-field rules stay where both values are known | No implicit SnapFit fallback; native Boss, Lip, Rest, SnapFit and Hole variants remain native; new spec should not change unrelated selection code |
| A9 Model roots | After S97, identify the minimal common model-root/owner contract shared by authoring and compiler; retain separate Shape, Component definition, Occurrence and placement action semantics | Existing root ordering, copy identity, parameter binding, component local names and cross-owner rejection; no speculative common assembly base |

The Path segment example is intentionally not a new public DSL. Backend batching is a legitimate reason to inspect segment categories in one focused translator. Closed scalar operator dispatch and AST type checks are likewise not targets for blanket removal.

## 7. Production parity and explicit design alternatives

Pinned production Forge `538faa7e999b5b40c111d1a7c105bbceb15c7ce5` inspected:
- `cadlib/src/scpf/frontend/features.py`: HoleFeatureShape, BossFeatureShape, LipFeatureShape, RestFeatureShape and SnapFitFeatureShape are Shape subclasses.
- `cadlib/src/scpf/frontend/patterns.py:188–204`: common feature source validation accepts an applied Shape or sequence and checks containment.
- `cadlib/src/scpf/frontend/shape.py:81–100,568–680`: generic Boolean operators and direct rectangular/circular pattern API.

Preserve the old general modeling intent (applied feature is selected directly) while retaining DEV's explicit target-dependent feature semantics and current syntax. Do not copy production's Shape inheritance literally, because it would imply independent-solid capabilities that some native features cannot satisfy. Production source confirms the design direction, not native capability of every new DEV combination. Multi-source public lists and shifted circular-axis compatibility remain separately deferred; do not silently claim complete production parity.

| Alternative | Decision and reason |
| --- | --- |
| Add PlacedPlasticFeature to current lists | Reject: repeats the architectural defect, does not cover ordinary additive Shape |
| Make every native feature inherit Shape | Reject as default: not substitutable as independent solid |
| Single shared operand/application and receiver relation | Prefer: actual shared semantics, minimal extension to existing contracts |
| New global operation registry / full visitor graph / event-sourced IR | Reject: unnecessary architecture, runtime and maintenance cost |
| Backend-neutral universal capability matrix claiming native support | Reject: structural validity and runtime capability differ |
| Incremental local lowering/result contracts | Prefer: proven primitive translator and execution-state architecture already exists |

## 8. Proposed work plan and verification gates

These are logical packages, not allocated step numbers. Implementation requires explicit architecture approval and normal change-first review. No new blocker for S97; use accepted upstream state.

| Package | First concrete change boundary | Cheap proof before native | Native acceptance / stop condition |
| --- | --- | --- | --- |
| A0 | Document exact application identity, receiver continuity and legacy source serialization; inventory callers and tests against accepted S97 | Existing IR/examples unchanged; negative source matrix | No native run for design-only work |
| A1 | Generic applied operand and shared receiver/dependency walk; migrate feature/pattern/provenance/config queries | Tests for identical-vs-equal operands, duplicate applications, branches, foreign owner, modifiers, copy boundary and legacy indices | Existing regression; no new native claim |
| A2 | General native feature source planning and response binding; #475 consumer case | Scripted plan/response checks for additive/subtractive Shape, Hole and Boss; existing command sequences unchanged where applicable | Native joined seed + pattern, Boss grid saved edits, preserved existing modes, explicit unsupported matrix |
| B | Incremental backend lowering extraction | Compare command-plan structure and dependency/realization spans | Existing qualification plus representative saved edits; no command count regressions |
| C | Common result/effect validation; after S97 identity integration | Malformed native response matrix, state and feature binding | Existing copy/mirror/remove, named and component-local identity behavior preserved |
| D1 | Authored frame / support query ownership | Exact symbolic frame and analytic datum tests | Native face/support and parameter edits with unchanged references |
| D2 | Owner-declared scalar role | Full existing parameter tests; test-local new field owner needs no collector edit | Existing native editable pattern/taper/rotation cases |
| E | Remaining family/owner improvements, only if justified | Focused extension tests | Relevant qualification, no speculative expansion |

A0–A2 may be grouped as one accepted milestone if review demonstrates coherent scope and achievable gates; splitting is an implementation planning decision, not automatic new steps. No duplicate test-track ownership. Use independent fixtures and existing baseline evidence, with full required permanent qualification and archive under merge policy. Consumer acceptance remains consumer-owned; the generic upstream milestone requires its own independent minimal regressions, not the entire HUB75 or Pi catalog as a merge gate.

### Definition of done for architectural change

- A new representative operation participates in common authoring/history and parameter roles without editing unrelated concrete type lists. Its native lowering lives at its real adapter owner.
- Valid-but-unsupported operations produce explicit diagnostics rather than fake geometry, silently dropped features or guessed topology.
- Existing APIs, serialized examples, component ownership, named features, immutable history, command count and runtime batching are preserved, except explicitly approved and documented extensions.
- Native geometry, saved regeneration, feature identity, body identity and parameter edits remain independently verified. No relaxed tolerances or removed tests.
- Review actual code change footprint for a new operation rather than enforce an arbitrary `isinstance` count. No extra layers without demonstrated responsibility.

## 9. Review decisions requested

1. Approve the generic operand/application and neutral receiver-history direction, including separate logical source/application/native identities.
2. Approve exact source references in memory and conservative legacy inspection-IR compatibility; finalize the new locator field only if needed during A0.
3. Approve extending existing backend translator and command/result contracts incrementally rather than implementing a second framework.
4. Approve owner-declared unit roles and independent authored datum vs native topology semantics.
5. Confirm prioritization against existing modeling work after S97. No automatic roadmap changes, joint redesign or consumer migration included.

This proposal does not assert that the native Boss pattern, arbitrary additive feature patterns, or any of the new internal interfaces work today. Those are acceptance targets. Only the source analysis and documentation have been performed. No files outside docs/design are changed.
