# Change 0178 — Single-hole family specification and ownership

T06/T09, #374. Start from full-primary qualified #449, head 94e980b0,
tested source 8abe1bd5, artifact 15924264977. S94 remains frozen.

Map existing simple, counterbore, countersink and standard cosmetic
threaded Hole construction, exact receiver application, absolute entry,
inferred direction, explicit face attachment, parameter edits and legacy
named pattern seed behavior. Separate authored contract, backend lowering
and observed geometry. Preserve existing composition and pattern specs.
Do not infer modeled thread geometry, all local extrusion cap variants,
or every advanced thread option from the ordinary example matrix.

Move the eleven native cases in test_hole_native.py into integration/forge;
use native_case and native_query instead of equivalent cross-test helpers.
Preserve existing explicit session phases, evidence names, parameters,
geometry and assertions. Remove only this basename from the legacy
inventory and update its dependency path, not its collection membership.
Move three pure native-response helper tests to unit/backend, import
ForgeError from the shared layer, add Given/When/Then descriptions.
Keep mixed public/translator tests in unit.legacy pending a separate
review; only add markers. Existing inferred-direction native tests also
gain only markers. No new native cases or selection reduction.

Check exact normalized JUnit and native selection inventories, existing
links, example geometry/evidence and the 22 newly mapped test functions
(47 concrete cases). Run focused holes and existing all cheap gates;
full primary before compatible modeling acceptance. No production/API
changes, step advancement or historic snapshot mutation.
