# Change 0029 — S10 surface-relative placement

Status: APPROVED. Issue #61. Maintainer approved the proposed on/align
contract 2026-11-30. No public Placement abstraction for now.
S9 is qualified on dev at 1b774c82; do not modify earlier CAD snapshots.

## Public API proposal

Three families: move/at (coordinate positioning), attach (explicit
frame mating), on/align (surface-relative placement). None performs a
Boolean or creates an independent body implicitly.

```python
plate = Box(60, 40, 10)
pin = Cylinder(d=8, h=20)
model = plate + pin.on(plate.top, x=10, y=5)
```

`Shape.on(target: Reference, *, x: float = 0, y: float = 0) -> Shape`

Use the child's local bottom by default, not its constructor origin or
world-bounds Anchor.BOTTOM. Mate it to the target datum as in S9 attach,
then apply x/y in the target reference frame, in mm. Zero offset places
the child's bottom at the target point. Side mounting rotates a vertical
cylinder as in attach. No normal offset or custom child selector; use
attach when the child datum must be selected explicitly. Accept primitive
cardinal datum targets only, not origin/center or actual topology faces.
Sphere datums remain virtual tangent points; avoid implying a planar
contact surface or guaranteed successful union.

```python
a = Box(60, 40, 10)
b = Box(20, 40, 20).move(x=40, y=5)
b = b.align(a.top, b.top)
# b center: (40, 5, -5); its top is at z=5.
```

`Shape.align(target: Reference, child: Reference) -> Shape`

For parallel or antiparallel cardinal datum planes, translate along the
target normal by dot(target.point - child.point, target.z). Keep the
child's orientation and its two tangential coordinates. Unlike attach,
do not make reference points coincide or rotate the child. Reject
nonparallel normals, origin/center, invalid ownership and composites
with structured diagnostics. No axis mask, automatic rotation, or
implicit join. A zero normal displacement is valid. Reference frames
describe construction planes, not queried CAD faces.

## Implementation boundary

Use existing S9 Reference and Frame calculations. Retain the source
reference, target snapshot and authored offsets/operation in neutral IR;
avoid creating an additional placement manager or copying frame math.
Reuse the existing attachment transform for on and the projection for
align. Keep native primitive lowering and observed body binding. Preserve
the authored origin, named reference direction, move/at behavior and
immutable inputs. Use AttachmentIR with optional surface_offset for on, and AlignmentIR
for translation-only projection. Both retain owner snapshots; no
persistent native constraints or feature history claims. Limit initial
child inputs to primitives supported by S9; reattachment/composite
references, general rotation and sketches are separate designs.

Production Forge Shape.on(target, face=Faces.TOP, offset=(0,0)) maps
cardinal faces to Anchor and uses child Anchor.BOTTOM. DEV's reference
syntax and local frame x/y replace that signature deliberately.
Production assembly alignment is not established as equivalent by this
review; no compatibility claim.

## Independent qualification cases

- On top at zero and nonzero offset: parent Box60x40x10, pin d8 h20.
  At x=10,y=5 expect pin base (10,5,5), +Z axis, joined volume
  24000 + 320*pi mm3, bounds (-30,-20,-5) to (30,20,25).
- On right: target frame tangent +Y and +Z; x=4,y=1 gives pin base
  (30,4,1), axis +X; check native join and actual bounds. Verify
  local offsets for moved/oriented owners.
- Align top-to-top: above example gives child bounds (30,-15,-15) to
  (50,25,5). Qualify the child independently; target is a construction
  reference, not a second body. Also verify side alignment, antiparallel
  normals, no-op and explicit failure for nonparallel normals/wrong owner.
- Confirm all S9 contracts unchanged, source-derived API, geometry
  directory, independent IR and connector fixtures, native measurements,
  design log and full CI. Carry #44 forward.

REQ-001/002/003/010/021/024/026/027: pure placement and verification.
REQ-012 actual topology, REQ-013 native parameter edits, REQ-009 and
REQ-016 multiple bodies and assembly ownership remain deferred.
