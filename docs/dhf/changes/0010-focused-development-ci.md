# Change 0010 — Focused development qualification

Status: maintainer approved 2026-11-30; issue #22, related #6 and #17.
The existing runner has a selection mechanism, but the workflow never
requested it and issue/17 did not contain build.yml.

## Contract

- ci.yml remains the registry of all executable steps and applicable layers.
- A draft PR targeting main/dev uses the checked-in branch-local build.yml
  when present. Its step/layer selection is exploratory, with read-only CI.
  Without the file the draft runs full qualification. A malformed override
  must fail rather than silently fall back.
- A ready-for-review PR always runs full qualification; transitioning from
  draft to ready starts a fresh full run. Remove branch-local build.yml
  before final integration. Permanent branches always qualify all steps.
- Manual workflow runs offer focused, qualification and all-steps modes.
  Explicit step/layer selection and the existing --focus mechanism share
  the same selector. Focused/manual maintenance runs never publish permanent
  evidence. Direct CLI selection supports repeated --step and --layer;
  explicit selections supersede branch focus and are marked exploratory.
  Missing --branch is resolved from the current Git branch.
- Full qualification is still required for acceptance, not merely a green
  focused check. No changes to the trusted publisher on main: it continues
  to reject exploratory artifacts, which are available in Actions.
- No changes to CAD library behavior or previous snapshots. Keep the
  implementation and proof in PR #21 to avoid another sequential CAD run.

## Acceptance

Prove selection precedence, invalid/missing focus, all-layer selection for
one step, one or several selected layers, permanent full selection, and
that static/unit/integration-only runs never start the native runtime.
Prove a real draft PR focused run using step0003/build.yml selection
(root build.yml), inspect its manifest, then remove the override and
request full qualification at the review boundary.


## Observed draft-PR proof

Run 46402685940 at 328110f passed with root build.yml selecting only
step0003, layers static, unit, integration and docs. Logs show
23 structural/tool tests, 73 unit, 5 integration and 1 docs test passed.
Backend was not selected; no native runtime health check or earlier
snapshot ran. Artifact 15371266287 retains the results. The previous
focused run exposed three Ruff formatting differences; these were fixed.
Manual workflow dispatch remains to be verified against the default
branch after reviewed promotion. The available GitHub connector cannot
dispatch new workflow runs.
