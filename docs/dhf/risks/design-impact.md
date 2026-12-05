# Design impact analysis

Status: accepted baseline. This records present constraints and deferred decisions. It does not duplicate the requirement list.

| Requirements | Impact now | Risk / future trigger | Deferred design |
| --- | --- | --- | --- |
| REQ-001/002/003 | Pure frontend and IR; inspect intent independently | Backend types would prevent portable models | IR schema/versioning beyond first evidence |
| REQ-006/007/008 | Plan active request/result boundary and separate runtime setup | File-only pipeline cannot resolve runtime queries | Transport, session lifecycle, errors, batching at S2 |
| REQ-009/016 | Avoid assuming one global body; distinguish independent objects in a later step | Accidental union, ambiguous identity | Model root and occurrence types when needed |
| REQ-010/011 | Preserve geometric semantics and coordinate conventions | Inconsistent transforms or operand ordering | Actual operations and alignment API |
| REQ-012/014 | Keep model intent separate from runtime identities | Topology changes can invalidate handles | Stable feature identity and resolution strategy |
| REQ-013/017 | Do not hard-code that all future values must be literals | Expressions/configurations may require IR evolution | Parameter expression and configuration system |
| REQ-015 | No backend imports in public library; explicit capability gaps | Lowest-common-denominator API or hidden backend behavior | Prove second adapter before generalizing |
| REQ-005/018/020/021/025 | Document public names/types and concepts; use real examples | Documentation drift, unverified skill claims | Extractor/output schema and metadata mechanism in S1 |
| REQ-019 | MCP consumes public API/discovery and execution entry points | Duplicate API knowledge or leaked handles | MCP tools, protocol, deployment, compatibility checks |
| REQ-027 | In-process stub uses the existing Backend contract and session lifecycle | Simulated IDs must not be interpreted as measured geometry | Second real CAD backend remains separate (REQ-015) |
| REQ-028 | Exclusive candidate evidence lane, read-only qualification | Focused results are exploratory; no permanent publication | Focused PR preview extension, if approved |
| REQ-004/022/023/024 | Isolated tests, deterministic evidence, shared tooling | Snapshot drift and expensive repeated CI | Exact test runner and override schema in S0/S1 |

## Review questions

Does a new abstraction have a real responsibility? Can the public entry point and its implementation be understood without following pass-through calls? Can tests prove it without a CAD runtime? Does the implementation preserve the later requirement without implementing it prematurely? What actually changed in the code and the design?

## Open decisions

S1: choose package names, units/origin and validation, simplest typed IR, public export rules and documentation extraction approach. S2: choose the real SolidCraft interaction, setup/pins, result and error semantics, and trace identifiers. S3: prove the backend substitution contract; S4: prove typed Boolean Join intent; S5 executes it, S6 adds Cut and Intersect. Independent objects remain a later proof. No claim is made that the production Forge API or its IR will remain compatible with this experiment.

S1 model-file loading: keep Python execution and model-result selection in the engine, not the frontend or test tooling. Engine imports the public library; no reverse dependency. S2 adds active backend execution.

One distribution per active checkout: from S83 the installable distribution is `forge-dev` at repository root, and the historical version is the immutable step commit/tag. Preserve separation through module dependencies, not separate installations. The top-level Forge object owns model loading; Box and BoxIR use composition. Backend-specific subpackages and optional runtime dependencies are introduced with concrete execution. No new inheritance or wrapper is required for S1.

Change 0012 corrects S1–S4: the script result is a direct Shape,
matching Forge modeling syntax. The loader normalizes it into existing
ModelIR directly. The public Model class is removed, with no compatibility
path; independent object semantics remain deferred. The feature scope of each snapshot remains unchanged.

Change 0013 brings relative XYZ translation intent into S4, with native
execution in S5. Change 0014 explicitly corrects the Box origin in S1–S4
to the production CENTER default. The native adapter owns conversion to
corner coordinates; the IR schema is unchanged. Anchor selection remains
deferred.

## Change 0016

