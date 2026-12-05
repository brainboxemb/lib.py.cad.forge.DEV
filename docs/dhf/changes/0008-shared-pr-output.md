# Change 0008 — Shared PR output lane

Status: maintainer approved in chat on 2026-11-30. Issue #16.

One shared build/pr branch and /pr/ Pages lane. Claim with the pr-output
label on exactly one open same-repository PR targeting main or dev.
No claim, multiple claims, or fork claim: show unavailable/conflict and
do not publish candidate evidence. Releasing a claim clears the active
preview. All PRs still receive ordinary Actions artifacts.

A trusted default-branch workflow reacts to completed Step qualification
runs and PR claim changes. It never checks out or executes candidate code.
It selects the latest completed qualification for the live claimant's
current head, validates the tested merge SHA against the live PR merge
ref, downloads only step-evidence and replaces the shared branch in one
non-force push. Failed qualification evidence is permitted, visibly marked.
Recheck claim and merge ref before push. Serialize shared publishers.
The branch includes owner, source, run and outcome metadata; an empty or
stale claim never displays previous files as current. Reject unsafe paths
and restrict artifact extraction to data; no candidate workflows or code
are installed by the publisher.

Pages generation reads build/pr as evidence and displays owner, tested
revision, results, model preview and links to the API, IR and session
transcript. Candidate Markdown is displayed as inert text, never executed
as Hugo shortcodes. Existing stable/dev evidence is unchanged. Pages
refresh is dispatched after publication, independently of qualification.

The trusted publisher must exist on the default branch. This narrowly
scoped infrastructure PR targets main without promoting S2 library
source. Synchronize infrastructure back to dev afterwards. Use local
contract tests and actual Actions/Pages proof before marking complete.

## Live qualification and closeout correction

PR #18 qualified and merged infrastructure to main. PR #20 claimed build/pr
and successfully published run 46395726720, tested merge revision
8c47c067bba402cd1872f97bfb225e56a64f6b68. The generated PR page contains the
owner, success status, both steps, real preview and session transcript.
Review found a documentation discrepancy: relative evidence paths were
checked before the docs directory existed. Create the directory first
and require a nonempty matching execution identity. Add regression tests
for successful, mismatched and failed evidence. Strengthen S2's docs
check to require observed when matching successful evidence exists.
This corrects evidence generation, not frozen S2 CAD behavior.
