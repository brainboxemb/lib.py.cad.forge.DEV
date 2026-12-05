# Archived former main roadmap (superseded)

## Retained prior roadmap and unresolved items

The material below is migrated from the former main plan so that unresolved
requirements and links are not lost. Historical step reservations and
qualification notes below are superseded by the current execution order and
live GitHub state; do not implement an old reservation without reconciliation.

## Current work

### Parameters before patterns (#145)

[Change 0052](changes/0052-parameter-foundation.md) records the maintainer's
accepted direction: simple flat scripts, then function-based root models,
eventually OO models, with clear source-loading/parameter/IR/backend ownership.
The initial parameter foundation is accepted on dev.

S29–S32 are accepted on dev (not promoted to main). S31 #155 final
qualification 46736969511 and permanent dev 46737484322 passed; S32
#159 final qualification 46737992077 and permanent dev qualification
46738512867 passed (637 tests), squash merged ac8a906f. [Change 0053](changes/0053-function-root-parameters.md)
selects explicit local function roots; [0054](changes/0054-num.md) uses
`num()` without an alias. [Change 0055](changes/0055-oo-parameter-scopes.md)
qualifies explicit local @component roots, ordinary constructors/inherited
class fields, shared parent inputs, explicit named independent child
parameters and linked occurrences. Remaining review items: automatic
child publication/include= and wildcard/alias mapping, body-only class
roots and automatic parameter binding for imported/implicit roots.
Later step contracts need separate review. Review bound-relative selectors
and sketch patterns after the scalar foundation; later review order follows
concrete needs. Keep parser/preprocessor separate from scalar/IR/backend code;
use focused module tests, end-to-end examples and native edit/save/reopen proof.

### Consumer-driven modeling and embedded Forge (#103, #174–177)

Maintainer-approved replanning, 2026-12-02, consolidating the maintainer's approved
edge selection, pattern naming, dimensioned constants, native slot family,
flat mounting rail and embedded-Forge requirements. Basic modeling remains
consumer-driven. Preserve each accepted historical snapshot, keep native
topology resolution inside the backend, and qualify each new step before
merging to dev. Step numbers after S37 below are proposed reservations, not
approval of unreviewed public contracts.

S35 and S36 are accepted on dev. Broader feature groups, instance
suppression and open-path grammar remain unqualified; see log.md for
completed qualification history.

