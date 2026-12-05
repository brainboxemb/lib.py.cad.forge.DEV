# Change 0127 — Advisory verification impact query

Status: bounded T05 implementation under the approved #374 program.
Independent of the moving modeling and T06 candidate; consumes the existing
qualified T03 evidence contract (#388). No changes to API, runtime, runner,
test selection, CI enforcement, or accepted snapshot.

## Design impact

REQ-004/008/018/023/025: use the already generated modeling.json,
specifications.json, tests/verification.json and manifest.json. Do not
invent another dependency registry. Query canonical IDs or exact
repository-relative paths. Distinguish direct API implementation/source
and explicit refines/realizes/verifies relationships from advisory
family-level API associations. Family-level association is not a
per-operation proof. Do not infer backend dependency closure, code
coverage, or absence of risk from an unmapped file.

## Ordered work and checkpoints

1. Read the actual normalized T03 artifacts and validate same-step and
   source identity. Missing test report is unavailable; stale report is
   rejected. Keep focused/dirty evidence clearly diagnostic.
2. Expose one read-only CLI for exact IDs or paths. Return related explicit
   and family-advisory IDs, logical tests and recorded outcomes, plus
   unmapped inputs. Always mark the result as advisory, never selection.
3. Exercise direct implementation-to-API-to-VER-to-test, functional
   specification/backend/test links, family-only associations, unknown
   backend paths, missing and stale evidence using small independent
   fixtures. No additional CAD execution.
4. Qualify static/tooling on the S87 base. Inspect an actual T03 artifact
   with the command when feasible. Stage for compatible later modeling
   integration; no historical snapshot or branch protection change.

The existing conservative #201 model collection selection remains the
only selection policy. A future complete backend dependency model or
incremental enforcement requires its own reviewed contract.
