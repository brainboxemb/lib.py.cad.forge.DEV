# Change 0135 — Native Hole pattern and inferred-direction test ownership

Status: independent T04/T09 migration under approved #374, based on accepted
S89 `4409c8983e6b1bad37a023ee259f9c058f02033a`. Modeling S90 #401 owns Change 0134 and
native configurations. Do not edit that branch or the frozen S89 snapshot.

## Design impact and scope

REQ-004/008/012/013/014/023/024. Two legacy modules exercise the full Forge
chain: direct applied single-Hole pattern sources, and omitted-direction
native drilling on real receiver geometry. Their existing assertions belong
in integration/forge. Move only test_direct_hole_pattern_native.py and
test_hole_inferred_direction_native.py. Replace imported _runtime/_query
helpers with existing native_case/native_query and shared forge_session
fixtures; keep fresh reopen and exception ordering. Add function-level
Given/When/Then descriptions, not new behavior. Retain the same module
basenames, names/parametrization, independent geometry expectations,
assertions, saved model names, native qualification scope and collection
memberships. Per-phase session traces are additive. Update exact
model-collections.yml dependency paths to the relocated files; do not
silently make their change selection unknown.

## Ordered checkpoints

1. Inspect both modules, current fixture implementations, qualification and
   dependency entries; ensure S90 and #400 do not edit the test bodies.
2. Move modules, adjust only explicit imports/fixtures/paths, and compare
   AST assertions and parameter decorators against S89 (normalizing
   fixture query name). Remove only two legacy entries.
3. Focused cheap static and Hole/pattern native qualification. Compare
   original and relocated exact node IDs and saved model/trace evidence;
   no new sessions or changes to geometry. Then full primary read-only
   qualification before staging.
4. Stage for a compatible modeling milestone. Reconcile only the two
   legacy removals and two dependency path changes with the current
   modeling and #400 inventories, not wholesale config replacement.
   Full combined acceptance is mandatory.

No new public API or production source, runtime, gate, selection algorithm,
or historical snapshot changes. The #400 bundle remains independent.

## Composition proof reference reconciliation

Initial focused run 47380567202 passed lint/format but the composition
contract gate rejected the relocated inferred-direction proof path. Six
existing composition entries reference the two modules. Update only their
exact dotted test paths in composition.yml; keep the six case IDs, scenarios,
API IDs, proof functions and parameter IDs unchanged. Reconcile those six
path substitutions when staging with the current modeling branch. No proof
removal or gate waiver. Re-run focused then full primary qualification.
