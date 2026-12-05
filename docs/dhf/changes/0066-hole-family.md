# Change 0066 — Native Hole family

Status: maintainer requested Hole priority (#197); continuation authorized after API review 2026-12-02. Hole-specific syntax was proposed in chat and continuation was requested; treat remaining details as provisional until qualified, not a production compatibility promise.

## Public contract

```python
plate = Box(100, 60, 10)
plate = plate - Hole(d=6).on(plate.top, x=20, y=10)
plate = plate - Hole(d=6, depth=4, direction=Vector(0, 0, -1)).at(20, 10, 5)
```

Hole is an immutable operation, not a Shape or free body. Depth is positive length or Depth.THROUGH_ALL (native omitted depth). Absolute placement identifies the entry on the actual receiver; face placement uses a unique observed Face, with primitive Reference convenience only when proven. No cylinder subtraction. Native through-all starts at the entry and does not drill material above it. Explicit receiver only.

CounterboreHole(d, counterbore_d, counterbore_depth, ...), CountersinkHole(d, countersink_d, countersink_angle=90, ...), ThreadedHole(thread, d=None, depth, direction, hand, thread_depth, modeled=False, ease_out=None) follow in the same step after the basic slice. Preserve symbolic scalar intent; require positive valid dimensions and angles. Thread-specific behavior must be qualified. No standards clearance, drill tip, bridge or to-object added by this change.

## Design impact

Introduce typed target-dependent neutral operation in shape history; keep frontend/IR independent of backend. Reuse receiver identity, named feature tracking and model parameter resolution. Native solid.hole binds one live target. No modification of S42 or earlier snapshots. Preserve body names and ordered transform/copy history. Do not silently downgrade unsupported cases.

## Qualification

First slice explicit absolute entry, blind and through-all; then face placement, counterbore/countersink and threads. Check analytic geometry, named native feature identity, actual entry on composite 8+14 mm boss, independent body isolation, parameter edit/save/reopen, transformed face and feature pattern. Reject unplaced holes, ambiguous face and mismatched owner. Native modeled thread belongs to heavy collection. Run all active-step gates before integration. Keep unqualified slices draft.