S5 replaces the parallel frontend/IR hierarchy with common ShapeIR
composition. REQ-001/002/003/006/008/010/011/024 receive end-to-end
proof. REQ-009/014/016 remain deferred; no implicit public components
or history features. S1–S4 stay frozen.

## Change 0017

Documentation-only refinement of REQ-005/018/021/025. Usage and summary
improve discovery; full expected IR stays in independent fixtures.
No runtime or modeling contract change.

## Change 0018

REQ-027 now exercises actual backend lowering, identity binding and
JSON-RPC response handling with a substituted connector. REQ-015 still
requires a second real backend. Native geometry and simulated evidence
remain distinct. No change to public modeling or earlier snapshots.

## Change 0021

REQ-008/011/025: clearer triple-join demonstration and consistent
independent expected IR, scripted requests and native verification.
No change to the modeling API, library behavior or other snapshots.

## Change 0020

REQ-010/011/012/024/027: ordered mixed Boolean execution and observed
identity dependencies through the same session and connector. Single
surviving body scope; no component or multi-body public contract.

## Per-step design logs

Record accepted choices and temporary constraints separately. S6's
single surviving native body and preserved identity requirement is a
qualification boundary, not a permanent Shape invariant. Revisit empty
and multi-body results before independent objects and Components (#44).


## Change 0019

REQ-008/025: image-first model result groups link the same immutable
source and build artifacts. No change to qualification, model code or
runtime evidence. Native previews and simulated traces remain distinct.

## Change 0023

REQ-001/002/010/011/024/025/027: add heterogeneous primitive payloads and
native commands, without new engine or connector behavior. Carry #44
forward. Axis and Vector are shared neutral geometry values; preserve authored
vector components. Approved scope excludes angle constructors/rotation.

## Change 0042 — Nested components (S19)

REQ-009/016: extend existing ordered ComponentIR owner scopes to nested
components and occurrences; no new assembly solver or grouping API.
REQ-010: parent-local placement and linked parent reuse require independent
world-geometry proof. REQ-002/008: keep scoped identities neutral, observe
native parent and occurrence IDs, validate ownership/activation. REQ-015:
MitCAD design-policy insertion fallback requires explicit future handling.
See change 0042 (historical reference; original record unavailable in the active tree and inspected S19–S22 archives) for approved semantics, limitations and acceptance. S19 candidate
qualified and merged to dev.

S19 naming: explicit semantic occurrence labels support scoped child lookup; native names stay backend-owned. S21 body naming/copy uses a separate native history proof; Sketch name already exists, clipboard entity copy is not equivalent.

## Proposed change 0043 — Native Shape mirroring (S20)

REQ-010/014: native mirror retains a real history dependency; removal of
the consumed source leaves one final body. REQ-002/008/027: typed neutral
intent, observed mirror/source IDs, independent connector verification.
REQ-016: no reflection through occurrence placement. REQ-015: compare
MitCAD body mirror but do not claim qualification. See change 0043 (historical reference; original record unavailable in the active tree and inspected S19–S22 archives).
Explicit result/source-retention semantics pending approval.

## S90 configuration review (Change 0134)

REQ-017 obtains named row/drive behavior; REQ-013/014 share parameter and
history dependencies. Final-model metadata must not change Shape geometry or
Component definition semantics. Compiler collects the configuration only at
the final design boundary, IR owns typed references and rows, adapter binds
actual native identities after geometry and activates one native table. No
second execution subsystem, generated geometry variants, or backend IDs in
public authoring. Linked occurrences share definition history; independent
suppression requires independent definitions. REQ-015 remains unproven for
this feature outside SolidCraft. See Change 0134 for planned proofs and
compatibility boundaries.

## S92 construction sketch frames (Change 0143)

REQ-002/008/010/013: explicit owner-local origin and fixed Euler basis are
retained in SketchIR and lowered to the existing native sketch.create frame.
No separate construction manager or post-extrusion body move. Historical
cardinal datums use the authored frame; oblique supports remain rejected.
Other plane consumers are deferred until separately qualified.
