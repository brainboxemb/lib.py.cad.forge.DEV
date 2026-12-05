# Change 0138 — Native migration evidence audit

Status: bounded T09/T10 diagnostic tooling under approved #374, based on
accepted S89. Repeated manual inventory comparisons for #396/#402/#404
and a caught stale composition reference in #402 justify a small reusable
audit. Do not install a new gate, selection rule or authored schema.

## Scope and design impact

REQ-004/008/023/024. Compare two retained full primary evidence directories
for the same milestone using explicit one-to-one native test module moves.
Require exact caller-pinned source SHAs, clean nonexploratory evidence and
passing existing gates. Baseline must be a permanent main/dev artifact;
the candidate may be read-only. Validate moves against actual collection,
not a basename guess. Reuse native_parallel.junit_identity for exact
pytest/JUnit identities. Compare collected/selected/omitted/retired sets,
JUnit IDs and statuses across all root suite reports, normalized composition
case records and gaps, and pinned runtime. Report observed container/CLI
counts separately. A moved node is not silently discarded or matched by
function name alone. No assertion-adequacy or byte-identical CAD claim.

## Ordered checkpoints

1. Author a read-only CLI with explicit --move old=new paths and pinned
   baseline/candidate SHA arguments. Reject duplicate/ambiguous moves,
   missing/stale/dirty evidence and mismatched step/scope; report exact
   additions/removals/changed outcomes and composition/runtime differences.
2. Unit-test synthetic identical moves, lost nodes, changed outcomes,
   stale proof links, invalid moves and incomplete provenance. No CAD.
3. Run focused static tooling qualification. Exercise the exact qualified
   tool against actual accepted S89 and #402 full artifacts; #404 when
   available. Demonstrate unchanged inventory and composition after
   explicit renames. #400 includes intentional new source cases; report
   them, do not claim a pure migration.
4. Stage independently for a compatible modeling milestone; no frozen
   snapshot or current modeling branch mutation.

This replaces repeated ad-hoc comparison commands only. It does not
replace code/assertion review, real native qualification, or approval.
