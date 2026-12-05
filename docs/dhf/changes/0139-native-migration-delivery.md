# Change 0139 — Reconciled native test migration delivery

Status: combined read-only qualification candidate, #374. Accepted S89
base 4409c8983e6b1bad37a023ee259f9c058f02033a. This is the second test-track delivery package, independent
of the specification bundle #400 and active S90 #401. Do not merge onto
frozen S89. Do not delay the S90 modeling acceptance for this optional work.

## Exact independently qualified inputs

| PR / change | Fixed source | Evidence |
| --- | --- | --- |
| #402 / 0135 | a012df43eb8b6bdfa1373932194c8600e4c31a06 | full 47381678582 / artifact 15864014650, 11 moved cases |
| #404 / 0136 | 4c62976050b0ce9bd4ef83a9b90b273e4a30dbe0 | full 47382551082 / artifact 15865187372, 7 moved cases |
| #405 / 0137 | df2186b6785df1b930628200229207c1b2e13225 | full 47384390511 / artifact 15866541781, 6 moved cases |
| #406 / 0138 | 580f8bc81b44a5b19e66b304e8865354f3b587d1 | static 47384720240, 14 new tooling cases |

Carry exact source blobs and change documents. Combine only the six
legacy-entry removals, four collection dependency path substitutions and
eight composition proof path substitutions from the accepted S89 files.
Preserve all primary/extended/retired and collection memberships. The six
module names are test_direct_hole_pattern_native, test_hole_inferred_direction_native,
test_cadmath_native, test_parameter_units_native, test_direct_vent_pattern_native,
and test_shape_patterns_native. The fixture and assertion changes were
independently qualified; no new test-body edits in this delivery.

## Acceptance and handoff

1. Full existing read-only primary qualification; compare exact collected,
   selected, omitted and retired identities with accepted S89 (artifact
   15861564046), explicitly mapping six moves.
2. Expect all 411 native, 1105 unit and 59 integration cases unchanged,
   184+14 tooling passed / 9 skipped, no composition changes apart from
   exact paths, same 613 native CLI starts and three containers. Verify
   actual evidence; the audit should flag intentional added tooling cases.
3. For next compatible modeling step, stage non-build changes; reconcile
   only six legacy removals and four/eight path substitutions against the
   current configuration. Do not copy branch build.yml or change ci.yml,
   step.txt, production source, API, or accepted snapshot.
4. Full exact combined modeling qualification remains mandatory. Keep
   original candidate evidence until integration is verified; supersede
   the individual PRs only after acceptance. No new gate or automatic
   selection. #400 stays the priority S90 handoff.