| Step | Scope | Acceptance / dependency |
| --- | --- | --- |
| S52 | Consumer Hole and face-reference parity | #228/#229; [change 0075](changes/0075-hole-reference-parity.md), PR #231; exact Plate, native +, d/r, deferred resolution |
| S53 | Object-oriented frontend and IR ownership | #210; [change 0077](changes/0077-oo-ir-ownership.md); domain-aligned packages, primitive polymorphism, focused operation/profile ownership |
| S54 | Common backend execution model and SolidCraft adapter boundary | #210/#44/#122; [change 0076](changes/0076-shared-backend-model.md); shared execution, identity/history and planar selector contracts |
| S55 | Associative reference and placement resolution | #210; [technical design](design/associative-placement-s55.md), [native probe change 0078](changes/0078-native-placement-probe.md), accepted #235 on dev 8bd1691b8c994d742f0101cf21c621a14b27ef36; full exact-head run 46988807526 passed (1272 tests, 289 native); bounded same-owner Box TOP/BOTTOM attachment with symbolic offsets and edit/reopen; broader #210 remains open |
| S56 | Consumer Bracket and Hole parity | #234/#236/#237; [change 0079](changes/0079-consumer-bracket-hole-edges.md), accepted #238 on dev a19f64cadac20eaa687d1d0094aa9c4fb2308638; full run 47053498554 passed 1301 tests (299 native); through_all, inferred native entry direction, named segment adjacency and embedded nullable diagnostics; external WIT/remote acceptance pending |
| S57 | Bounded second CAD adapter | REQ-015; [change 0080](changes/0080-mitcad-adapter.md), accepted #239 on dev fabf3ea917c46d878b38af50aa67097599694bf9; full run 47059774930 passed 1313 tests including 301 native; same authored Box/fillet/Hole and saved edits on both kernels; broader Mitcad parity not qualified |
| S58 | Direct applied-operation patterns and authoring clarity | #242; [change 0082](changes/0082-direct-pattern-sources.md); accepted #244 on dev bc1df500fa228d76d0a50fe6840fdbba9cfe78c8, full run 47064511607 passed 1326 tests (305 native) |
| S59 | Native runtime batching and build optimization | #201; [change 0083](changes/0083-runtime-batch-qualification.md); accepted #245 on dev 9d9236814fdf7fb5737f4a063252feb16512946a, full run 47069691876 passed 1337 tests, 206.6s runner, 422 CLI launches in two containers; permanent dev run 47070352376 passed (172.30s runner, 122.56s backend); further performance tuning remains in #201 |
| S60 | SolidCraft 0.54.1 runtime qualification | #246; [change 0084](changes/0084-solidcraft-0541-runtime.md); accepted #248 on dev 26f8e3c144872c92e1144ca3ce02035609798ec3; full run 47076243089 passed 1338 tests, 306 native; permanent run 47077415025 passed (199.22s manifest); two order-reversed paired native benchmarks inconclusive (124.94s/107.33s and 99.03s/118.05s) |
| S61 | Composition qualification | #210; [change 0081](changes/0081-composition-evidence.md); accepted #243 on dev a59f99f01434ff64b75fb6df09dbab1cb492231a, full run 47077600011 passed 1349 tests and 25 cases; permanent run 47079988287 passed and published |
| S62 | Composite cardinal support and native associative placement | #249; [change 0085](changes/0085-composite-top-reference.md); accepted on dev 0b957540b305c4ccd0b278bf9af8e20b4372ca3c |
| S63 | Standard Python Enum component inputs | #257, PR #259; accepted dev cd047683336d2860706256b99c048f342fed2e74; full run 47089935119 passed 1369 tests (313 native), 26 composition cases; no native enum parameter |
| S64 | Fillet/Chamfer architecture review and native edge resolution | #262/#253/#261; [change 0087](changes/0087-edge-parity-priority.md); accepted dev 95abe6e21261983b303deaa2b26e830b55f08b7d; run 47093901119, permanent 47094881066 passed; 1374 tests, 314 native, production Wall Hook STEP comparison |
| S65 | Semantic edge-selection composition and named segment endpoints | #260/#265; change 0087 + [0088](changes/0088-segment-endpoint-edges.md); accepted dev 1d426a507e56c727bddd6443ffa3e5ed009cbd91; full run 47094962016 passed 1391 tests (318 native), 26 composition; permanent dev run 47095669388 passed |
| S66 | Intuitive right-handed standard sketch planes | #268; [change 0089](changes/0089-standard-sketch-plane-frames.md); accepted dev 04488fadffb2bac52b591dd6450ae9850ade4bb2; full 47097338525 passed 1413 tests (336 native), 26 composition; permanent 47098206196 passed |
| S67 | Explicit native tangent-chain propagation | #272; change 0090; accepted dev 2b72f90c15c73f7fc8d83361a30c491daec4bde4; full and permanent passed |
| S68 | Named operations and backend topology provenance | #273; [change 0091](changes/0091-named-operation-provenance.md); accepted dev d8894e2f514d1818a657456257b3c977abbef115; full 47108610126 passed 1436 tests, 341 native, 26 composition; full public CornerBracket production parity; permanent 47109618903 passed |
| S69 | Native material and appearance | #281; [change 0092](changes/0092-material-appearance.md); restore production authoring contract; accepted dev 90d0155c54943132a8269d821fe5d01fc9566e2f; full 47120163495 and permanent 47121017947 passed 1455 tests and 26 composition cases |
| S70 | Face-relative holes on independent signed sketch extrusions | #287; [change 0093](changes/0093-extrusion-face-relative-holes.md); approved priority after S69; native probe #290 passed 47119105527 including exact consumer and ten saved edits; accepted dev 2fe9ed89f56c48c2efeeef854a9750df6a4a4465; full 47121327093 and permanent 47122340318 passed 1467 tests and 26 composition cases |
| S71 | Text2D | #255/#198; [proposed design](design/text2d-s59.md); native text, engraving and raised labels; #240 passed 47054890237; #295 native 47121855951 passed editable link/font/counter rays; attached text add/cut approved 2026-12-03; standalone extrusion deferred #298; change 0094 |
| S72 | Shell | #256; [proposed design](design/shell-s60.md); native wall thickness and open faces; #240 passed 47054890237; #295 true ellipse native shell proof 47121855951; production parity approved under standing guidance 2026-12-03; change 0095 |
| S73 | Same-owner cardinal datum through-all cuts | #307; [change 0097](changes/0097-cardinal-datum-through-all.md); maintainer-prioritized repair, after Shell and before S74; native through-all and unique supporting face qualification |
| S74 | Symbolic placement of native diagonal straight slots | #310; [change 0098](changes/0098-symbolic-diagonal-slot-placement.md); high-priority Simple MFT consumer correction; native fixed-direction slot translation, pattern/mirror and edit/reopen |
| S75 | Exact operation/profile face provenance for Edges.between | #317; [change 0100](changes/0100-consumer-edge-provenance-and-priority.md); consumer blocker after S74; native CornerBracket without repair wedges |
| S76 | Sketch Transformations | #303; [proposed design](design/sketch-transformations-s74.md); individual Polygon2D/Path2D copy and mirror for HUB75 #180; qualify existing native mirror and exact closed center/end arcs only if needed; review rotate/at and native semantics |
| S77 | Tube family | #198; [change 0096](changes/0096-tube-family-parity.md); Tube, RectTube, OvalTube built on qualified Shell; production parity implementation may be prepared in parallel, accepted after S76 |
| S78 | Revolve | Native profile/axis; named join/cut pattern dependency |
| S79 | Loft | Native sections, exact tapered seam guide |
| S80 | HUB75 Center Coupler | #180; qualify immediately after Revolve/Loft; permanent independent geometry comparison and measured simplification |
| S81 | Sweep | Native profile/path and orientation; only after HUB75 qualification; review required open-path support |
| S82 | Component parameters | Publication and scoped child-local naming |
| Deferred (no reserved step) | Native Pipe | No identified current consumer requirement; not a prerequisite for Revolve/Loft or HUB75; revisit on concrete demand |
| Deferred (no reserved step) | General open Path2D and additional arc vocabulary | #198; [retained proposal](design/open-path-arcs-s73.md); open chains, sweep/tangent arcs only on concrete Pipe/Sweep or other consumer need; bounded closed center/end arc support may be required by S76 |
| Deferred (low priority) | Sketch Modifiers | #304; [retained proposal](design/sketch-modifiers-s74.md); native offset and post-construction 2D fillet/chamfer, revisit on consumer demand |
| Deferred (low priority) | Standalone Text2D extrusion / multi-body result | #298; separate contract review; no reserved step; does not block S71/S72 |

