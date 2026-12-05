# Change 0021 — Visible triple join example

Status: maintainer approved 2026-11-30; issue #41.

The previous S5 triple_join is geometrically valid (4200 mm³, one
closed body and three features), but its lower 10 mm square is
occluded by the 20 mm square above in the isometric preview.
Change the bottom box to 30 × 30 × 5 mm. Middle and upper boxes,
placements and union order stay unchanged. Expected volume is
4500 + 3200 + 500 = 8200 mm³. Bounds are [-15,-15,-2.5] to
[15,15,15.5]. Verify three actual native commands and a new preview.

Update the independent expected IR and wire fixture, native geometry
test and API usage. Preserve moved_join as the original overhang
regression. This is an explicitly authorized example-only correction
to S5, not a change to Forge library source or other snapshots.
REQ-008/011/025: clearer visual evidence, same semantics.
Multiple views are not part of this minimal correction.
