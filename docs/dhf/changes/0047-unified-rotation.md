# Change 0047 — Unified rotation API

Status: explicitly approved by maintainer 2026-12-01 (#129).

## Public contract

Shape, Component and Occurrence support exactly the same two typed call forms:

```python
obj.rotate(Axis.Z, 45)
obj.rotate(axis=Axis.Z, angle=45)
obj.rotate(z=45)
obj.rotate(x=30, y=45, z=90)
```

Axis is a principal axis; XYZ values are keyword-only degrees. Missing axis/angle, mixed forms, invalid angles and numeric positional XYZ are rejected. The last is a deliberate source compatibility break relative to DEV S18–S22 Component and Occurrence. Production Forge and accepted snapshots remain unchanged.

## Design impact

Share call-form normalization in the frontend; keep body IR and occurrence PlacementIR distinct. Preserve parent-axis order, pivot, placement history, definition identity and return-handle behavior; Shape still returns a new handle, Component and Occurrence return the same handle. No backend changes, arbitrary axis, explicit pivot, or combined transform. Preserve existing per-operation zero-angle and angle-validation behavior. Requirements REQ-002, REQ-010, REQ-016 and REQ-005 remain applicable.

## Qualification

Compare all three axis call forms for each principal axis and both placement receivers. Reject mixed, missing and numeric positional forms. Exercise Axis/angle in the existing occurrence placement example against its unchanged independently authored IR and connector fixture and native geometry/pose tests. Generate and validate both overloads in public documentation. Run all S23 gates before merging. Compare with pinned production revision 538faa7e999b5b40c111d1a7c105bbceb15c7ce5; no production API changes authorized.

## Ordering

Insert S23 after accepted S22; topology and attached-sketch reviews shift provisionally to S24/S25 and remain unapproved.