S40 is a separate compatibility milestone, not a feature expansion. See [change 0064](changes/0064-solidcraft-053-runtime.md).
Published image v0.3.10 is verified as SolidCraft 0.53.0. Production
Forge #1038: 334/335 verification stages passed, including 203 geometry
comparisons; native saved Slot Family volume differs by 0.106677 mm³
against 0.02 mm³ tolerance. Accepted by maintainer for runtime publication
only; no tolerance relaxation or claim of DEV qualification. CI requires numeric step names, so reserve step0040 and shift later
unaccepted reservations by one. Keep historical runtime pins unchanged.

S38/S39 deliberately retain #174's explicitly approved immediate priority
after S36/S37. This removes the need to keep patching Forge inside the
SolidCraft plugin. Document storage/save/load, UI and RustPython interpreter
patches belong to the plugin, not Forge. S38 #185 ports the earlier isolated candidate 2224be8 after confirming
its four source-file bases were unchanged. S38 has been reconciled with accepted S37 and qualified. Change 0062 supersedes the older draft 0061
memory change number. No changes to
production Forge or the catalog are part of these steps.

S39 #189 accepted on dev 307fe5af after final run 46867629420
passed all 766 tests (48 static, 488 unit, 51 integration, 178 native,
1 docs), lint, formatting and typing. Its complete step0039 directory
is blob-identical to the candidate a4b567d8 tested by plugin #6 in
run 46866581920 (33/33 native host cases, 14 controller tests).
Maintainer handoff 2026-12-02: finish the Forge-side integration now;
perform final accepted-pin testing in the plugin project before S40.
Permanent dev publication run 46869500248 started after merge.

