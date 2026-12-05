# Testing, CI and evidence design

Status: accepted direction. Select concrete tools/configuration during S0/S1, after review.

| Layer | Scope | Runtime |
| --- | --- | --- |
| L0 static | Ruff lint/format, type check (Mypy candidate), public-first and import boundaries via small targeted AST checks if needed | None |
| L1 unit | Public and internal logic, IR validation, deterministic representations | None |
| L2 integration | Real user Python scripts in a clean step environment; verify IR and generated API docs | None |
| L3 backend contract | Adapter calls and engine results/errors with a controlled fake transport where appropriate | None |
| L4 runtime | Real CAD engine execution, inspect dimensions/volume/body count | Separate setup |

Pytest and coverage are proposed. Do not duplicate every assertion at all layers. Evidence comes from relevant tests rather than separate unverified examples. Keep assertions independent of generated actual values. Avoid expensive runtime startup per test; batch compatible cases.

~~~text
build/step0002/
  manifest.json
  tests/ (JUnit XML, coverage)
  examples/single_box/
    ir.json
    execution.json
    verification.json
    preview.png (if available)
  docs/ (API JSON and Markdown)
~~~

The manifest records step, source commit, selected layers, status, tool/runtime versions and artifact paths. Runtime output is conditional; skipped/not configured is not success. No backend installation in S1.

## CI and setup

One centrally owned workflow/entrypoint dispatches selected steps and layers. Reuse template.cad.library and tool.cad.ci where suitable; prove generic changes in their owning template before adoption. Establish minimal local and remote S1 gates before adding selection machinery. A branch-local build override is a proposed validated selection of steps/layers, not a second runner. PR checks use focused selection, cannot publish permanent evidence, and must not silently bypass required gates. Permanent lanes use appropriate qualification, preserving artifacts for unaffected frozen steps with explicit provenance if reused.

Source branches: main, dev and short-lived issue branches. Generated output: build/main and build/dev, created by successful publication when infrastructure is proven. No Pages requirement for S1; publishing Markdown evidence can precede a site. Documentation-only changes should not launch expensive runtime tests.

Backend setup (S2): record version/pin, installation, health check, invocation, cleanup and evidence. No automatic external runtime startup on import. Document how to run each layer locally.

## Runner policy

Use one active GitHub Actions runner per CI run. Keep qualification, evidence generation and permanent publication in the same job/workspace. Do not chain a separate publishing runner or upload/download artifacts as an internal handoff. The PR and permanent jobs are mutually exclusive to keep PR credentials read-only; a shared composite action owns qualification. Upload evidence for user inspection, including failed runs. Publish to build/dev or build/main only after successful full qualification of the corresponding permanent source head; never from PRs. Cancel superseded PR runs. Split work across runners only for a demonstrated technical constraint and a reviewed design decision.

## Run strategy

Selection and failure strategy are independent. ci.yml defines the default;
build.yml may override it on work branches and CLI/dispatch may override
explicitly. All-step maintenance ignores build.yml. Continue-on-error runs
independent checks and steps, while fail-fast stops at the first failure.
Only actual prerequisites block a check; unrelated source checks and evidence
generation remain available. Manifests distinguish passed, failed, blocked,
not_run and not_applicable; raw command logs and aggregate summaries are
retained. A failed or incomplete run never qualifies publication.

## Shared PR evidence slot (#16)

The shared build/pr output is not permanent qualification. The exclusive
pr-output label claims the slot; conflict blocks candidate publication.
A separate trusted default-branch workflow is the explicit security
exception to the same-runner publication policy: candidate CI stays
read-only, and the publisher consumes its data artifact without executing
candidate code. It replaces only build/pr, including failed evidence or
status-only unclaimed/conflict/waiting state. Pages renders /pr/ and
records the PR, head, merge revision, run and conclusion. Main/dev retain
their existing success-only publication. No separate CAD run for Pages.


## Focused development (#22)

Draft PRs use the validated branch-local build.yml if present; ready-for-review
PRs use all configured steps and layers. The transition to ready triggers a
new full qualification. Remove the branch-local file before integration.
The local runner also accepts explicit repeated --step and --layer selection;
manual Actions offers focused mode with optional step and layer. Explicit
selection is always exploratory, including on main/dev. A missing focus
selection is rejected, and an invalid build.yml never silently falls back.
Focused results stay in Actions; the trusted shared PR publisher continues
to require full qualification. No native runtime is started unless the
backend layer is selected. Full acceptance remains mandatory.
