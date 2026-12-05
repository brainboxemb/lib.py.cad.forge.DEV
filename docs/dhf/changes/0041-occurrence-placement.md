# Change 0041 — S18 Occurrence placement

Status: approved by maintainer, 2026-12-01. Issue #96.
Prerequisite: S17 integration and permanent qualification. The scope
decision excluding component/occurrence mirror is approved separately.

## Proposed public contract

~~~python
from forge import Box, Component

with Component("Bracket") as bracket:
    Box(60, 40, 10).move(x=10)

left = bracket.copy()
left.move(x=-100)
left.rotate(z=90)

right = left.copy()
right.move(x=200)
right.at(x=120, rotation=(0, 0, 0))
~~~

One definition, three occurrences. Local solid offset belongs to the
definition. Copy inherits the effective source pose at copy time;
subsequent edits to either occurrence are independent.

| Method | Proposed semantics |
| --- | --- |
| move(x=0, y=0, z=0) | Relative translation in parent axes, mm; keep orientation. |
| rotate(x=0, y=0, z=0) | Relative degrees about own occurrence origin, parent X then Y then Z; keep origin position. |
| at(x=0, y=0, z=0, *, rotation=None) | Absolute origin, mm; None preserves orientation, explicit XYZ-degree tuple sets absolute orientation X then Y then Z. |

Parent/world coincide at root in S18. No orbit about world origin by
default. Local-axis rotations, arbitrary pivot, nested paths, expressions,
constraints and anchor alignment are deferred. Methods on Component
(initial occurrence) and Occurrence affect the same placement and return
self for chaining, intentionally unlike immutable Shape.move()/at().
Only copy creates another occurrence. No public raw matrix interface.

## IR and execution

Preserve ordered semantic placement actions referring to earlier
model-local root identity. Copy before a later source move must not
inherit that move. Serialize references deterministically by root index;
no native IDs in IR. Keep geometry immutable and location-independent.
Reject incomplete/foreign roots and actions in Component/Sketch scopes.
Explicit selection of Component retains its initial placement/actions
but omits copies; Occurrence-only selection remains deferred. Reject
unsupported direct authoring outside model collection rather than discard
actions. Validate finite numeric arguments and rotation tuple length.
Relative rotation composes Rz Ry Rx R (column-vector convention) and
preserves translation; absolute at replaces translation and optionally
orientation. Prefer a small typed rigid-pose helper only as needed.

SolidCraft 0.50.0 occurrence.move accepts relative translate/axis/angle/
origin or rigid matrix, or absolute to/to_matrix. Angles are radians;
capture=true and move_grounded=true allow explicitly authored placement
of automatically grounded initial occurrence without ungrounding it.
Check observed occurrence ID, transform, pending and optional reverted
state. Prove native matrix input/output convention with asymmetric
rotation and nonzero translation; convert at backend boundary only.
No public locking contract until S19.

MitCAD 0.77.0 set_occurrence_transform accepts parent-relative rigid
rotation/translation and capture; grounded occurrences refuse this
command. Explicit move_occurrence BUILD features may move a selected
grounded occurrence while retaining grounding. Record portability gap;
no MitCAD execution claim. Production Forge pinned
538faa7e999b5b40c111d1a7c105bbceb15c7ce5 has absolute Placement(x,y,z,
rotation=(axis,degrees)) and immutable ModelInstance with inherited
copy pose. S18 proposes imperative occurrence methods rather than full
production parity. Parameters, attachment and copy options deferred.

## Approved mirror limitation

Both native placement APIs require proper rigid rotation/translation,
not reflection, scale or shear. Component and Occurrence are not
mirror targets. Maintainer confirmed no component-level mirror feature
or additional step is wanted. S21 is native Shape-level mirror only,
with precise syntax to be reviewed separately. Left/right variants
can be authored in distinct component contexts from original and
reflected shapes. No implicit geometry duplication, linked mirrored
occurrence or kernel emulation.

## Acceptance

- Backend-free: ordered move/rotate/copy/at intent and model-local
  references, input errors, source independence, explicit selection.
- Copy before/after move, repeated translation, noncommuting rotations,
  absolute orientation reset, own-origin rotation and parent-axis move.
- Stub: exact typed requests and observed IDs; reject malformed,
  pending, reverted or wrong pose responses.
- Native: asymmetric offset body, distinct transforms, one definition,
  observed world bounds, captured placement, unchanged grounding of
  first occurrence, save/reopen, actual session evidence.
- Test rotation/translation in combination so transpose and frame
  mistakes cannot pass an identity-only check. Preserve all S17 tests.
- Publish Python source, neutral IR, native model, preview, measurements
  and logs. No reflection feature, lock API, hierarchy or constraints
  in S18. S1–S17 remain frozen.
