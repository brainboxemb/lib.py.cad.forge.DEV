# Parallel test infrastructure program

Status: maintainer-approved direction, 2026-12-04, #374. Implementation details and new architecture remain subject to normal change review. This is a workstream on dev, not a second Git development lane or a modeling step.

## Workstream boundaries and integration

| Workstream | Primary ownership | Delivery |
| --- | --- | --- |
| Modeling development | src/forge, public API, new feature tests, modeling change documents, step.txt and snapshot acceptance | One active modeling step at a time |
| Test infrastructure | tests/support, shared conftest fixtures, test/traceability tooling, migration of agreed existing test families, test documentation | Small independently reviewed packages T01–T10 |

Use independent continuing chats, one authoritative dev branch and short-lived issue PRs. Read current dev, #374, live PRs and the active modeling plan at the start of each batch. Do not edit another workstream's in-flight test family or shared file without coordination. Neither program is a prerequisite for the other's backlog.

**Snapshot/merge constraint:** Software-changing test PRs must be incorporated in a compatible new modeling milestone before its final exact-head qualification, publication and archival. Do not merge a test software change directly onto a frozen milestone and let CI attempt to archive a different source tree under its tag. Keep the candidate PR independently qualified, coordinate its incorporation into the next modeling branch, and rerun full acceptance on the combined head. Documentation-only governance changes can land independently after an in-progress permanent acceptance has completed. Never change accepted tags or rewrite history. No branch protection, runner or release governance changes are authorized.

## Ordered packages

| Package | Deliverable | Acceptance |
| --- | --- | --- |
| T01 | Read-only inventory and baseline | Reproducible source/function/node counts, actual fixture closure, import candidates, explicit distinction between source, collected and executed; no new gate |
| T02 | Traceability design and Sphinx-Needs evaluation | Agreed source of truth, IDs, relation semantics, versioning and reporting boundary |
| T03 | Optional pytest metadata and validated links | Invalid explicit links rejected; unmapped legacy tests visible; no new enforcement on old code |
| T04 | Shared lifecycle fixtures/support | Independent native sessions, deterministic teardown and evidence; no cross-test helper imports in migrated examples |
| T05 | Developer impact queries | Explicit vs inferred vs observed links, unknowns, reuse #201; advisory only |
| T06 | Box/Hole/Shell pilot | Existing unique assertions, exact node inventory or reviewed mapping, and independent expectations preserved |
| T07 | Incremental enforcement | Ratchet based on specific IDs/exceptions; new debt forbidden only after qualified pilot |
| T08 | Generated verification documentation | Source/version-bound results, gaps and links on existing Pages; evaluate optional Needs report |
| T09 | Family-based legacy migration | Small PRs, coordinate with feature owner, preserve native scope and evidence |
| T10 | Quality/performance review | Diagnose duplication with proof, measured costs, no silent reduction |

T01 and T04 preparation can proceed independently; T02 approval precedes T03 and traceability architecture. T05/T06 follow a usable index; T07 follows qualified pilot. T08–T10 can be split. Live status and work package ownership stay in #374. Record numbered implementation changes and acceptance evidence; avoid changing existing modeling scope.

## Verified baseline (T01, Step0084)

Source: `3cc6140db2d1a081589ebbca554921af7098b913`, permanent qualification run [47331913397](https://github.com/brainboxemb/lib.py.cad.forge.DEV/actions/runs/47331913397). Evidence read from the pinned build commit `58565e2747dced7212a5cdb43a793fbcc5cb4289`, directory `step0084`. Its manifest names that exact source and reports all five layers passed. Do not treat subsequent S85 source as the same baseline.

| Measure | Observed |
| --- | ---: |
| Unit JUnit nodes (all passed) | 1078 |
| Unit nodes in flat legacy modules | 945 |
| Unit nodes in owned modules | 133 |
| Native collection including retired | 408 |
| Primary native selected/executed (all passed) | 391 |
| Primary native legacy nodes | 375 |
| Primary native owned nodes | 16 |
| Native omitted from primary | 17 |
| Of omitted: explicitly retired | 14 |
| Of omitted: extended | 3 |
| Source integration JUnit nodes (all passed) | 52 |
| Static architecture JUnit nodes (all passed) | 3 |
| Tooling JUnit nodes | 164 (156 passed, 8 skipped) |
| Native docs JUnit nodes (passed) | 1 |
| Review inventory function records | 613 |
| Documented/owned function records | 78 |
| Legacy-pending function records | 535 |
| Composition cases / linked operation IDs / distinct proof nodes | 26 / 31 / 28 |
| Runner manifest wall time | 155.42 s |
| Backend check wall time | 105.35 s |
| Native CLI launches / container starts | 572 / 3 |

Sources: `tests/unit.xml`, `tests/backend.xml`, `tests/model-selection.json`, `tests/integration.xml`, `tests/static.xml`, `tests/tooling.xml`, `tests/docs.xml`, `tests/review-inventory.json`, `composition.json`, `manifest.json`. Node counts are distinct from source functions and from semantic coverage. Native selected + omitted equals collected; retired is a subset of omitted. The existing source review inventory excludes retired and static/tooling tests by design. Documented does not mean reviewed. Do not sum layer durations as wall time.

Legacy proportions: 945/1078 unit nodes (87.7%) and 375/391 primary native nodes (95.9%). Prior module-count inventory is not equivalent to node counts. Fixture closure and cross-test imports remain to be collected reproducibly; no claims about full semantic coverage or all code having been audited.

## Execution

Both chats resume independently with the agreed autonomous roughly 30-minute productive-work target, subject to session limits. Continue independent approved tasks while CI runs. At batch completion report actual evidence, work done, blockers, decisions, necessary vs avoidable waits and the next package. Do not wait merely because a PR exists or claim unattended work.
