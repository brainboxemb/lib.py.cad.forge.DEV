# Agent guidance

Read this file and README.md, docs/notes/plan.md, docs/notes/handoff.md, docs/dhf/requirements/README.md, docs/dhf/architecture/README.md and docs/dhf/risks/design-impact.md on the active development track before implementation. The default authoritative working track is dev; use exp or another named track only when explicitly selected. Inspect live issues and PRs. If an explicitly selected new track is not initialized, read its approved baseline proposal.

Follow [meta.cad.solidcraft](https://github.com/brainboxemb/meta.cad.solidcraft/tree/main):
[Python coding style](https://github.com/brainboxemb/meta.cad.solidcraft/blob/main/docs/python-coding-style.md),
[engineering principles](https://github.com/brainboxemb/meta.cad.solidcraft/blob/main/docs/engineering-principles.md) and
[development models](https://github.com/brainboxemb/meta.cad.solidcraft/blob/main/docs/repository-development-models.md).
Engineering text is English; user interaction follows the user's language.

- Document changes and design impact before implementation; obtain explicit approval before implementing the change.
- Public/high-level definitions first; private helpers later. No unnecessary wrappers or speculative managers. Use type hints and Google-style public docstrings.
- Keep frontend and IR free of engine/backend dependencies. Forge Engine owns execution, not frontend semantics.
- Maintain exactly one active root package (`src/forge`, `tests`, `examples`, `api`); `step.txt` identifies its milestone. Never create a new step directory. Each accepted milestone is an immutable standalone Git snapshot on `archive/steps`, tagged `snapshot/stepXXXX`; never merge that lane back or rewrite tags.
- Maintain root `design-log.md` for the active milestone, separating accepted decisions, temporary limitations and deferred questions. Link unresolved items to issues and review triggers in the active-track plan; carry them forward explicitly until resolved or superseded. Historical logs are retrospective documentation, not permission to change frozen implementation.
- Each new step's design log must compare public contracts against a pinned production Forge revision: preserved behavior, extensions, deferred compatibility gaps and breaking changes. Do not silently equate deferred features with compatibility or change production Forge.
- Prove contracts at the cheapest reliable layer. Use executable user examples and retain useful evidence. Batch compatible expensive runtime tests.
- Follow [test architecture and review guidance](docs/dhf/architecture/testing.md) for new tests. A backend integration test consumes neutral IR/native commands, not frontend constructors or the Forge engine. Describe the test contract in code before adding expensive native coverage.
- Work on issue branches and PRs into dev; promote dev to main after review. Current governance, plans, handoff and accepted development state belong on dev (or the explicitly selected working track). Main is the stable release lane and points agents to the active track; do not maintain a second live plan on main. Never invent merge automation before policy exists.
- Reuse shared CI/template ownership; do not modify production Forge or external repositories without a separate approved change.

## Production parity and execution efficiency

Maintainer-approved 2026-12-03. For planned restoration of an existing
production Forge feature with the same public contract, reuse the pinned
production implementation, native command sequence, known limitations,
examples and tests as the baseline. This is standing approval for routine
parity implementation within the existing architecture; document the change
and comparison first, but do not require a separate design-only review or
native feasibility PR for already proven behavior. Escalate actual public
contract changes, new architecture, new behavior, or unresolved incompatibility.
Put optional extensions in separate roadmap items rather than blocking parity.

- Prefer a single implementation PR per step. Reuse existing native evidence;
  use isolated probes only for genuinely unknown or risky native behavior.
- Format/lint/type-check and run targeted tests before expensive CAD runs.
  When local execution is unavailable, use focused cheap CI layers first;
  fix cheap-gate failures before requesting another native run. Batch new
  native cases; retain full exact-head and permanent acceptance gates.
- While CI runs, implement the next approved independent work package;
  prepare later designs from actual production code, not repeated speculative
  redesigns. Do not stack unaccepted dependent implementations.
- Measure progress by accepted user-facing capabilities and remaining consumer
  blockers, not number of commits, probes, or inherited regression tests.
- Report only verified execution and qualification. Do not promise unattended
  work. Preserve frozen snapshots, ordered merges, branch protection and all
  required final quality gates.

## Autonomous development workflow

Maintainer-approved 2026-12-01. The change-driven model remains in force:
approve the public contract and design impact before implementing it. That
approval authorizes the entire implementation and qualification cycle; it is
not necessary to ask again for routine implementation choices.

- Work through an approved step end to end: implementation, tests, documentation,
  qualification, diagnosis and repair, review of evidence, and merge to dev.
  Merge only when the required current-head checks pass and acceptance criteria
  are met. Preserve the existing review requirement for promotion to main.
- Every change document contains an ordered work plan, dependencies, expected evidence and acceptance checkpoints. Configure build.yml when creating the branch; use ci.yml for final active-only acceptance. Historical qualification/publication is explicit maintenance, never part of routine CI. While CI runs, continue independent approved work packages, rather than repeatedly polling. Wait only for decisions that genuinely depend on a result.
- Ordinary Markdown-only changes, including AGENTS.md, do not execute software qualification on any track. Executable contracts, test inputs, code and CI configuration remain build-relevant. A triggered workflow may report that there is nothing to build. Final acceptance must still qualify a code-changing PR at its current head.
- Use substantial coherent work batches. Do not stop merely because a commit
  was created, a PR was opened, or CI is running. Correct ordinary bugs,
  formatting, typing, tests and documentation independently. Internal refactoring
  is permitted within the approved design and scope.
- Complete one active modeling step at a time: implement, qualify, merge to dev,
  publish its accepted evidence, and archive its exact revision before starting the next dependent step.
  Design preparation may continue, but do not stack unaccepted implementations.
  Consumer catalog, Extended and Pages work remain independent; do not wait
  on their PRs or jobs before continuing Forge development. Preserve frozen
  snapshots. Do not hold an accepted Forge step for a consumer migration.
- Run the cheapest reliable checks first (format, lint, types, unit and scripted
  integration); use focused active-step qualification during development.
  Batch native tests, retain command/identity and geometric evidence, and run
  the required final qualification. Keep source-only documentation assertions in
  test_docs_contract.py, separate from actual native evidence in test_docs.py.
  Do not weaken assertions or bypass gates
  to obtain green CI.
- Escalate only material public API decisions, compatibility breaks, architecture
  changes, scope changes, or blockers requiring maintainer input. Do not treat
  design preparation as approval for implementing an unapproved public contract.
- For an approved continuation request, aim for a substantial uninterrupted work
  batch of approximately 30 minutes when the execution environment permits it,
  or the longer duration explicitly requested by the maintainer. This is a
  work-batch target, not a reason to idle, a minimum duration, or a promise of
  runtime beyond the available session.
- Do not end a work batch merely to issue an intermediate status report. Avoid
  routine progress commentary after each commit, PR, test or CI result. Continue
  with the next useful approved task, diagnosis, repair, qualification or
  evidence review instead. Consolidate results into one meaningful report at
  the end of the batch.
- Interrupt only for a material decision requiring approval, a genuinely
  blocking condition, a requested scope change, or an execution limit. Report
  verified milestones, remaining risks and decisions accurately. Never imply
  unattended background progress or claim a duration that was not achieved.

## Merge policy — maintainer-directed 2026-12-05

All merges remain explicit, evidence-based repository actions. Use the
[shared merge-policy workflow on main](https://github.com/brainboxemb/lib.py.cad.forge.DEV/blob/main/.github/workflows/merge-policy.yml)
via the owner-authorized `/merge` command on the PR. Never choose a merge method
in a direct GitHub API call or use the merge button instead of the policy.
The shared policy selects squash for temporary branches and merge commits
only for direct promotion/synchronization of configured permanent tracks.
Current-head checks and PR freshness are mandatory. Once a software merge is
complete, verify its permanent qualification and accepted archive before the
next dependent step. Markdown-only merges must not republish a frozen step.
Reviewed `/merge-resolved` conflict recovery requires explicit qualification
of changed software. Repository-level protection changes require separate
administrative access; the existence of direct API options is not permission
to bypass the policy.

The S94/S95 development ancestry was repaired without changing source trees,
qualified evidence or immutable snapshots. See
[history repair record](docs/dhf/history/development-history-repair-20261205.md).
Do not merge the pre-repair backup branches into dev. Rebase any old work onto
the repaired dev ancestry, preserving its changes and original backup.

## Step completion retrospective

Maintainer requirement 2026-12-04: report each accepted step's actual scope,
public/architecture changes, reuse, exact revision and snapshot, verified
qualification and remaining blockers. Separately report execution efficiency:
measured elapsed and CI times where available, failed/repeated runs and causes,
work performed during CI, necessary dependency waits versus avoidable idle or
polling, unnecessary design/test complexity, independent decisions and next-step
improvements. Distinguish unavailable measurements from observed facts. This
is normal step completion reporting, not a separate milestone or CI gate.

## Parallel development workstreams

Maintainer-approved 2026-12-04; see [test infrastructure program](docs/notes/planning/test-infrastructure-program.md) and #374. The modeling and test-infrastructure chats are separate continuing workstreams on the same authoritative dev branch. A continuation request resumes the assigned workstream; do not switch tracks or assume responsibility for the other chat's PRs.

- Modeling owns production source, API, new feature tests, step numbers, and accepted snapshot publication. The test track owns shared fixtures, test tooling, traceability and explicitly scoped migration of existing tests. Neither track waits for the entire backlog of the other.
- Use short-lived issue PRs, inspect live PRs before editing shared files, coordinate overlapping test families, and refresh against current dev before acceptance. Test-only software merges must not race a modeling step's permanent qualification/archive; agree a compatible integration boundary. Never advance step.txt or overwrite an accepted snapshot from the test track. If the current step is already archived, stage the qualified test changes for the next modeling snapshot rather than publishing a different tree under the same step.
- New infrastructure is initially additive/advisory. Keep existing qualification gates, unique assertions and independent geometric expectations. Gradually enforce approved contracts for new or migrated tests; existing legacy debt is not a reason to block unrelated modeling.
- In both chats, "ga verder en probeer 30 minuten door te gaan" invokes the autonomous workflow above. Use the approximately 30-minute productive-work target when the session permits it. Continue approved independent work during CI, record progress in issue/change documentation, and report actual completion, evidence, waits, decisions and next action. Do not promise unattended work or invent elapsed time.