### Priority consumer parity correction (#205)

Maintainer approved on 2026-12-02: finish S43/S44, then prioritize S45 before Cone/Torus. The catalog reproduces a production parity gap in valid `Box(length_mm, width_mm, height_mm, anchor=BOTTOM)` input. No public API change is required. Preserve symbolic placement through native lowering; classify backend translation failures as such. Audit numeric bounds/frame and transform helpers for similar gaps; port existing production verification expectations. See [change 0068](changes/0068-parametric-placement-parity.md). S41–S50 are accepted on dev. S50 #222 merged at b7524f72399ae7d02f68bcdf35bc7f2909fa038d following full qualification 46965380798 (1237 tests). S51 #225 accepted on dev at 8a28a27ef66aa5eed75b965b3874bed43db71c8a after exact-head full run 46967052514 passed (1238 tests: 53 static, 847 unit, 51 integration, 286 native, 1 docs; lint/format/types passed). Permanent dev run 46975010997 pending. S52 #231 accepted on dev at 969fad0ca5f11cc829a127287d462d1941abb0d4 after full exact-head run 46978289179 (1252 tests: 53 static, 860 unit, 51 integration, 287 native, 1 docs; lint/format/types passed). Native independent Plate save/reopen and thickness/spacing edits passed. #228/#229 closed in Forge DEV; independent consumer can pin step0052 at this revision and qualify separately. S53 #232 accepted on dev at bd6e180045954b04657b0d578aedbc591035961a after exact-head full run 46981455585 passed (1261 tests: 53 static, 869 unit, 51 integration, 287 native, 1 docs; lint/format/types passed). S54 #233 accepted on dev at c68b93183c1587849f79d848193485c9bb9f4e0f after full exact-head run 46983626499 (1268 tests: 53 static, 876 unit, 51 integration, 287 native, 1 docs; lint/format/types passed). First shared execution/observed planar policy extraction; no new native placement capability. Remaining body operation/reference separation and actual associative placement are not resolved by these slices. Consumer may pin step0048 at 1e304a6fca26073698487a32d53e0b0902dacf3f (permanent dev run 46957916409 passed); independently qualify the consumer. S47 at 69eaa86a1e82764871248218199dc3b6e5f72883 is permanently qualified. #210 tracks remaining reference gaps. See changes 0070–0071 and log.md. S49 #218 accepted on dev at 0fc733202d383400181aee9d96ec6c083ec29b40 (final candidate 46961323913; permanent dev run 46962282081 passed). S49 supersedes automatic named-derived declarations only from S49 onward.

### Architecture and composition repair (#210, #228, #229)

Maintainer requested implementation after the 2026-12-02 audit. See
[audit](audits/composition-architecture-s51.md) and
[production parity](audits/production-forge-parity-s51.md), including production
v0.30.1 fix #1029/#1032. Correct misallocated geometry responsibilities before
unrelated feature expansion. S52 is the approved first slice; do not infer
general composite placement support from Plate alone. Preserve native through-all,
actual face resolution and symbolic references. Port production sample plate,
Hole family and relevant independent consumer regressions as contracts become
available. The maintainer approved the shared-backend/adapter/connector direction;
see [design](design/shared-backend-adapters-connectors.md). S53 first corrects OO frontend and IR ownership at the maintainer's request. S54 is the first
bounded shared-backend extraction. S55 has qualified bounded public attachment; S57–S58 remain scope reservations; S56 consumer repair approved 2026-12-02; no broad adapter rewrite
or new modeling API without concrete design/qualification. Production and consumer repositories are read-only from this task.

### Basic modeling priority and risk-based build scope

