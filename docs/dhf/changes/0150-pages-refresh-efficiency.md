# Change 0150 — Avoid redundant shared PR Pages refreshes

Independent maintenance candidate under #366/#374, based on the qualified
S92 source cde3dd9. Keep exact source and evidence freshness checks.
Do not modify the stable branch or merge into the pending S92 archive.

## Observed issue

The unclaimed build/pr lane has not changed since 2026-11-30 (b9c7b4ea).
Nonetheless Shared PR output dispatches Pages after every successful event,
even when the replacement tree is identical. Main Pages attempts
47395972941 and 47398420101 failed the existing freshness checks. In the
latter interval build/dev advanced to 79a7221f. A prior full checkout took
248 seconds; a later one took 316 seconds. These are CI observations,
not a measured benchmark of this candidate.

## Ordered checkpoints

1. Return a boolean from the existing trusted PR evidence publisher:
   true only after successful push, false for an identical tree.
   Report the result via the GitHub step output; preserve claim validation,
   exact revision, safe extraction, normal fast-forward push and isolation.
2. Skip the automatic Pages dispatch on unchanged evidence. Manual Shared
   PR output dispatch and explicit workflow reruns still request Pages
   (including retry after a push succeeded but the dispatch failed).
   Permanent qualification, maintenance and direct Pages dispatch retain
   their existing behavior. Use shallow trusted main checkout for this
   workflow only; it explicitly fetches build/pr and never traverses
   historical source. No changes to Pages checkout or Hugo configuration.
3. Diagnose freshness failure by listing every moved ref and exact old/new
   identity, without accepting stale data. Keep both existing checks.
4. Real Git regression for changed/identical/rejected publication and a
   shallow main clone, including bootstrap and update; test the GitHub
   output for both outcomes. Existing source/claim checks remain mandatory.
   Static-only qualification, then review the workflow conditions.
5. Stage for a compatible modeling step. A separate reviewed default-branch
   infrastructure-only delivery is needed before the actual workflows use
   this change. Measure the live dispatch count and job timings afterward.

No new permission, release, concurrency, branch protection, model or
qualification policy. Do not promise that fewer dispatches alone eliminate
freshness conflicts while dev or evidence genuinely moves.
