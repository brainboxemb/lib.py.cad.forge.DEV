# Change 0071 — Native straight slot family (S48 preparation)

Status: maintainer approved 2026-12-02 (#177). Implementation follows S47 acceptance. Preserve production constructor vocabulary.

```python
SlotCenterToCenter2D(p0, p1, width)
SlotOverall2D(p0, p1, width)
SlotCenterPoint2D(center, end, width)
```

The first constructor specifies the two semicircle centers; the second specifies the two overall axial ends; the third specifies the midpoint and one semicircle center. Positive width; nondegenerate center spacing, and overall length strictly greater than width. Existing Shape2D placement, Sketch and extrusion conventions. Typed neutral intent retains the authored variant and points. No synthetic Path2D for a backend that supports native slots.

SolidCraft 0.53 commands sketch.slot.center_to_center, sketch.slot.overall and sketch.slot.center_point expose width expressions and return a construction centre_line, middle, and exact created points/curves/constraints/dimensions. Bind boundary and all construction IDs from creation evidence, verify with sketch.inspect. Check actual native endpoint expression support, including horizontal and vertical symbolic coordinates, before promising arbitrary symbolic rotation. Fully constrain the intended datum/axis/length independently of width: for overall length the centerline distance is overall minus width; for center-to-center it is fixed by the two authored centers. Avoid underconstraint like the rounded-rectangle case. No extra editable proxy parameters. Preserve construction identity under patterns/mirror; #179 remains a tracked regression.

Acceptance: analytic area = width*center_distance + pi*(width/2)^2, closed solid and exact line/arc boundaries, both orientations and translated placement, independent width/length edits after save/reopen, native command and identity evidence, sketch and standalone authoring, no tolerance relaxation. Separate heavy pattern/rail collection if measured necessary; full active-step gate remains mandatory. Curved variants follow S49, not part of this straight-slot contract. Compare production slot-family at pin 538faa7e999b5b40c111d1a7c105bbceb15c7ce5, then qualify actual mounting rail #175 in S50.
