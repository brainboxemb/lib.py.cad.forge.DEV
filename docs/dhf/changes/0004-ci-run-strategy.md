# Change 0004 — All-step regression and run strategy

Status: maintainer approved the scope and default strategy in chat on 2026-11-30; implementation and qualification pending. Issue #6.

## Design

Separate selection (full qualification, focused work-branch override, all-step maintenance) from failure strategy (continue-on-error or fail-fast). Use one runner and one shared execution path. The default in ci.yml is continue-on-error. An explicit CLI or dispatch strategy overrides a valid work-branch build.yml strategy, then the repository default. All-step maintenance ignores the entire branch override and defaults to continue-on-error. Permanent qualification ignores branch-local overrides.

The runner executes a small ordered list of named checks for each selected step. Each check declares actual prerequisites. Record passed, failed, blocked, or not_run. Unselected layers are not_applicable. Stop on first failure only in fail-fast mode; otherwise continue independent checks and snapshots. No new runner or workflow per strategy. Pytest receives -x only in fail-fast mode.

Use the installed shared tool environment for source-only checks (Ruff and API extraction), independent of the step's installation. Keep type checks and runtime tests in isolated step environments. Clean package installation is a separate prerequisite for script integration tests. API validation depends on successful API generation, not on unrelated lint/test results. Log each command and its output. Retain per-step manifests and an aggregate summary even when checks fail. Failed/blocked required checks, or incomplete selected work, fail the overall run.

Manual all-step maintenance uses workflow_dispatch with mode all-steps and optional run_strategy; no publication credentials. Ordinary permanent qualification publishes only complete green manifests. Focused runs and maintenance evidence cannot qualify permanent publication. Preserve one active runner and the same composite qualification action.

## Acceptance

- Prove both strategies with controlled check and step failures, including dependency blocking and skipped work.
- Prove selection and strategy precedence, plus all-step discovery and ignored overrides.
- Prove real current step through CI; manual dispatch availability depends on the workflow being present on main.
- Record summary and per-check logs, including failures; never replace the last qualified build with partial evidence.

## Scope

Changes shared CI tooling only; no change to step0001 CAD API or frozen model snapshots. Issue #5 can be integrated separately. Later backend checks must declare their own prerequisites; no backend runtime is introduced here.
