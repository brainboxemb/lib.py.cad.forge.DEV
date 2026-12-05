# Change 0182 — Three explicit native verification gaps

Issue #374 T06/T10. On cumulative #452 candidate, subject to its full
qualification. Existing S94 production and API unchanged. These proofs
are distinct from the existing radius-only/full-circle and symmetric
rectangular path example, and from two authored material conflicts.
Do not infer the missing assertions from the old passed examples.

1. Existing material conflict: two isolated native documents/sessions (the public Forge engine marks a
   session failed after a rejected execution); create a
   native user material using the command boundary, then author an
   incompatible case-insensitive definition. In a fresh session also try a built-in name
   with its documented density. Reject both before geometry and
   material creation/assignment, preserve existing definitions and
   empty body inventory; exact diagnostic. Map VER-PRES-EXISTING-CONFLICT.
2. Partial solid circular pattern: one native model/session with three
   independent seeds in separate Z bands. Independently authored
   120-degree start, centered even and reversed centered even positions
   test extent, original identity and reversal. Assert exact centers,
   closed volumes and original body positions, not just radius.
   Map VER-SOLPAT-CIRCULAR-PHASE.
3. Asymmetric path pattern: non-square box with off-center through
   hole, path across a right-angle turn. Independently check body
   bounds, centers, volume and the signed cylinder displacement for
   each copy before and after the saved pitch edit (30 to 50).
   This detects a 180-degree reversal or 90-degree turn, unlike a
   centered box alone. Map VER-SOLPAT-PATH-ORIENTATION.

Only three additional native cases; retain all old tests/IDs/assertions,
no selection reduction. Add owned tests to existing presentation and
patterns collections via their existing module basenames. Focused
qualification first; compare identities and evidence, then full primary
before compatible modeling acceptance. If a native contract fails,
record the actual gap; no production fix or weakened assertion in
this test-track slice. No frozen snapshot or step.txt edits.

## Qualification correction

Run 47503477254 proved the first existing user conflict as MATERIAL_CONFLICT,
then the second call on the same failed Forge session correctly returned
BACKEND_SESSION_FAILED. Reopen a fresh session for the built-in scenario;
retain all conflict and no-geometry assertions. One additional CLI session
is necessary to respect public lifecycle semantics, not a backend defect.
