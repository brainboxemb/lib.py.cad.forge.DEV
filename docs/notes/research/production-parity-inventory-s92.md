# Production parity inventory — S92 preparation for S95

Status: pinned source audit, not an accepted S95 milestone or an instruction
to reorder S93–S101. Reconcile this inventory against accepted S93 and S94
before S95 acceptance. No source or API implementation changes.

## Reproducible baselines

- [Production Forge](https://github.com/brainboxemb/lib.py.solidcraft.forge/tree/538faa7e999b5b40c111d1a7c105bbceb15c7ce5)
  (538faa7e999b5b40c111d1a7c105bbceb15c7ce5).
- [Accepted Forge DEV S92](https://github.com/brainboxemb/lib.py.cad.forge.DEV/tree/6430d952e3912258f5fd3f598ea6f858137ab837),
  permanent run 47400891665; 421 primary native cases passed. Snapshot
  step0092 is archived with exact tree identity.
- [Actual CAD catalog exp](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/tree/4f1c954d485eb3270c4bb3e57c0ef380cc3e8120)
  (4f1c954d485eb3270c4bb3e57c0ef380cc3e8120), used only for source
  dependencies. No new consumer execution or geometry acceptance claimed.
- Initial top-level export audit is in #423. This note adds method and actual
  consumer evidence, not an exhaustive compatibility test or a count of
  identically named symbols.

## Method-level comparison

| Production contract | DEV S92 | Classification / work |
| --- | --- | --- |
| Shape.move, at, attach, on | move/at and explicit datum/face/reference-based attach/on | Different syntax and owner semantics; retain existing tests; do not mechanically copy production anchor syntax. |
| Shape.transform(translate, axis, angle, origin) | move/rotate independently | Real semantic gap when one native feature must suppress translation and rotation together; not resolved by two separate transformations. Audit actual configured consumer requirement before prioritizing. |
| Shape.taper(from_z, inset) | Loft supports two closed parallel sections; no Box.taper | Actual missing production feature; loft alone does not establish a continuous straight-to-tapered editable solid. Review exact native lowering and tests for detailed HUB75 panel. |
| Shape.export_feature(name), feature scope | Feature/configuration references, named operations | Bounded cut/revolve/suppression semantics already supported; broad production export/name and multi-command suppression are not established. Audit actual consumers instead of adding aliases. |
| Shape.fillet/chamfer/shell | Native methods, named edges/operations, shell inner/outer/rim faces | Qualified bounded behavior; exact generated Boolean adjacency and hole-entry support remain distinct #294/#302 gaps. S75 operation/profile adjacency already accepted #321, not new work. |
| Shape.with_material, with_appearance | Body-level native assignments | Production parity for existing signatures; S93 component defaults are an extension, not missing native commands. |
| Shape rectangular/circular pattern | Linear/rectangular/circular/path patterns, explicit source/feature selection | Existing bounded native behavior and different count/alignment contract; production multi-source and arbitrary-axis/origin combinations require case-specific review. |
| Sketch(plane, origin, offset, rotation) | Accepted S92 positioned and rotated standard-plane sketches | Supported scoped parity. Preserve DEV right-handed XZ -Y normal and literal angles. Reusable rotated Plane value and arbitrary native mirror remain #297. |
| Sketch(on, parent), extrude(sym, exact_regions) | Explicit Face/Reference, signed extents, Direction.BOTH, local profile picks | Intentional authoring differences. Do not equate exact_regions, support lookup or implicit mutation with DEV contract. |
| Sketch.profile(...).line_to/arc_center_to/close | Path2D and declarative elements including ArcTo/ArcBy | Most closed contour geometry expressible, not syntax parity; check symbolic and exact arc direction behavior for consumer. |
| Sketch.chain(...).finish(), line | No public open chain contract | Actual prerequisite for contour flange/fold/path flange. Keep distinct from closed extrusion Path2D. |
| Sketch.segment/horizontal/vertical/length/move_points | Declarative dimensioned Path2D and existing entity translators | Explicit arbitrary authored constraints and point-edit handles are not established. Do not implement all if no current migration blocker. |
| ModelInstance/Component, copy, Placement | Component and linked Occurrence, nested ownership, at/move/rotate | Foundation exists. Production arbitrary axis-angle Placement is distinct from DEV XYZ Euler representation; preserve actual pose, not necessarily spelling. |
| Assembly, @assembly, group, named anchors, attach | No assembly owner/relationship API, no native joints | S97. Actual static layout consumers and hinge motion; reuse component IR, identity and native lowering. Group/attachment/drawing concerns separate. |
| DrawingView/Note/Revision/Dimension, with_drawing | No drawing authoring | Real production gap; wall-hook drawing source exists. Treat as separate manufacturing/presentation work, not a blocker for solid geometry. |
| with_exploded_view, show_exploded, show_assembled | No exploded-view presentation API | Separate assembly presentation parity; not a reason to block static or joint modeling. |
| Sketch.sheet_metal; contour_flange | No sheet body/rule/chain API | S98: existing production native sheet.manage_rules and sheet.flange(base/contour) contracts. |
| Shape.flange/fold/hem/path_flange/perforate | No native continuation family | S99: native sheet history required, existing fixed XYZ picks need explicit validation. Semantic edge improvements may be separate. |
| Native formed/flat manufacturing output | No qualified sheet workflow | S100: production verification adapter uses sheet.export_dxf; verify actual native output, not 3D silhouette or assumed public method. |

Sources: production
`cadlib/src/scpf/frontend/{shape,sketch,model_components,model_assembly,sheet_metal,drawings}.py`,
`cadlib/src/scpf/ir/sheet_metal.py`, `cadlib/src/scpf/assembly_ir.py`,
`cadlib/src/scpf/backends/solidcraft/{assembly,sheet_metal}.py`; DEV
`src/forge/frontend/{sketch,components/component,primitives3d/shape}.py`,
`src/forge/ir/{shape,component,sketch}.py` and `api/modeling/`.
The production paths are pinned by the revision above. "Missing" means
no equivalent public contract located in these sources, not that the
native kernel cannot do it.

## Actual consumer dependency audit

Source inspection of the named files at the catalog pin. Prioritize a
model's physical geometry, saved edit and native ownership independently
from optional presentation. No new migration qualification was performed.

| Existing production model (path under models/) | Observed dependency | Proposed use |
| --- | --- | --- |
| basic/hinge/scpf/model.py | HingeLeaf.anchors() custom AnchorFrame; .attach(kind="revolute", value=60, limits=(0,180)) | S97 minimum real motion acceptance; two leaf occurrences and named axis, saved native joint drive. |
| subassemblies/hub75_display_frame_2panel/scpf/model.py | @assembly; two panel placements plus seven named coupler occurrences, linked copies and fixed axis-angle placements | S97 static hierarchy acceptance after detailed panel dependency. Preserve exact 9 occurrences, repeated definitions, local pose and independent coupler qualification. |
| subassemblies/hub75_screen_2panel/scpf/model.py | One panel definition, linked copy; alternating axis-angle placements | S97 smaller static placement/copy case; depends on panel. |
| assemblies/hub75-display2/scpf/assemblies/wood_frame.py | @assembly, named groups, parameterized boards and placement | S97 later static hierarchy/group case; not evidence that symbolic pose parity is already supported. |
| subassemblies/mft_rail_corner_assembly/scpf/model.py | Two MountingRailM8 parts with non-principal axis-angle placements, bracket and insert | Needs both S97 assembly and S98/S99 rail; avoid treating assembly alone as migration complete. |
| assemblies/simple_mft_assembly/scpf/model.py | Placement, rail/guide/dog/worktop; non-principal axis-angle support-rail orientation | Same dependency; verify actual transforms and existing material assignments. |
| basic/sheet_metal_bracket/scpf/model.py | 120×60 blank, t=2, r=2, K=0.44, two 90° flanges, 60° end flange, hem | S98 independent blank first; S99 real continuation acceptance, native formed/flat evidence S100. |
| components/latch/scpf/model.py | Sheet base, repeated fold, edge flange, tangent arc open chain and contour flange; also revolve and body materials | S98 open-chain acceptance and S99 multi-bend continuation; do not use ordinary solids as sheet substitute. |
| components/latch_hook/scpf/model.py | Closed profile, sheet base and fold | Smaller S99 native fold acceptance before latch. |
| components/mounting_rail_m8/scpf/model.py | Sheet base, rectangular sketch pattern/extrusion and four folds | S99 actual rail; unlocks MFT assemblies. Inspect saved hole/fold edits and flat manufacturing geometry. |
| components/hub75_panel/detailed/scpf/model.py | Box.taper, connected closed profiles, component copies and @assembly | Taper is a concrete missing production operation outside current explicit roadmap. Scope under S95 before complete HUB75 assembly claim. |
| basic/plastic_enclosure/scpf/model.py | Shell + Lip/Rest/Boss/SnapFit attach | S88 native features exist; actual consumer face-relative placement and remaining feature interaction still require catalog proof. |
| basic/plastic_enclosure_pi/scpf/model.py | Shell, Boss attach, sketch/extrude, fillet, material | S87/S88 candidate geometry; actual consumer migration and inner-floor placement verification independent. |
| basic/wall_hook/scpf/model.py | Named vertex/cardinal selectors and with_drawing | Separate qualified solid geometry from missing drawing output. Rerun actual current source before alleging an edge selector blocker. |
| components/hub75_tube_clamp/scpf/{common,model}.py | Closed connected arcs, chamfer, configurations | S90 native binary configuration and path arcs already have bounded proof; actual clamp acceptance remains catalog-owned. |
| components/mft_rail_corner_insert/forge/model.py | Qualified coordinate lip-root fillet workaround and per-body material forwarding; old post-extrusion moves | S92 positioned sketches can remove avoidable moves; S93 defaults and S94 named Boolean roots improve authoring. Do not reopen geometry or weaken existing acceptance. |

### Newly clarified priorities, not roadmap changes

1. S97 should distinguish static reusable assemblies/axis-angle placement
   from the hinge's actual revolute native relationship. Static hierarchy
   can be useful before every joint variant; existing Component/Occurrence
   must not be rebuilt. Drawing and exploded views can follow separately.
2. S98 first closed sheet blank and open chain/contour, S99 first a single
   fold/edge flange then real bracket, latch and mounting rail. S100 actual
   sheet.export_dxf and manufacturing verification. Production backend
   test_sheet_metal.py already supplies command and parameter-role baseline;
   its passing source tests alone are not new native evidence.
3. S95 record Box.taper as a concrete detailed-panel migration dependency,
   not an unspecified future expansion. Production Shape.taper requires
   Box and from_z measured from bottom independent of anchor, fixed straight
   lower section and inward per-side inset. Reuse production
   cadlib/tests/contracts/test_taper_ir.py and its typed native lowering.
   Do not assume two-section Loft reproduces the full contract.
4. Production combined transform, arbitrary constraints/move_points,
   drawing/exploded and broad feature exports are distinct gaps but no
   new actual blocker established by this source audit. Preserve all known
   supported behavior and mark unverified cases as such.

## S94 independent diagnostic (no public acceptance)

#429, native run 47441798032, exact head e960ac79, tested merge
93accada40975f4c4db7b0ab4f73124cf8b0b939, artifact 15898288831: simple
lip join feature 3 and subsequent lug join feature 5 introduce no new
F3:/F5: faces. Root pair F1:+x|F2:+y survives both joins; opposite root
F1:+x|F2:-y is also vertical. Exact R0.8 native fillet and saved reopen
passed. Existing generated_faces() prefix check cannot be used unchanged
for Boolean-created intersections, and vertical filtering alone cannot
disambiguate the two roots. Reuse actual operand adjacency; preserve
existing S75 selectors. Actual mirrored MFT evidence and API review remain.

## Remaining acceptance

Reconcile against accepted S93/S94, check qualified source/API and actual
catalog consumer revisions, then finalize S95. This note does not close
#423, reserve extra step numbers, approve new API, or change any frozen
snapshot. Production and CAD catalog repositories remain read-only.
