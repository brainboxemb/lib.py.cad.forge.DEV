# Change 0109 — Targeted archive fetch

Approved 2026-12-04 as extra maintenance between S85 and S86; #347,
PR #379. No modeling step increment or API change.

## Scope and ordered plan

Baseline S85 archive checkout: 216.5 seconds fetching all refs and history;
append/push approximately 3 seconds. Replace all-ref checkout with shallow
exact source checkout and an explicit, blob-filtered fetch of dev, build/dev
and archive/steps. Retain complete ancestry of those refs (required for legacy
tree and parent checks), exact source and evidence validation and atomic
immutable tag push. Do not fetch unrelated tags or build/main history.

1. Change only the archive checkout/fetch policy; keep existing archive logic.
2. Run read-only live GitHub proof against exact S85 source, evidence and tag.
3. Exercise new append, atomic push, replay and corruption checks in a
   temporary real Git remote using the same shallow/filtered fetch policy.
4. Remove the temporary live proof workflow. Stage the qualified patch into
   the next active milestone before final combined qualification and archival.
5. Measure the first actual new snapshot archive and record timing in #347.

## Observed proof

Read-only workflow run [47344101284](https://github.com/brainboxemb/lib.py.cad.forge.DEV/actions/runs/47344101284)
passed against source `f3fcb496ff881cf2185fbb9c4841eda9e0feca28`,
evidence `dbf60613f0931ad05d41e52fb78fc1f47410340a` and immutable
snapshot `c3458f1360f5f3eaba64eef70535c8489f975e6c`.
Checkout and targeted fetch took about 2–3 seconds by job timestamps.
Git reported 11.42 MiB packed after fetch and 11.57 MiB after archive
and full history verification. Only the three required remote-tracking
branches were present; no local tags were fetched. The existing archive
operation returned the unchanged S85 tag; every historical entry verified.
Repeated live proof runs 47344353444 and 47344418823 also passed.
The comparison with the earlier 216.5s fetch is observational, not controlled
A/B; a production append has not yet been timed with this workflow.

The existing archive test now exercises both ordinary and targeted partial
clones, including actual atomic append, repeat, tag and ancestry assertions.
Focused run [47344418941](https://github.com/brainboxemb/lib.py.cad.forge.DEV/actions/runs/47344418941)
passed both archive cases, 156 tooling tests (9 skipped), 1087 unit tests
and selected static/docs checks. One preceding format-only failure was
corrected. No native CAD change, no new native tests or public API.

## Integration boundary

S85 is already archived and must not be qualified/published as a different
source tree under the same step. Keep #379 staged; incorporate its archive
workflow and regression test into S86 before final combined exact-head
acceptance, then verify the permanent archive and update #347. Do not merge
this software PR directly onto the frozen S85 milestone or move any tag.
The modeling step order remains unchanged. Pages and historical maintenance
checkout costs are independent follow-up work; their ref requirements differ.
