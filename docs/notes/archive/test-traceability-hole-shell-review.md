# T06 preparation — Hole and Shell verification boundaries

Review baseline: merged Step0087 source
`abb0397c27a4c86a462d7445e0deb053665ab5f3`, inspected 2026-12-04.
This is design preparation while the Box pilot qualifies, not implementation
or new public behavior. #374, #381, #388. Never turn historic CI status into
a semantic verification claim without the exact collected/result link.

## Hole family

Keep the existing independent API contracts, including
`primitives3d.hole-compose`, `primitives3d.hole-copy`,
`primitives3d.hole-rotate`. Group them on one functional family page.
The specification is about authored drilling intent, not copied material
bodies, and is not the separate Boolean applied-cutter pattern feature
introduced by S86.

| Candidate SPEC ID | Functional obligation |
| --- | --- |
| SPEC-HOLE-COMPOSITION-ORDER | Preserve authored ordering and original operands; apply only when attached to a receiver Shape. |
| SPEC-HOLE-COPY-IDENTITY | A copy of the complete placed intent has fresh independent operation identities while retaining order and options. |
| SPEC-HOLE-ROTATION | Rotate entries and explicit drill directions about the first entry in XYZ order; leave original intent unchanged. |
| SPEC-HOLE-PARAMETERS | Retain symbolic positions, dimensions and options when applying or transforming intent; angle itself is fixed numeric in this API. |
| SPEC-HOLE-UNSUPPORTED | Explicitly reject unsupported exact-face-attached transforms/composition, inferred-direction composition/rotation, invalid angle inputs and subtraction of composed intent. No promise of native feature-pattern support for this intent. |

| Candidate backend ID | SolidCraft realization |
| --- | --- |
| BKS-SC-HOLE-ORDERED-NATIVE | Ordered native solid.hole commands on the same material receiver, with transformed explicit directions and preserved editable dependencies, not solid.combine. |

| Verification candidate | Existing assertion boundary |
| --- | --- |
| VER-HOLE-ORDER-POSE | unit/test_hole_composition.py::test_composed_seat_order_rotation_and_copy checks ordered positions/directions, repeated application identity, original first entry and parameter names. Does NOT isolate copy identity. |
| VER-HOLE-MIXED-ROTATION | test_nonzero_pivot_and_mixed_axis_rotation checks independent positions, directions and unchanged original pivot after mixed XYZ rotation. |
| VER-HOLE-OPTIONS-APPLICATION | test_all_hole_options_and_duplicate_application checks ordered hole options across two applications and eight distinct authored sources; not direct copy independence. |
| VER-HOLE-COPY-IDENTITY | Gap: compare original and immediate copy operation identities before transform/application creates fresh IDs. Add narrowly scoped proof only after reviewing public/neutral identity contract. |
| VER-HOLE-INVALID-INTENT | test_unsupported_intents_fail_explicitly currently eleven rejection branches in one loop; separate readable cases before declaring granular verification. It asserts ForgeError, not specific codes. |
| VER-SC-HOLE-NATIVE-SEATS | native_legacy/test_hole_composition_native.py::test_native_composed_seat_on_orthogonal_arms checks 16 native hole commands, no combine, one receiver, exact ordered directions, independent analytic volume/bounds, cylindrical positions and eight sequential saved edits. |
| VER-SC-HOLE-PUBLIC-EXAMPLE | test_native_hole_composition_documented_example checks expected IR, volume, exact two hole positions and save/render artifacts. |

The native legacy file still imports private helpers from
test_parameters_native; migrate to existing native_case/native_query and
shared session only in a separately scoped test-track change. Preserve
assertions, node IDs (or explicit reviewed mapping), native scope and output
paths. No second expensive native test if an existing assertion already
proves the same behavior.

## Shell family (S87 changes)

The existing `features.shell` contract specifies an inward constant wall
with distinct cardinal planar openings. The S87 `body.face` contract adds
shell-relative INNER_*, OUTER_* and RIM_* selection with exact lineage.
`geometry.faces` is a public value-type contract, not an operation.
Include the relevant API definitions automatically. The Box pilot currently
validates operation IDs only; extend canonical API-ID resolution to public
geometry concepts (existing load_geometry_contract and render_geometry) when
needed, rather than invent fictitious operation IDs. A geometry value can
be linked from multiple specification families.

| Candidate SPEC ID | Functional obligation |
| --- | --- |
| SPEC-SHELL-INWARD-WALL | One closed material body with inward constant wall and requested unique cardinal planar openings. |
| SPEC-SHELL-EDITABLE-THICKNESS | Preserve editable wall and source dimensions across save/reopen. |
| SPEC-SHELL-OPENING-VALIDATION | Reject empty, duplicate, non-cardinal or invalid selectors and invalid wall thickness at the appropriate boundary. |
| SPEC-SHELL-FACE-LINEAGE | INNER_* means the inward offset of the exact source face, OUTER_* its surviving exterior, RIM_* the opening rim. Missing/ambiguous lineage fails closed, not arbitrary parallel selection. |
| SPEC-SHELL-FACE-ATTACHMENT | A face-relative sketch/operation is attached to the exact selected surface; native dependency and one-sided cut geometry persist through saved source edits. |
| SPEC-SHELL-RIM-EDGE | A pair of exact shell-relative face selectors selects their common edge, not any parallel edge; feature and geometry persist after supported edits. |

