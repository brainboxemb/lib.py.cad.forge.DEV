# Architecture

Status: accepted baseline. The architecture establishes ownership boundaries, not a prescribed set of classes.

## System context

~~~text
Python user / future MCP adapter
             |
             v
Forge CAD Library
  Public frontend --> backend-neutral IR
             |
             v
Forge Engine (top-level execution subsystem)
  Orchestrator, processing modules as needed
             |
             | request / result / query / error
             v
Backend adapter <--> CAD runtime
~~~

The engine is the overall execution subsystem, not a compiler between files. An orchestrator coordinates execution only when an actual use case requires it. Additional modules have concrete responsibilities. The single forge package contains the top-level Forge object in forge/forge.py as the application entry point. In S1 it owns model loading directly; a separate orchestrator is introduced only when active execution needs coordination.

| Owner | Responsibility | Must not own |
| --- | --- | --- |
| Frontend | User-facing CAD API and model intent construction | Backend handles, execution or runtime startup |
| IR | Backend-neutral structured model intent | Backend clients, transport, runtime state |
| Engine | Execution lifecycle, orchestration, runtime reference resolution as needed | Frontend API syntax or backend transport implementation |
| Backend adapter | Translate/execute supported operations, return results, errors and query answers | Public CAD language design |
| Documentation tooling | Extract API, join concepts/examples/evidence | Normal modeling or execution path |
| Future MCP adapter | Discover capabilities and expose supported Forge operations/skills | Duplicate API or CAD implementation |

## Dependency direction

Frontend may depend on IR. Engine may depend on IR and an explicit backend communication boundary. A backend implementation may use the agreed boundary and neutral operation types; it must not import frontend internals or orchestrator implementation. IR does not depend on other Forge layers. Composition/startup chooses a backend outside the frontend. Documentation and MCP consume public contracts. The S2/S3 shared Backend contract is in forge/backend/__init__.py.

## Runtime interaction

A Python script can create model intent alone. IR is an in-memory representation; JSON is optional evidence, not the execution protocol. When execution is requested, Forge invokes the configured backend and consumes its result. A separate orchestrator is not needed for S2/S3. Later, queries (e.g. faces) may feed subsequent execution. Backend-specific handles stay in execution state; do not leak them into neutral IR. Report failures and unsupported operations explicitly. S2 uses synchronous library calls and a persistent native session; S3 additionally supports in-process simulated execution.

## Incremental snapshots

Since Step0083 (Change 0106), the active development checkout contains one root source, tests, examples and package configuration. Stable main adopts that layout only through reviewed promotion. `step.txt` identifies the milestone. Historical snapshots live as immutable commits on `archive/steps` with tags `snapshot/stepXXXX`; legacy step trees are indexed in `modules/archive/data/legacy-snapshots.json`. Use isolated installs/test processes and never import another snapshot. Common development tools must not supply hidden CAD functionality. Freeze accepted snapshots; corrections require a new documented change. Normal qualification runs only the active package; historical maintenance is explicit. The latest accepted step is the evolving implementation, not a set of concurrently maintained releases.

S1 introduces frontend and IR plus a minimal backend-free engine model-file loader. S2 adds active backend execution with Forge coordinating the session. S3 retains the SolidCraft backend and adds a selectable in-process StubBackend. S4 introduces typed relative translation and Boolean Join intent without runtime execution. S5 executes both, S6 extends the same operation family with Cut and Intersect. Reserve the frontend, ir and backend package directories from S1. Backend-specific packages are added under backend/<type>/ only when implemented. Each active checkout has one src/cbpf package and one pyproject.toml; these boundaries are logical, not separately distributed installations.

## Design review per step

Explain the change in responsibilities, API, dependency graph, requirement impact, alternatives and test evidence. Review source from public entry points down to implementation. Add abstractions only for observed needs; prefer direct functions/classes to pass-through wrappers.

## Object-oriented design

Classes own real behavior or data invariants. Use composition first: Box owns a BoxIR value, and Forge consumes the public modeling result. Add inheritance only when a shared substitutable contract is established. Avoid static utility classes, forwarding wrappers, speculative base classes and global registries. Keep the public/high-level methods first. Backend objects will own their respective communication and runtime state when introduced; inject them into execution coordination rather than making frontend objects depend on them.

## Generic model loading and diagnostics

