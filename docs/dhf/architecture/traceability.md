# Specification-led traceability

Status: accepted architecture, maintainer 2026-12-04; Change 0190
reorganizes source ownership, not the relation semantics. The original T02
design and pilot reviews are retained in
[historical design](../history/design/test-traceability-t02.md).
Live work packages and status belong in issue #374 and the
[workstream plan](../../notes/planning/test-infrastructure-program.md).

## Authorities and relationships

The functional specification is the normative description of Forge behavior.
Requirements, root public API and backend specifications must agree; reconcile
a contradiction in a reviewed change rather than silently choose implementation.
Public signatures, types, defaults, usage and public examples remain canonical
in root api/. No VER declarations or copied API contracts belong there.

| Entity | Identity | Authority |
| --- | --- | --- |
| System requirement | REQ-* | [Requirements](../requirements/README.md) |
| Functional specification | SPEC-* | docs/dhf/specifications/ family YAML; refines REQ |
| Public API | Existing API ID | root api/; linked by the family api list |
| Backend specification | BKS-* | docs/dhf/specifications/backends/; realizes SPEC |
| Verification obligation | VER-* | docs/dhf/verification/; verifies SPEC/API/BKS, owner, method and acceptance criteria |
| Logical test | TEST-* | pytest marker; verifies one or more VER IDs |
| Concrete case | Exact pytest node ID | Collected test inventory and JUnit |
| Outcome | Source SHA, run, scope, case | Observed qualification artifacts |

Many-to-many links are intentional. An API family association is advisory, not
an independently asserted clause-to-operation proof. Reverse links are
generated. Backend-dependent behavior does not become a common requirement
merely because one runtime implements it. Unknown implementation dependency
closure remains unknown.

## Authoring and evidence

Use the [verification authoring guide](../verification/authoring.md) and
[test architecture](testing.md). Describe independent acceptance criteria
before implementation. Test code owns the concrete parameters and assertions.
A function marker applies to all parameterized cases; do not mark a mixed
matrix as though every case verifies a narrower obligation. Retain the scoped
legacy owner or split with an explicit identity mapping and unchanged
coverage. Keep stable TEST IDs when moving tests and retain exact node IDs
in results.

The loader rejects duplicate identities, invalid references and missing
required fields. Old snapshots retain their original source layout. Generate
normalized modeling/specification JSON and test mapping from the exact selected
revision, then join actual collection and JUnit by source SHA, scope and
case identity. Existing API bindings, composition, qualification, model
selection, review inventory and JUnit formats remain authoritative inputs;
do not add a manually maintained duplicate registry.

## Publication and limits

Pages consumes version-bound generated data, never current dev contracts as
a substitute for an older revision. The family reading view joins functional
behavior, API, backend realization and verification; the verification matrix
and technical details retain exact IDs, source and report links. See
[documentation architecture](documentation.md). Preserve standalone API and
cheatsheet routes. A declaration is not evidence that a test passed, or that
the assertions are sufficient. Unknown, unsupported, unmapped, not collected,
omitted, skipped, failed, passed, diagnostic and stale are distinct states.
No fabricated mappings or inferred passing result when evidence is unavailable.

Impact and verification-delta tooling is advisory; it does not authorize
test selection or automatically waive gates. Full exact-head qualification
remains mandatory. Sphinx-Needs is an optional downstream reporting candidate,
not the canonical schema or a CAD runtime dependency. Proposed backend symbol
links remain a separate decision in
[working proposals](../../notes/proposals/backend-implementation-traceability.md).
