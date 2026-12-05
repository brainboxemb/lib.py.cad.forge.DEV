# Change 0033 — S13 independent solid roots and result cardinality

Status: maintainer approved implementation of the S13 scope on 2026-12-01 (#73); implicit root collection explicitly approved on 2026-12-01. S12 candidate run 46603042365 passed and PR #72 merged to dev. Permanent publication is a separate check.

## Public intent

```python
from forge import Box, Cylinder
base = Box(60, 40, 10)
pin = Cylinder(d=10, h=30).move(x=40)
```

During model loading, collect successfully created frontend objects in a context-local authoring scope, retaining only unconsumed roots in creation order. Move/at/attach/on/align consume the child only; a target reference does not consume its owner. Boolean operations consume both operand identities, not equal geometry values. Extrusion consumes the source Sketch or independent profile; sketch-owned entities are not roots. Independent roots require no variable name, explicit list or Model wrapper. Preserve explicit `model` selection when present for historical scripts (including existing validation of invalid values); this is a compatibility override, not a requirement for new models. No namespace scanning. Reset scope even on exceptions; no tracking outside loading. Reusing an immutable operand is allowed and does not resurrect its earlier root. Mixed independent planar/solid roots fail closed at native translation until qualified. Copy remains deferred.

## Execution

ModelIR already owns an ordered tuple of objects; no new model wrapper or IR node. ShapeTranslator appends each root into one command plan and records root result indices. Preserve the existing single-root translate interface for tests. The native backend tracks observed identities for each command as a tuple, and binds only a single live identity when a command requires a target/tool. A final root may have zero, one or several surviving bodies. An operation on an empty or multi-body operand fails with an explicit unsupported diagnostic until there is a qualified policy. Primitive creation still requires one new body. Native response deltas must be consistent with previously observed body identities; unrelated roots must survive. No predicted replacement identities. Native empty/split outcomes must be observed before claiming support; do not emulate geometry or fabricate native success.

## Acceptance

Prove ordered roots and single-root compatibility at frontend/IR; two disjoint and overlapping independent primitives, unchanged cut, empty intersection, split cut; exact connector deltas and malformed identity rejection. Native geometry/count/volume/bounds and save/reopen, independent evidence. If runtime rejects empty or split, record limitation rather than weakening checks. Preserve all prior step examples and active-step qualification. No components, occurrences, general planar regions or production changes. Carry #44 until all required cases qualify. Later component copies retain production copy() semantics.

## Design impact

REQ-009 first concrete proof; REQ-011 result cardinality extension; REQ-014 observed identities remain runtime-only; REQ-016 deferred. Frontend/IR stay backend independent. No extra manager or registry. Snapshot S12 remains unchanged.

## Shared module ownership (approved 2026-12-01)

Move backend-neutral geometric value types and frame mathematics from
`forge/geometry/` to `forge/shared/geometry/`; move the common diagnostic
contract to `forge/shared/diagnostics.py`. Shared has no dependency on
frontend, IR, engine or backend. Geometry may depend on shared diagnostics.
Keep public top-level imports (`from forge import Vector, Axis, ForgeError`)
and modeling contracts unchanged. Internal module import paths change;
no forwarding modules in this experimental snapshot. The existing strict
architecture test must enforce the new ownership. No historical snapshot,
shared CI or production changes.

## Frontend primitive ownership (approved 2026-12-01)

Rename frontend/shapes to frontend/primitives3d and split Shape2D,
Rectangle2D and Circle2D into frontend/primitives2d/shape.py,
rectangle.py and circle.py. Sketch remains a peer in frontend/sketch.py
and owns its context and entity collection. Shape2D depends on Sketch's
internal scope, not the reverse; Sketch does not import 2D primitives.
Keep top-level public imports, immutable modeling semantics and the
existing API categories. Update API bindings, concept mappings and strict
architecture tests; no forwarding modules or historical snapshot edits.