All corrected snapshots load a Shape directly and wrap its polymorphic
ShapeIR in ModelIR. There is no public Model wrapper or compatibility
path. The loader does not know concrete geometry. ForgeError is a shared diagnostic
contract with stable codes, source context and exception chaining. The CLI
renders the same error object consumed by future MCP integrations.

## S2 object-oriented backend translation

Forge is an importable library. Examples and the optional CLI are clients.
The backend adapter owns the concrete translator and command objects.
For the first primitive, Box -> BoxIR -> BoxCommand is a typed object
chain. SolidCraftTranslator maps model and shape IR to Command objects;
the execution coordinator uses their shared contract, and only the
native transport boundary needs command dictionaries. The IR must not
import backend commands. Runtime responses remain execution data.

## S2 library lifecycle

Forge() starts backend-free. configure_backend(backend) selects an explicit
backend without opening it; Forge owns the separate open/close lifecycle.
Reconfiguration is rejected while a backend session is active. Execute returns observed created identities and does not
implicitly measure, save, render or write evidence. The active backend
remains available for subsequent operations. Forge exposes independent
measurement, save and screenshot operations, with caller-configured
output and view settings. The backend implements native mechanisms.
Qualification is a client of this library, not a workflow inside it.


## S3 backend substitution

StubBackend implements the existing Backend ABC and owns its session state
and deterministic trace. It consumes ModelIR, without importing frontend
or native SolidCraft code. Change 0012 removes the public Model wrapper from S1–S4; execution and
backend contracts remain unchanged.
Backend choice is made by the client, not the model or the IR. Execution
returns backend-scoped identities; stub identities are simulated, not
geometry handles. Measure, save and screenshot are explicitly unsupported
by the stub. There is no capability registry or second engine.
Documentation distinguishes successful simulated execution from verified
native geometry. REQ-015 still requires a second real CAD adapter.


## S4 Boolean intent

Shape defines the + and | join operators. BooleanShape owns its two
operands and converts them polymorphically to an immutable BooleanIR.
The ordered nested IR retains operation and operands without calculating
geometry. The public example returns a Shape directly. S4 retains the corrected loader, lifecycle, ModelIR and concrete
adapters unchanged. Join is unsupported on
both backends until S5. Independent objects and assemblies are separate
concerns and are not represented by +.

## S4 relative translation

Shape.move(x=0, y=0, z=0) constructs TranslationShape with immutable
TranslationIR. The operand tree preserves relative placement and Boolean
ordering without runtime work. No rotation or anchoring is introduced. S5 executes translation and Join together.

## Default primitive origin

Change 0014 corrects Box in every snapshot to match production Forge:
centered on the origin in X, Y and Z. BoxIR dimensions retain the same
schema; the SolidCraft translator maps the centered definition to its
corner-based command. Explicit anchor selection is deferred until a
concrete use case. No frontend geometry evaluation is required.

## S5 Shape composition (approved direction)

See [three end-to-end use cases](../history/design/shape-ir-backend.md) and
[change 0016](../changes/0016-shape-composition.md). The latest snapshot
will use common immutable ShapeIR with geometry and position, with
Boolean payloads retaining the operand tree. The S4 section above
records the earlier snapshot, not the S5 architecture.

## S5 connector substitution (change 0018)

The SolidCraft backend and its protocol session run unchanged in both
native and scripted tests. Only the line-oriented Connector is injected.
See [change 0018](../changes/0018-connector-substitution.md). S3's separate
StubBackend is historical, not the current testing architecture.

## S6 ordered Boolean execution

See [change 0020](../changes/0020-ordered-booleans.md). Extend BooleanIR
with cut/intersect, preserve the dependency tree, and bind typed native
commands to earlier observed results. Composite tools can be realized
before native combine; no new public geometry layer.

## Snapshot design logs

Each step has a `design-log.md` recording accepted decisions, limitations,
open questions and review triggers. Carry unresolved design items into
subsequent snapshots by issue reference. A temporary qualification boundary
must not silently become a permanent API or IR invariant.


## Next modeling cases and catalog-scale decision

See [next modeling use cases and implementation strategy](../../notes/proposals/modeling-next-use-cases.md).
Keep the current typed path while proving heterogeneous primitives,
anchors, topology-dependent faces and component ownership/reuse.
Code generation and interpreted mappings remain deferred alternatives,
not current implementation tasks.


## Proposed S7 heterogeneous primitives

See [change 0023](../changes/0023-heterogeneous-primitives.md) for the next
use-case design. Common ShapeIR and ordered Boolean execution remain;
primitive-specific typed payloads and native commands are extended only.
This section records a proposal, not accepted API signatures.

