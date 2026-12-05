# Change 0170 — Close two construction-frame verification gaps

T06 under #374 on accepted S94, source 20199281, permanent run
47452535471, immutable snapshot bdf6d1c2, current dev 0a9486c6.
Follow Change 0154 and the accepted S92 sketch frame contract. Existing
VER-FRAME-EULER-ORDER and VER-FRAME-SUPPORT-LIMITS are unmapped. No new
public modeling behavior or native proof is required for either gap.

## Ordered checkpoints

1. Independently calculate a noncommuting three-axis rotation basis.
   Use the neutral SketchIR boundary and literal expected vectors for
   each of XY/XZ/YZ, not the implementation's rotation helper.
2. Exercise public face and reference supports and revolve, loft and
   whole-body path pattern with explicit origin and rotation separately.
   Construct valid standard-plane controls for the operations and
   check established diagnostic codes on unsupported combinations.
3. Link the two existing verification obligations to their actual
   owner layers (unit.ir and unit.frontend). Preserve both VER IDs;
   no existing mapped TEST identity or assertion changes. New tests
   use owned directories and Given/When/Then descriptions.
4. Static/unit focused qualification, no native runtime requested;
   compare exact prior unit identities and all new mapped case results
   against permanent S94. Full primary at compatible modeling acceptance.
5. Keep candidate independent of presentation #445; coordinate eventual
   integration with the modeling track, preserve immutable S94.

## Design impact

No implementation/API change. Refines existing REQ-002/010 and the
existing supported/unsupported construction-frame scope only. Two
existing verification gaps become independently testable at cheap
layers. This does not qualify generalized plane consumers or native
multi-axis saved edits. No new qualification gates, native cases or
selection rules.
