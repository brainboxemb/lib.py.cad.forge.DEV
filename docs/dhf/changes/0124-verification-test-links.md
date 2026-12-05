# Change 0124 — Semantic verification links and exact test evidence

Status: bounded implementation under the approved specification-led direction
(#374, #381). Builds on the independently qualified Change 0121 (#386), carried
onto merged S87 without changing its modeling code. Candidate only, not a new
modeling milestone; coordinate number and integration with the modeling owner.

## Design impact

REQ-004/005/008/018/025: one explicit function-level
`@pytest.mark.verifies("VER-...", id="TEST-...")` per logical test. The independent
verification specification owns the method and criteria; no API YAML changes.
IDs survive file moves. Literal module-level declarations are the bounded
pilot authoring convention (no dynamic, class or per-parameter overrides).
Globally validate unique test IDs and existing VER references without executing
test bodies. A marker declares intent, not independently reviewed adequacy.

Capture exact selected pytest node IDs in a separate sidecar during the
existing pytest invocation. Do not start a second Python collection process,
change xunit2, select fewer tests or alter native worker partitions. Match
the sidecar to the actual JUnit file using the existing native JUnit
normalization. A duplicate/ambiguous result or declaration is an error.
Missing collection/results are explicit, not a pass. Existing native
selection evidence provides omitted nodes. Worker sidecars remain separate;
combined report must not count the same node twice.

Export source-bound test declarations and observed outcomes after the existing
runner finishes; mark focused/dirty evidence diagnostic only. Native outcomes
require matching runtime pin evidence. Pages reads only the same-step,
same-source report from the accepted evidence lane. Label passing test
observations separately from verified specification/coverage claims.

## Ordered work and acceptance

1. Reconcile Change 0121 files against dev S87; exclude branch-local build.yml.
2. Implement static declaration index and pytest sidecar; no runtime
   dependency. Validate unknown, duplicate, malformed and stale links.
3. Link actual Box adapter geometry and frontend intent assertions without
   changing test bodies. Leave mixed frontend/IR invalid-dimension cases and
   anchor edit requirements explicitly unmapped until reviewed.
4. Join exact results with JUnit and native selection; test parametrization,
   renames, failures/skips/omissions, wrong revision/runtime and duplicates.
5. Present linked TEST IDs and observed case results in the combined Box
   specification, with a separate unverified/unmapped disposition.
6. Run cheap gates and actual focused unit/native candidate qualification
   when feasible; review evidence. Existing full combined exact-head gates
   remain mandatory for eventual compatible modeling acceptance.

No production Forge, CAD API, snapshot, native runtime pin, selection policy,
release governance or shared PR-slot changes. No broad test migration or
Sphinx dependency. A candidate does not publish to permanent Pages or dev.