## S98 authored operation and realization ownership

Frontend operands prepare immutable operations and validate ownership before
atomic authoring registration. Neutral IR receiver lineage identifies exact
applications, distinguishes material dependencies from receiver history and
stops at independent-body boundaries. Legacy selectors retain their meaning.
The adapter plans observed feature spans and binds actual runtime identities;
capability checks remain backend-owned. Generic backend contracts and services
live in backend/core; stable compatibility imports re-export the same objects.
No adapter-specific state enters frontend or IR, and no new public feature class
or CAD command framework is introduced. See [Change 0198](../changes/0198-generic-operations-and-backend-core.md).

## S99 assembly realization order

The backend-neutral assembly planner folds authored owner-local poses and copy dependencies without native handles. SolidCraft realizes the full document in three phases: definitions (including geometry), linked occurrences in source-dependency order, then captured placements. Logical copy-time placement survives the reordered realization. Observed component tree membership is checked before and after placement when linked occurrences exist. The existing public construction/copy API and IR serialization are unchanged; explicit definition instancing is a separate change (#489). See [Change 0202](../changes/0202-assembly-execution-planning.md).

## S101 backend operation ownership (M2)

Change 0210 separates native planning families (patterns, modifiers, rigid transforms, Booleans and standalone sketch features) from ShapeTranslator's one dependency and copy coordinator. The immutable plan DTOs retain their original aliases and metadata. One narrow per-plan context exposes the exact dependencies, prior indices and native emission; no global registry, duplicate history state or runtime query in a translator. The positive direct-primitive eligibility is equivalent over the validated neutral ShapeIR union; the registered primitive translator remains the capability owner. S99/S100 assembly planning and instance semantics are not changed.

SolidCraft results.py owns standard immutable BodyResponse normalization and pure ValidatedTransition checks. The executor alone performs native commands and demanded independent owner/topology/feature observations. Exact body effects and feature identity are validated before the neutral BodyExecution ledger records them together; rejected local transitions do not partially record a feature. Existing native name, owner and mirror-removal policies remain. The native document is not a transaction and a failed native reply is not a rollback guarantee. Feature-ID domains are preserved, including the legacy pattern exception; no new native capability is asserted. See Change 0210 and compact unit contracts in tests/unit/backend/test_native_result_contracts.py and test_atomic_operation_commit.py. REQ-002/008/012/014/024/027 remain the governing requirements.


## S102 neutral geometry and parameter ownership (M3)

Change 0212 consolidates the symbolic occurrence Pose used by both the authored relative resolver and backend-neutral assembly planning; evaluation stays at numeric matrix/inspection boundaries. Copy chronology, fresh identity and native editable guards are preserved. Direct relative snapshots must agree with the prior validated owner prefix, including exact parameter declaration identity and derived rotation. This is validation of existing intent, not a live constraint solver.

Qualified primitive support is separate from world-axis bounds and from native observed topology. Anchor owns cardinal directions, Frame owns cardinal orientation, and Box/Cylinder/Sphere own local support extents. Extrude owns signed authored interval and exact profile-side extent; Loft owns section-axis support. Reference retains closed history eligibility/resolution and the literal-only direct primitive inspection boundary. Scalar coordinate arithmetic is shared but preserves the two existing near-cardinal coefficient policies. Backend observed-face and through-cut capability checks remain explicit and independent.

Existing dataclass fields declare exceptional dimension roles; generic parameter traversal uses object identity and role with cycle checks, preserving declaration identity, order and unit conflict rules. No new public modeling API, IR fields or adapter capability. REQ-001/002/003/010/011/013/017; exact source and native qualification required.

## S103 residual family and component ownership (M4 candidate)

Change 0213 keeps existing Path elements responsible for their segment intent, with one internal normalized record and unchanged contour/native batching. Symbolic coincident closure now uses the same exact declaration-identity comparison as relative snapshots. The backend shares text-sketch capability checks while retaining caller diagnostics and extrusion-specific restrictions.

Plastic spec fields own dimension/vector role and optionality; the adapter owns explicit native kind mapping. Existing Hole options own receiver applicability without a new public feature class. Component placement and selected-root compilation share ordered occurrence conversion, and function/component root binding shares the existing parameter-publication rule. No new public modeling API, serialized field, native capability or global state. See [Change 0213](../changes/0213-residual-family-and-component-ownership.md); qualification pending.