Maintainer priority update 2026-12-03: S63 Enum, S64 edge parity and S65 edge composition and S66 standard-plane orientation, S67 tangent chains and S68 generated-edge provenance and S69 material/appearance and S70 face-relative holes (#287) precede Text2D and Shell, which precede S73 cardinal datum through-all repair (#307), then S74 symbolic diagonal slot placement (#310), S75 individual sketch transformations (#303). Maintainer priority clarification 2026-12-03: no independent open paths/additional arcs step ahead of transformations. Existing HUB75 guide uses closed center/end arcs; qualify only that bounded capability within S75 if necessary, without adding general open chains. Further maintainer clarification 2026-12-03: insert urgent #317 as S75 after S74, S76 Sketch Transformations, S77 Tube family (simple composition of qualified features), S78 Revolve, S79 Loft, S80 HUB75 Center Coupler, S81 Sweep. Defer native Pipe without a reserved step, alongside general open paths/additional arcs and sketch modifiers (#304). Do not make Pipe/Sweep prerequisites for Revolve/Loft or HUB75. Keep each initial feature slice bounded; no speculative architecture changes. Track full production parity in #261. S57 bounded second adapter accepted; S58 direct pattern consumer correction accepted; S59 build optimization accepted; S60 SolidCraft 0.54.1 runtime qualification precedes S61 composition qualification and new modeling extensions. Tube remains dependent on qualified Shell. This changes ordering, not approval of unresolved public signatures.

Maintainer approved the priority expansion on 2026-12-02. See [change 0065](changes/0065-basic-modeling-and-risk-based-ci.md). S41 and S42 already have approved API direction; proceed without another approval for those contracts. New Hole and primitive signatures are proposals until reviewed; native feasibility and regression probes can proceed. Feature Mirror and multi-feature grouping are not S42 prerequisites: actual HUB75 source supports sketch mirrors, circular/linear patterns and later native revolve/loft. Keep historical steps immutable. Report selected model collections, exclusions, reasons, wall time and complete qualification separately. Full active-step gates remain the merge default; introduce explicit risk-based focused model selection first, without silently weakening the acceptance gate.

### Edge modifiers: current qualification and remaining work

[Change 0060](changes/0060-basic-solid-modeling-priority.md) establishes
basic modeling priority. [Change 0061](changes/0061-edge-modifiers.md) (#170, merged main)
specifies semantic selection and backend-only topology resolution. Raw native feasibility #169 at e08f2f9b passed 163 backend tests,
including twelve cardinal pairs, rotated box groups and horizontal cylinder
and drilled-plate edges. Rail probe is isolated in #179. Newest #169 is red on native flip
orientation, not baseline edge selection.

S36 #172 merged to dev a7fc5eae after current-head runs 46856580450
and 46857735311 passed. S37 #182 accepted on dev 945b8dc2 after two exact-head successful
runs 46865697803 and 46866365520 (734 tests). Native two-distance geometry and parameter edit/reopen work;
#184 tracks flip: direct native tests on identical saved source have not
shown the required orientation exchange with index picks. Do not mark
flip qualified from volume or a stored flag alone. The 0.50.0 candidate
explicitly rejects flip=True at native translation while preserving the IR
and public parameter. Retested on 0.53 in #194: same result for index and point picks. Upstream kernel explicitly chooses the face leaning most up (down with flip); equal lean uses the same topological first face for both values. Vertical tie behavior is intentional, not evidence of a kernel defect. Top/side native orientation tests passed for point and index picks in run 46875786785, confirming the documented chooser. Preserve Forge fail-closed restriction until the public contract is reconciled. No synthetic geometry workaround.

S36/S37 use one backend-neutral edge selection contract. Native lookup,
adjacency, tolerances, curve classification and identity binding stay
inside the SolidCraft backend. Horizontal includes curved edges lying
in horizontal planes; no endpoint-only inference of arbitrary curve
planarity. Exclude native seams only on qualified evidence. Fail on
ambiguous selection and unclassified cases rather than silently dropping
geometry. S41 restores named sketch provenance with the existing neutral
contour IR; do not introduce a second CAD kernel. Compare against production
pin 538faa7e999b5b40c111d1a7c105bbceb15c7ce5 and consumer catalog
brainboxemb/2026-011-02.cad.solidcraft. Use Plate/Sample Plate, Simple MFT,
Wall Hook, Corner Bracket, Benchdog Clamp and asymmetric chamfer examples.
Tangent chaining needs a concrete consumer and explicit default review.

### Pattern and parameter follow-up

[Change 0059](changes/0059-pattern-api.md) establishes linear direction,
rectangular count/spacing pairs and plane, circular center/axis, and path.
[Change 0057](changes/0057-profile-selection.md) and
[0058](changes/0058-shape-patterns.md) retain the bounded profile selection
and body/feature pattern contracts. S33/S34 are accepted; preserve the
qualified suppression limits (single-circle generated rectangular instances;
no seed suppression, deleted/recreated suppressed instances, circular
suppression or chaining suppressed grids). Explicit profile curve lists
are fixed on count changes, not dynamic suppression.

#173 replaces public right/left alignment values with start/end, keeps
center and default forward Axis.X, and maps legacy backend vocabulary
only at translation. No compatibility alias is required for DEV.
#176 requires uppercase unit-bearing constants such as PITCH_MM to keep
units without becoming editable parameters. Direct SolidCraft probe #169 succeeded in runs 46856866588 and
46857946005: floor(length_mm / (100 mm)) stays unitless and recomputes
on native length edits without a pitch parameter. Remaining implementation
is Forge-side typed constant handling. Preserve unsuffixed numeric constant semantics;
review typed constant representation before implementation.

### Slots and M8 mounting rail

#177 restores the five production constructors with their existing
semantics: SlotCenterToCenter2D, SlotOverall2D, SlotCenterPoint2D,
SlotArcThreePoint2D and SlotArcCenter2D. Use native sketch.slot commands,
neutral typed IR and observed boundary/construction identities. Qualify
move, profile and sketch extrusion, straight symbolic endpoints and width,
pattern/mirror and native edit within supported limits. Curved point
parameters and symbolic diagonal endpoints require their own feasibility
evidence. Do not silently substitute polygonal approximation or Path2D.

#175 uses the catalog's actual pitch: round diameter 12.5 at Y=12.5 and
62.5; longitudinal slot 10 x 6.4 at 37.5; transverse slot 15 x 8.4 at
87.5; repeats every 100 mm from the fixed Y=0 start. No sheet-metal folds
yet. Initial strategy: three native sketch patterns (pitch 50/100/100)
with counts derived from one length parameter; accept full openings even
in partial repeat units (explicit proposed policy). Required hole counts
(round/longitudinal/transverse) at 150, 250, 350, 1000 mm are 3/2/1,
5/3/2, 7/4/3, 20/10/10 respectively. Qualify dimensions, exact radii,
positions, volume and save/reopen length edits with no Python recompilation.
Reassess behavior near minimum supported lengths and openings touching the
end before claiming arbitrary lengths. Grouped four-source feature patterns
are a later separate enhancement if needed for old Forge parity.

Experimental #169 run 46844442806 failed on units. Replacing uppercase
pitch with explicit length parameters moved past the unit resolver;
46844845045 failed on native sketch pattern construction identities
(163 other backend tests passed). Diagnose native replies and per-pattern
construction tracking without weakening checks; determine whether the
issue is mixed source types, multiple patterns, or a backend limitation.
Use native Slot constructors in the final consumer example, not the
temporary Path2D probe. Keep raw experiments separate from accepted steps.

### HUB75 Center Coupler (#180)

Permanent consumer qualification, requested 2026-12-02. Catalog
models/components/hub75_frame_coupler, variant hub75-frame-coupler-middle
(Hub75FrameCouplerMiddle in scpf/family.py). Use the retained native source
as independent authority. Investigate during S42 so missing native
pattern/mirror contracts are identified early; reserve S80 for the full
baseline after required modeling operations are qualified.

Start with Medium dimensions (80 mm size, 4 mm wall, 3 mm base, 6 mm
guide), reference ticks and holes off. Reuse repeated guide regions,
paired bushing clearances, mounting bores and locator pad/pin stacks
where geometry proves symmetry. A diagonal pair may need a half-turn
rather than a single mirror. Preserve the tapered seam guide and source
asymmetries. Later qualify reference ticks and blind tapered reference
holes independently; avoid Python-generated copies when native
associative patterns are possible. Compare geometry to pinned native
reference, inspect counts/positions and feature history, test upstream
parameter changes and save/reopen, measure code size, command count and
runtime. Review actual gaps (grouped feature patterns, feature mirror,
tapered geometry, etc.) before implementation; do not assume these
contracts already exist. Full configuration table parity remains a
separate future requirement. Do not edit the production consumer.

### Deferred scope

Later, revisit native grouped feature patterns, shape instance suppression,
sheet metal and other production modeling gaps through concrete
consumer models. Do not imply full production API parity from the above
roadmap. Shell, Revolve, Loft, Sweep and deeper parameter work retain
separate design and qualification reviews.

### Carried modeling limitations

- #122: cross-group copy/placement dependencies. No synthetic source rebuild.
- S24/S25: general topology selectors, Component/Occurrence paths,
  independent finite face extrusion, cross-body/shifted dependencies,
  composite datums and general mixed sketch/solid roots remain deferred.
  See [topology and attached sketches](design/topology-and-attached-sketch.md).
- S26–S28: general planar contour Boolean lowering, explicit constraints,
  typed downstream segment/vertex selection, open paths, center/tangent
  arc authoring and line/arc or arc/arc corner fillets remain deferred.
  MitCAD qualification is pending. Native rejection of oversized impossible
  fillets has not received a dedicated regression case.
- Component/Occurrence poses remain rigid; no component mirror API or
  synthetic reflection. Shape-level mirroring and naming/copy are accepted
  in S20/S21. Revisit sketch copying with a concrete use case.
- S30: symbolic anchors, origin-dependent rotation after symbolic move,
  general parametric planar Booleans and standalone parameterized face
  sketches remain deferred. CADMath sqrt/round/floor currently require
  unitless inputs. Like-dimension length/length unit cancellation is now qualified in S33.

### Deferred grounding and rigid-group unlocking

Maintainer decision 2026-12-01: no standalone locking implementation now.
SolidCraft 0.50.0 `occurrence.ground` fixes/frees a placement for the
joint solver; SolidCraft 0.52.0 `component.unlock` removes rigid joints
or an imported rigid group from a component's contents, allowing its
parts to move individually. These are different native operations.
Do not expose a generic lock/unlock pair or add a Forge joint solver
without a concrete joint/constraint use case and separate approval.
Keep the existing runtime pin and S18 placement behavior unchanged.
Locking has no reserved step number; review with future joints and constraints.

### Deferred Boolean result cardinality (#44)

S13 qualified independent roots, native split cut and save/reopen.
SolidCraft explicitly rejects empty intersection. Preserve this failure;
no kernel emulation. Downstream operations on multi-body or empty results
remain unsupported. Keep #44 open and carry the limitation forward until
broader Boolean support is needed and qualified.

### Deferred catalog implementation strategy

Keep direct typed code for now. Compare handwritten code, generation,
interpreted declarative mappings and hybrid approaches when the basic
modeling semantics are clear and a catalog of roughly ten shapes makes
repetition measurable. No generator or mapping interpreter yet.

### Later

Further transforms, configurations, assemblies and other
requirements retain separate proofs. PythonSCAD is a semantic reference,
not a replacement for the existing Forge operator API.

### Focused CI follow-up (#22)

Draft-PR focus has passed live qualification. Verify manual Actions
dispatch step/layer inputs after the workflow is available on main.
The shared PR preview remains full-qualification-only; any extension
to exploratory evidence requires separate review. Integration test discovery
(#143) and normal newest-step selection have been restored on dev.

## Ordering

S1–S73 are merged on dev. S73 #315 merged at e15eb85d9d75619b30b5e2deeab78731aabbea6f; exact-head 47146368089 and permanent dev 47147382177 passed 1500 tests including 363 native and 26 composition cases. S74 remains in qualification. S72 #301 merged at 5288d998ab223f0bc59d6e50e52adbc65e6bd0f8; exact-head full 47134171650 and permanent dev 47136472954 passed. S71 #300 accepted at 4a53aaecc6ac3505c878469f350372a1987f03f7; exact-head full 47132864853 passed 1477 tests (353 native) and 26 composition cases; permanent publication 47134047390 pending at last verification. S72 #301 focused 47130173539 passed 1490 tests (358 native). S73 #307 inserted after Shell by maintainer request 2026-12-03; preserve historical snapshots. S74 #310 inserted after S73 by maintainer request 2026-12-03; shift only unaccepted reservations S74–S82 by one. Priority clarified again 2026-12-03: remove the standalone open-path/arcs reservation, restore transformations to S75, Tube to S76, and shift only unaccepted later reservations. Change 0100 supersedes this reservation: urgent #317 S75, transformations S76, Tube S77, Revolve S78, Loft S79, HUB75 S80, Sweep S81; Native Pipe deferred. Existing Tube preparation #308 originally named step0075 must be transplanted as step0077 after S76 acceptance; no out-of-order merge. S68 exact-head full qualification 47108610126 passed and merged; permanent dev 47109618903 passed. Full public six-segment CornerBracket, six edge modifiers, four wedge cuts, sixteen holes, saved edit and independent production STEP comparison passed. General vertex identity and renamed/split lineage remain deferred. S67 accepted 2b72f90c15c73f7fc8d83361a30c491daec4bde4, full 47098453898 and permanent 47099201269 passed 1425 tests, 338 native. S66 XZ positive local v = +Z and normal -Y, all 18 new native plane tests plus migrated Bracket/Wall Hook passed. S69 material/appearance #281 and S70 face-relative holes #287 precede Text2D (S71) and Shell (S72). Native material feasibility #283 passed 47114338275; S69 #286 accepted dev 90d0155c54943132a8269d821fe5d01fc9566e2f, exact-head full 47120163495 and permanent 47121017947 passed 1455 tests, 347 native, 26 composition cases; build/dev manifest confirms permanent publication. S70 #292 accepted dev 2fe9ed89f56c48c2efeeef854a9750df6a4a4465; full 47121327093 and permanent 47122340318 passed 1467 tests including 350 native and 26 composition cases, complete consumer and ten saved edits. Permanent build/dev manifest matches the accepted source SHA. Consumer can pin S70 and independently qualify. S64 independent production Wall Hook comparison passed at 0.05 mm surface and 0.05 mm³ volume thresholds; S65 grouped endpoint and mixed semantic selectors qualified one native feature and saved edits. S66 #270 intentionally changed XZ orientation; preserve historical geometry through source migration. #261 full parity inventory and #184 chamfer flip remain open. S62 accepted at 0b957540b305c4ccd0b278bf9af8e20b4372ca3c (1358 tests, 310 native, 26 composition cases). S40 #193 passed final qualification 46875530619 (777 tests) and merged at d5eec1513d35057227e54950d51bc641b64a52c4. The plugin project can pin this immutable step0040 revision and qualify its 0.53 host independently. Accepted-pin plugin run 46873204989 passed 38/39 per platform; RustPython source-location diagnostic parity remains open, not a geometry or transport failure. Keep the plugin upgrade and its host qualification separate. Keep the plan and issues reconciled after each acceptance. Qualify each boundary; promote dev to main only after explicit review. Stable source promotion remains separate.

## Next consumer correction (approved priority)

#249 requires composite cardinal datums to resolve in the backend, not frontend. Approved S62 before Text2D, 2026-12-03. [Composite reference design](changes/0085-composite-top-reference.md). Superseded ordering: S63 Enum, then S64/S65 edge corrections per change 0087, before S66 orientation correction, S67/S68 CornerBracket edge follow-ups and Text2D.

### SolidCraft-focused qualification

Maintainer direction 2026-12-03: [Change 0101](changes/0101-solidcraft-primary-qualification.md) supersedes the requirement for routine dual-backend and duplicated full consumer-model qualification. Primary qualification is SolidCraft library-level coverage; independent source-pinned extended qualification follows successful publication, with catalog owning complete model parity. Keep urgent S75 and subsequent feature order unchanged. Implementation and measured primary-gate speedup pending (#201).
