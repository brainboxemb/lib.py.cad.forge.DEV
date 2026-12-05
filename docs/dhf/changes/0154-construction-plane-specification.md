# Change 0154 — Construction-plane specification

Independent T06 mapping under #374, based on accepted S92 source
6430d952 and its construction-plane Change 0143. Canonical API
sketch.sketch remains unchanged. This is specification and traceability
work, not a new modeling step or public contract extension.

## Ordered checkpoints

1. Read the accepted production-parity contract and actual S92 tests.
   Record functional behavior, SolidCraft frame lowering and native
   extrusion evidence, explicitly retaining current limitations.
2. Map three existing unit logical tests (10 collected cases) and
   one existing native logical test (one case). No test bodies,
   assertions, ownership, runtime or selection changes.
3. Leave multi-axis Euler order and unsupported support/operation
   verification criteria unmapped in this family. The single-axis
   test does not establish rotation order; the six invalid-input cases
   do not establish nonstandard-support rejection.
4. The existing native diagonal mirror case remains a separate
   capability probe under #297, not evidence for a public plane API.
5. Focused signed-extrusion qualification; check all four mapped IDs,
   eleven cases and two intentionally unmapped VERs. Stage for a
   compatible modeling step; combined full-primary acceptance required.

No frozen snapshot, public API, CAD implementation, new test case or gate
change. The native saved-edit case changes elevation and depth together
before its final measurement; do not claim independent intermediate
geometry checks or general rotated composition support.
