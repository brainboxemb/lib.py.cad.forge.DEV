# Change 0147 — Archive order across explicitly parked S91 (#421)

S92 modeling and test bundle #416 merged cde3dd926e8703b7056789b7c7e7f2e272d76b01.
Full PR 47398011579 and permanent software/evidence job 47398696711 passed
(1136 unit, 68 integration, 421 native, 221 tooling; 634 launches).
Published evidence 79a7221fdb35b8fad400c543ec53231090f2fe12.
Archive job 145273335365 failed the consecutive-step guard. Remote tip
remains S90 76dea82f399cd53cc9b9e7fcc55a1f636ffd7fcd; neither S91 nor S92
snapshot tag exists.

Maintainer explicitly parked S91 in Change 0141 and #403. Repair the
archive tool to recognize that single recorded non-accepted milestone in
both append and maintenance enumeration. Do not silently allow arbitrary
gaps; never archive the parked milestone or synthesize its tag.
Preserve existing exact source, complete primary evidence, tree equality,
ancestry, parent order and atomic push invariants. No force push or
historical snapshot changes. No modeling/API or production Forge change;
S92's source comparison and qualification scope remain unchanged.

## Ordered work

1. Record explicit parked-step policy in archive.py and share next-accepted
   number calculation between append and maintenance validation.
2. Extend the real local Git remote regression to exercise both consecutive
   and explicitly parked sequences, reject an unapproved gap, reject
   archiving a parked step, verify maintenance excludes it and rejects a
   gap without its policy. Preserve previous negative tests.
3. Full exact-head qualification of the repair PR. Merge onto dev only
   after green; S92 has not yet been archived, so complete one permanent
   qualification of the repaired S92 revision and archive that exact tree.
   The earlier cde3dd9 evidence remains historical evidence; do not rewrite
   or claim it was archived. No new S93 modeling source in this repair.
4. Verify snapshot/step0092 exists with exact repaired accepted source tree,
   first parent S90 archive, second parent repaired source; S91 tag absent.
   Coordinate test-track #374 and record final evidence in active plan.

Future parked milestone numbers require explicit maintainer disposition
and a reviewed policy update; no dynamic inference from missing tags.
