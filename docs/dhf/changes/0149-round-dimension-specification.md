# Change 0149 — Round dimension specification and native ownership

T06/T09 follow-up under #374 on the S92 source cde3dd926e8703b7056789b7c7e7f2e272d76b01.
Its permanent primary evidence 79a7221f passed; archive closeout #421 is
independent. Document existing size aliases, not new primitive behavior.

## Scope and ordered checkpoints

1. Record shared round-size specifications and SolidCraft saved-edit
   realization for Circle2D, Cylinder, Sphere and Cone. Reuse all four
   canonical API definitions, including legacy positional Sphere radius
   and the explicit zero Cone tip. Avoid duplicating signatures.
2. Map four existing frontend logical tests and one saved-edit native
   logical test. Move only test_round_dimensions_native.py to
   integration/forge. Preserve every parameter case, geometric assertion,
   explicit parameter cycle check, query/session count, and saved filename.
   Use native_case, forge_session, native_query; the fixtures retain phase
   wire traces. Update one exact dependency path and remove one legacy
   qualification entry; preserve primary and collection membership.
3. Focused basic-3d qualification and verify five mapped logical IDs and
   26 concrete cases; no added or removed tests. Full primary evidence
   before integration. Compare exact node and JUnit outcomes against
   permanent S92 with migration_audit and one explicit old-to-new path.
   Verify unchanged composition, runtime and existing verification links.
4. Stage for a compatible modeling milestone; no direct dev merge while
   S92 archive is being repaired or after it is frozen.

## Limits

Only the tested size conventions and supported saved edits are specified
here. General axis orientation, arbitrary anchors, cone topology changes
from apex to planar face, Torus dimensions and complete invalid-input
coverage remain separate contracts. No new CAD implementation, API,
qualification gate or native case is introduced.
