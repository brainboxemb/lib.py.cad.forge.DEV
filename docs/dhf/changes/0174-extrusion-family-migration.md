# Change 0174 — Finite extrusion test family migration

Issue #374 (T06/T09). Accepted S94 source 20199281, permanent 47452535471.
Base dev 0a9486c6. Independent from #447: no shared test, specification,
or qualification file edits except branch-local build.yml.

## Scope and evidence

Map the bounded, finite extrusion contract already documented by
features.extrude and features.extrude-sketch. Preserve the existing
construction-plane, profile-selection and through-all contracts; do not
infer those broader capabilities from the S12 finite example matrix.

Move tests/unit/test_extrude.py to tests/unit/frontend/test_extrude.py
(14 cases in four functions). Move tests/native_legacy/test_extrude_native.py
to tests/integration/forge/test_extrude_native.py (nine cases). These are
public-API proofs, not isolated neutral backend integration. Add module
and Given/When/Then descriptions and stable logical verification IDs.
Preserve all original parameters, expected values, assertions, histories,
saved designs, screenshots and output filenames. Adjust the snapshot
relative path by one level; use existing native_case to provide the same
case-named workspace/command and activate the runtime batch, and native_query
in place of the identical local command helper. Keep both explicit session
phases and original evidence/error handling. No production changes.

Remove only the moved native basename from qualification.yml legacy;
retain its primary and model collection membership. No new or removed
executable cases, no test selection reduction. Exact node migration is
old path prefix -> new path prefix, unchanged function/parameter suffixes.
Compare collected inventories and JUnit outcomes against permanent S94,
normalize only those declared paths, confirm evidence keys and saved
models, and validate verification links. Focused sketch gate first;
full primary before compatible modeling acceptance.

No snapshot edits, production or public API changes. Do not change
step.txt or merge onto frozen S94.
