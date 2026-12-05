# Change 0016 — Shape composition and native execution (S5)

Status: approved design direction, 2026-11-30, issue #33.
See [three-use-case design](../design/shape-ir-backend.md).
Implement in a new standalone step0005 snapshot from qualified S4;
do not change S1–S4. Public Box/move/+ and | signatures unchanged.
Shape holds immutable ShapeIR(geometry, position); payload types BoxIR
and BooleanIR, with ordered ShapeIR operands. No TranslationShape,
BooleanShape or TranslationIR. Relative move accumulates placement.
Keep serialized operation spelling join for compatibility with the
existing vocabulary, but change the S5 IR shape schema explicitly.
ModelIR stays an internal envelope.

SolidCraft lowering: recursively traverse ordered union operands,
accumulate parent placement, translate first Box to new, subsequent
boxes to join on the observed target identity in the same root context.
Use the pinned 0.50.0 response fields created_bodies, changed_bodies,
removed_bodies and bodies to validate identity; do not assume a join
creates a new body. Reject an unqualified native result instead of
silently accepting a separate body. This direct additive strategy is
qualified only for connected primitive unions with successful joins in
traversal order; disconnected intermediate cases may fail explicitly,
not be misrepresented as accepted. General arbitrary CSG lowering
requires a later design. No new Component/assembly APIs, no explicit
move history or parameter support.

Change 0018 supersedes the separate StubBackend: use the same backend
and protocol session with a scripted connector; no geometry claims. Retain the
existing Forge lifecycle. Prove centered box, translated box, stacked
two and three boxes, overlapping union and whole-composite translation.
Verify exact IR, command ordering, observed body identity, one closed
body, bounds, volume, trace, and unsupported errors. Reuse hierarchical
API contracts and generate support from observed evidence. No new
dependencies or production Forge changes.
