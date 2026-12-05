# Change 0121 — Specification-led Box reading pilot

Status: implementation authorized for the agreed direction, candidate only.
Tracking #374, revised design #381 (2026-12-04). Coordinate number with
modeling owner; this is not a new modeling step.

## Scope and design impact

REQ-005/018/025/004: preserve public API reference, add independent normative
functional and backend sources and separate verification method/criteria.
Link them via canonical IDs; generate the primary combined reading view.
No changes to public API, IR, runtime, native tests, JUnit or CI selection.
The pilot is additive, not a new required source for historical snapshots.
T03a and a read-only first part of T03c are delivered together so the
maintainer can assess the actual reading view before introducing markers.
T03b (test identity, collection, exact-result joins) and full T03c evidence
remain separate; show explicit unmapped state rather than a green badge.

## Ordered work and checkpoints

1. Author one Box family based on existing API and architecture; separate
   backend and verification YAML. Keep existing API YAML unmodified.
2. Load independent sources, reject duplicate IDs and invalid/dangling
   references, emit separate specifications.json beside modeling.json
   during existing documentation generation. No redundant API copy.
3. Render combined family page and category index using the same normalized
   API reference renderer; bind to the same evidence manifest as modeling
   data. Show no-evidence behavior for old snapshots. Do not mix lanes.
4. Qualify with cheap tooling tests (invalid IDs/refs, missing old sources,
   generated page/API synchronization, old snapshot fallback). Use Pages
   preview without CAD; verify actual HTML if evidence is available.
5. Stage exact qualified files for a compatible modeling milestone;
   exclude branch-local build.yml, never merge directly on frozen S86.

Acceptance: source contracts unchanged for existing API, separate generated
data and readable combined page, explicit no semantic evidence yet,
deterministic IDs and output, no new runtime dependency, no weakening of
permanent qualification. No production Forge or other repo changes.

Open: actual marker syntax/evidence join, richer verification reference and
matrix, Hole/Shell source review, Sphinx-Needs export. Do not claim them
implemented by this change.
