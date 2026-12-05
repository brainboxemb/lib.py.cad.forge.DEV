# Change 0133 — Reconciled test-track delivery bundle on S88

Status: combined qualification candidate, #374. This bundles already
independently qualified test-track changes; no new modeling step or API.
S88 accepted base 0b9c1877f2238d093aa5161864de3a7c914bed23. S89 #395 owns
the priority radius/mirror fix. Never merge this candidate onto frozen S88
or make S89 wait for it.

## Inputs and exact scope

| Candidate | Fixed source | Combined scope |
| --- | --- | --- |
| #391 / 0126 | 9366441a82d5ec411626212cc2aa9e46bef24b39 | 24 remaining paths after #388/#390 accepted in S88 |
| #392 / 0127 | 7f25aa1130d3d129f96ba2a9f41cf4944a2ae47d | three non-build files |
| #394 / 0128 | e983a8ba343e819bc16817af48ec8293e9b1b12c | two non-build files |
| #396 / 0130 | d295e7c3e67b451ea64a6fb10072735fa66c1a13 | two module renames, doc and two legacy-entry removals |
| #397 / 0131 | 741a55207ac09a3b96578378305b402dfe7f9fb6 | doc and four passing unit cases, now with actual VER marker |
| #398 / 0132 | 8791fe79e67425e3086de8a7ab46051f4caf8d9f | three non-build files |
| #381 | 04f7a85e00ffc7ad2b726387e4a7c9a1f84ead90 | six design/authoring docs; proposals remain proposals |
| #393 | 14333bdc2295a441c85b6e0e0a6021edc7d6ecde | portable synthetic renderer tests only; actual renderer already #391 |

All existing #391 target paths were audited against accepted S88 before
staging. Carry exact source blobs except the literal #397 marker, its
corresponding #391 declaration test expectation (previously unmapped), and
branch-local build.yml. No production source, API YAML, ci.yml or step.txt
changes. The approved stable-lane review for #393 remains independent.

## Acceptance and handoff

1. Full read-only primary qualification of this combined S88 candidate.
   Expected four additional unit nodes, native inventory identical under the
   two explicit path renames, all 24 VERs linked, 85 exact passing mapped
   cases. Actual report rather than count alone is the proof.
2. Compare actual manifests, collected/JUnit IDs and runtime to accepted S88.
   Inspect verification matrix and report with the new advisory delta tool.
3. Stage non-build changes for a compatible modeling milestone. Reconcile
   only the two legacy removals with its qualification.yml; retain all new
   modeling tests and other changes. Do not copy branch build.yml or advance
   step.txt; do not overwrite concurrent docs/plan.md or ci.yml.
4. Full combined exact-head acceptance is mandatory on the modeling branch.
   Close superseded candidate PRs only after accepted source audit, not merely
   because this bundle passed.

No enforcement of new VER obligations or backend binding schema is enabled.

## S89 reconciliation

S89 was accepted separately at 4409c8983e6b1bad37a023ee259f9c058f02033a; permanent run 47378905829
passed. Original combined S88 candidate 996f1e66/full 47375889950 passed
24/24 VER, 85 linked passing cases, 402 native. Reconcile onto accepted
S89 in the existing test-only PR: retain all seven non-overlap S89 files
including its radius-domain regression and ci.yml, carry only the two
legacy removals in qualification.yml, and select S89 in branch-local
build.yml. Full read-only S89 qualification; stage only for S90 or later.
No accepted source or tag is modified. Review new native nodes against
S89's accepted inventory rather than the older 402-case S88 baseline.
