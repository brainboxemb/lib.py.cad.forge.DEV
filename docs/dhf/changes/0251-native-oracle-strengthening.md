# Change 0251 — Strengthen observed Hole and profile geometry

Refs #374 (T10). Working base: merged S111 source
`75fdccac00035dc041c6128b2e07b7be7781937a`. S111 permanent qualification was in progress during
independent preparation; this branch is not part of S111 acceptance.
No new milestone allocation or gate change.

## Scope and design impact

The existing reusable seat test proves native command directions, analytic
volume, bounds and bore locations across initial construction, reopen and
eight distinct edits. Its observed face data can independently prove each
seat's cylindrical radii and orientation, and the countersink angle and
axial placement without extra runtime requests.

The existing profile grid and nested-point examples already measure
volume. Add independent closed-body and bounds checks using the same
measurement. Retain the distinct select/exclude/inside/outside/both cases.
Correct the stale wording of VER-PROFSEL-NATIVE-IDENTITIES: the existing
mapped test explicitly verifies initial and grown identities and observes
a deletion error. No new specification or ID, and no claim that aggregate
volume establishes each boundary identity.

## Ordered work and acceptance

1. Replay candidate S111 artifact 15999663282. The retained face data
   matches sixteen cylinders (four at each expected radius) and four
   cones in ten states. Independent coordinate/radius/axis/angle/apex
   checks use 1e-6 absolute tolerances in the corresponding units.
   Five isolated mutations of copied observations (wrong axis, radius,
   duplicate center, cone angle and cone depth) are rejected.
   All five profile examples have one closed body and expected bounds
   before and after the edit.
2. Strengthen assertions in the existing tests without removing old
   assertions, adding CAD commands, modifying fixtures or changing
   the public API, production source, input geometry, edits or test scope.
   Extend the existing VER criteria to describe the actual assertions.
   Keep T09 ownership migration separate.
3. Run cheap source gates then full primary candidate qualification;
   compare exact case identities, semantic links, saved evidence and
   native command sequences against S111. Do not equate replay with
   executing the modified test suite.
4. Integrate with a later compatible milestone only after S111 permanent
   qualification and archive are verified. No software merge on frozen
   S111, no production or external repository edits.
