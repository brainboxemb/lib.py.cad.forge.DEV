# Change 0136 — Native parameter unit and math test ownership

Status: independent T04/T09 migration under approved #374, based on accepted
S89 4409c8983e6b1bad37a023ee259f9c058f02033a. S90 #401 owns
native configurations. No change to its branch or frozen S89.

## Scope and design impact

REQ-004/008/013/023/024. Source audit: 54 of 67 legacy native modules
directly import test_parameters_native helpers; 17 import _table.
Migrate only test_parameter_units_native.py and test_cadmath_native.py
to integration/forge. Use existing native_case, native_query, forge_session
and snapshot_examples. Do not invent a parameter-table helper that hides
the existing _table cycle assertion: issue the same parameters.list command,
assert cycles == [] explicitly, and index the returned rows locally.
Keep all independent original geometry/value/IR assertions, cases, saved
models, evidence filenames and primary/collection membership unchanged.
Shared session fixture captures the trace after closing, including failure.

## Ordered checkpoints

1. Inspect both modules, current fixture implementations, dependencies
   and composition.yml; no exact path keys/proof links for these two
   modules exist at S89 (collection membership is by basename).
2. Migrate two modules; preserve exact parameter decorators, test names
   and expected values. Move hidden cycle checks into the test bodies
   at each original _table call (three locations). Remove only two
   legacy qualification entries. No extra native sessions or queries.
3. Focused static and parameters native qualification, then full primary
   exact inventory comparison, retaining saved evidence and runtime pin.
4. Stage for a compatible modeling milestone; reconcile only two legacy
   removals with #400, #402 and S90, preserve concurrent feature changes.
   Full combined acceptance remains mandatory.

No new production code, API, runtime, qualification gate or selection
algorithm. Keep the old helper definitions for remaining callers.
