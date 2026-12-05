# Change 0032 — Active-step qualification by default

Approved by the maintainer on 2026-11-30; issue #69.
Supersedes automatic all-step qualification in change 0004.

## Contract

- Ordinary PRs and permanent main/dev pushes qualify only the active
  step, with every configured layer. The highest configured step is
  active by default; ci.yml may explicitly select active_step when
  working on another owner. Validate that selection against configured
  owners. Existing draft build.yml focus remains exploratory.
- All-step work is explicit: Actions workflow_dispatch mode all-steps
  (read-only regression) or qualification (full qualification, publish
  on permanent lanes). Manual focused selections remain exploratory
  where available. CLI --active-step selects the same complete step;
  existing CLI full and focused modes remain compatible.
- No automatic all-step run for a shared tooling edit. Trigger full
  regression deliberately at meaningful boundaries. Shared source-only
  tooling tests may still validate historical API contracts; do not
  reinstall/replay every historical snapshot on each push.
- The active step is fully qualified, not a focused partial-layer run.
  Summary records scope and selected manifests; historical manifests
  remain unchanged with their actual source revision. Permanent publisher
  replaces only the qualified step directories. PR preview may contain
  only the currently qualified step; never call that full regression.
  Existing provenance and safe archive checks remain in force.
- No frozen snapshot edits, extra workflows or parallel build lane.

## Acceptance

Unit tests prove active default, explicit active owner, invalid selection,
mode exclusivity, full regression unaffected and full layers retained.
Verify real PR and permanent runs select only one step, manual full
dispatch selects every owner, and retained historical publication is
not relabeled. Report actual duration and distinguish full qualification
from active-step qualification.

This is shared infrastructure; apply on dev and main without promoting
unreviewed CAD snapshots.
