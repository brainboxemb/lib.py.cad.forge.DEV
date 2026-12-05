# Change 0036 — Explicit build request

Status: approved by maintainer, 2026-12-01. Refs #6, #69.

## Contract

The repository owner can request the existing read-only all-step regression
by posting exactly `/build dev all-steps` or `/build main all-steps` on a
regular repository issue. This follows the production Forge release request
pattern. The trusted workflow must exist on the default branch. Other
comments, actors and PR conversations must not dispatch anything.

## Implementation and impact

A small default-branch workflow maps the two literal commands to the two
allowed refs and invokes the existing ci.yml workflow with
mode=all-steps and run_strategy=continue-on-error. The layer defaults to
all (omit the input for compatibility with the earlier main workflow).
Use the job-scoped GITHUB_TOKEN with actions:write, no additional secret,
no checkout or untrusted code. A dispatch failure fails the request job.
A successful dispatch is an acknowledgement, not successful regression.
The request job summary records the target and dispatch acknowledgement; the CLI response is retained in the job log.

REQ-023 only: no CAD API, runtime, runner, historical snapshot, normal
PR/push selection or publication change. Keep main/dev stable promotion
separate. No branch deletion or release commands.

## Verification

- Review exact case-sensitive command matching and owner/issue-only guards.
- Owner request on #6 starts one dev all-step regression; inspect the actual
  run ref, SHA, inputs, aggregate outcomes and all configured snapshots.
- Verify read-only execution (no permanent evidence publication).
- Invalid or unauthorized requests must not dispatch. Keep #6 open until
  live regression evidence is confirmed.
- Synchronize this infrastructure change to dev without promoting CAD code.