| Candidate backend ID | SolidCraft realization |
| --- | --- |
| BKS-SC-SHELL-PARAMETERS | Native shell command retains symbolic wall expression and resolved body/opening identities. |
| BKS-SC-SHELL-LINEAGE | Observe exact source planes before shell and generated feature planes after shell; compare normals and independent plane offsets; bind exact names through receiver-preserving history, reject missing/ambiguous descendant names. |

| Verification candidate | Existing assertion boundary |
| --- | --- |
| VER-SHELL-FRONTEND-INTENT | unit/frontend/test_shell.py::test_shell_preserves_source_and_symbolic_thickness asserts exact source identity and named parameter; not native wall. |
| VER-SHELL-INVALID-OPENING | test_invalid_shell_opening has five cases including INNER_BOTTOM, asserts ForgeError only. |
| VER-SHELL-INVALID-THICKNESS | test_invalid_shell_thickness has three cases, asserts ForgeError only. |
| VER-SC-SHELL-SYMBOLIC-WALL | unit/backend/test_shell_binding.py::test_shell_binds_symbolic_thickness asserts native symbolic thickness; does not assert serialized target/open-face names despite calling bind_faces. Keep those as separate unverified obligations. |
| VER-SC-SHELL-LINEAGE | test_shell_lineage_distinguishes_floor_rim_and_stale_faces proves exact floor/exterior/rim names, missing face diagnostics, stale names, unique descendant, split ambiguity and distractor rejection in controlled native response. |
| VER-SC-SHELL-NATIVE-WALL-EDIT | integration/backend/solidcraft/test_adapter_shell.py::test_adapter_shell_saved_edits[rect/round] checks independently derived annular volume, one closed named body, reopen and height/wall edits. Does not alone prove face lineage. |
| VER-SC-SHELL-IMPOSSIBLE | test_adapter_shell_impossible_thickness rejects a 40 mm inward wall on an 80 x 50 x 30 mm box; no specific error code asserted. |
| VER-SHELL-NATIVE-FACE-SELECT | integration/forge/test_shell_face_references_native.py::test_shell_exact_face_attachment[False/True] calls _verify_selectors for ten actual unique named faces and their expected plane coordinates, ambiguous floor after engraving and missing removed/absent faces. |
| VER-SHELL-NATIVE-ATTACHED-CUTS | Same two cases call _verify_cuts before save, after reopen and after five changed dimensions; checks closed body, independent bounds/volume (bounded additional rim cut when enabled), three sketch plane origins and native text link. Do not claim every selector is explicitly re-resolved after saved edits; persisted attachments are checked. |
| VER-SHELL-NATIVE-RIM | test_shell_outer_rim_edge checks actual native edge endpoints and independent view.pick rays after the initial model, reopen and edit. The parameterized combined-cut case separately tests composition with rim. |
| VER-SHELL-PAIR-INTENT | unit/frontend/test_shell.py::test_shell_relative_edge_pair_is_explicit proves pair retention and invalid cardinal-only use, not native edge geometry. |

Use the same test ID for the two parameterized exact-face-attachment cases,
with separate concrete pytest IDs and multiple VER targets only for criteria
both cases actually prove. The rim-only verification must not be assigned to
the False case. Preserve the current source assertions and native proof;
do not infer exact identity from volume alone.

## Pilot expansion sequence

1. Finish T03 Box source/marker/result/Page pipeline and acceptance.
2. Enable geometry-value API links in that same normalized pipeline.
3. Author Hole and Shell family sources; mark only reviewed assertions.
4. Fill direct copy and serialized shell-face binding gaps with cheap
   focused unit tests before adding expensive native tests.
5. Produce candidate combined Pages and reverse verification views.
   Keep current modeling ownership and qualification unchanged.

## Narrow proof additions after the pilot

The actual S87 implementation explains why a direct copy proof is needed:
PlacedHole.copy replaces each member's _identity, but rotate, reposition and
_application_members also create new identities. For a frontend unit proof,
compare the exact original/copy members before those other operations,
converting each member to neutral HoleIR against the same receiver if
needed. Assert equal entries/directions/options and distinct
authored_source identities, including repeated copy calls and the unchanged
original. This is intentionally a focused internal unit boundary; a native
rebuild would be both more expensive and unable to isolate the defect.

ShellCommand.to_dict currently emits body, faces, thickness, direction and
tangent_chain. Extend the existing backend-only symbolic wall test with
independent assertions for command "solid.shell", body "Tray", faces
["top", "bottom"], direction "inside", tangent_chain false; add separate
rejection of duplicate/missing face bindings if not already covered. Do
not use the serializer's own generated output as expected values.
