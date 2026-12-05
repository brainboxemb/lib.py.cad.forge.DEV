# Change 0164 — Body and independent contour mirror specification

T06/T09 under #374 on accepted S92. Distinguish body reflection,
independent contour copy/reflection, and the associative sketch mirror
already described by Change 0158. No API, production or metadata schema
changes.

## Ordered checkpoints

1. Record the canonical named-plane body reflection and independent
   Polygon2D/Path2D copy/mirror contracts.
2. Link existing frontend, scripted-response and contour native proofs.
   The mixed legacy test_real_solidcraft_shape contains five mirror
   cases alongside unrelated primitive, Boolean and transform cases.
   Do not mark the entire mixed function as mirror evidence. Split
   those exact five parameter rows into test_real_solidcraft_mirror in
   the same module, keeping the complete existing assertion body in one
   local helper. All other case rows and their node IDs stay unchanged.
3. Full primary candidate qualification: compare exact collected and
   executed nodes against S92 after only the five explicit function-name
   substitutions. The existing module-only migration audit does not
   support this case split; compare the exact case identities and
   outcomes separately. No new CAD launch or removed proof is intended.
4. Stage for a compatible modeling milestone; full combined acceptance
   remains required. Do not edit historical snapshots.

## Evidence limits

The native body tests prove final bounds, volume, identity and the
mirror/remove command sequence. The asymmetric hole probe supplies a
geometric control. No generalized positioned plane, occurrence placement
or saved native mirror edit is qualified by this family. The independent
contour native example proves initial/reopened exact rounded profiles;
it does not execute a saved symbolic parameter change.
