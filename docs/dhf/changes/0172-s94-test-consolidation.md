# Change 0172 — S94 test consolidation and join-lineage traceability

Issue #374. Accepted S94 source 20199281e7d68dc9833647116fd748861955ae89;
permanent 47452535471, immutable snapshot bdf6d1c224e1d0eb5263f12c14cf2d28ff24a973.
Current development base 0a9486c6813fb7708ac1bc812833f3375e8539d8
contains only subsequent governance documentation.

## Scope

Consolidate exact independently qualified non-build payloads from #445
(presentation, Change 0168) and #446 (construction frames, Change 0170).
Their focused runs 47499935644 and 47500491133 passed. The first #446
attempt rejected an inconsistent branch build configuration before tests;
no test assertion or gate was changed to obtain success.

Map the accepted Change 0167 Boolean join-edge contract to existing
frontend, backend and native proofs. This adds only specification,
verification and pytest markers, no assertion, API or implementation
changes. Use the existing owner layers and exact test node identities.
Limit the criteria to assertions present in the existing tests. The
ordinary join no-query runtime guarantee, modifier-specific native chamfer
proof, and standalone consumer MFT acceptance must not be inferred from
the existing fillet or pure planning tests.

## Acceptance

1. Preserve all non-build blobs of #445 and #446 exactly; replace only
   branch-local build configuration with an all-layer, full-primary candidate.
2. Keep the S94 public contract and production source untouched. All 425
   native test identities and omitted/retired inventories must match S94.
   Only the thirteen already qualified construction-frame unit cases may
   increase the executable inventory.
3. Independently compare actual artifact JUnit and verification mappings
   to permanent S94 and both focused candidates. Check all existing
   logical IDs, exact node identities, statuses and newly mapped cases.
4. Supersede the two focused PRs only after combined qualification and
   evidence audit. Stage for the next compatible modeling acceptance
   boundary; do not merge on the frozen S94 step or modify its snapshot.
   No stable promotion or external repository edits.
