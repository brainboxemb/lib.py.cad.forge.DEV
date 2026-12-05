# Change 0068 — Primitive parametric placement parity

Approved by maintainer 2026-12-02 15:44 UTC (#205). Finish S43 and S44 before implementing the S45 correction. No new public contract; restore production behavior with the DEV API.

## Root cause and design impact

The compiler and ShapeIR accept symbolic dimensions and anchors. During native planning, ShapeTranslator._position calls ShapeIR.center_position, then _anchor_offset invokes literal_dimension. This rejects ScalarIR with SYMBOLIC_GEOMETRY_UNSUPPORTED/model_definition although the input was valid. Preserve typed expressions in neutral placement arithmetic and lower them only at the backend boundary. Keep numeric inspection separate. SolidCraft 0.53 solid.box accepts corner/center expressions, solid.cylinder base and solid.sphere center. Do not silently evaluate parameters to fixed numbers. Backend limitations must report backend_translation and precise operation; invalid authoring remains model_definition.

Audit literal_dimension and numeric frame usage in move/at, anchors, Reference.frame, attach/on/align, rotate pivots, sketch support, extrusion containment and holes. Classify each by model validation, intentional numeric inspection, or a missing lowering capability. Repair bounded primitive placement first; document and track remaining associative-reference issues rather than conflating them with the current blocker. No changes to historical steps or catalog workaround.

## Acceptance

- Exact consumer source from #205; three automatically bound dimensions. Native one closed box, bounds (-20,-15,0) to (20,15,10), volume 12000. Edit length, width and height independently after save/reopen; BOTTOM stays fixed.
- Production reference pin 538faa7e999b5b40c111d1a7c105bbceb15c7ce5, models/simple-box, corner-anchor and parametric-anchor. Port independent expected values, not production architecture.
- Primitive anchor matrix for Box, Cylinder (principal and arbitrary axes) and Sphere; combined anchors and move/at with symbolic dimensions/coordinates where supported; no extra parameters, no replay.
- Add executable YAML examples and tests, clarify precise support boundaries and ensure diagnostic code/stage match origin. Native bounds, volume and history evidence, full active-step gate.
- Maintain remaining reference/attachment review in plan, no new API or out-of-order merge.
