# Verification and delivery specification

This document defines proposed acceptance for the OO DSD. All new test IDs below are provisional logical labels until entered in the repository's existing requirements/verification system by the approved change document. Preserve existing pytest.verifies IDs, parameter identities and assertions; new tests must have unique IDs and Given/When/Then descriptions. New test files go in owned directories (not native_legacy). Confirm actual fixture and traceability conventions on the accepted baseline.

## V1. Test layers and exact cases

| Proposed case ID | Test owner / proposed file | Input and independent expected result |
| --- | --- | --- |
| OO-A-01 | tests/unit/frontend/test_applied_operands.py | Box + Cylinder, Box - Cylinder, Box & Cylinder: exact left/right IR identity, operation join/cut/intersect, one collected root; no native call |
| OO-A-02 | same | Hole/Boss placed on exact receiver: native HoleIR/PlasticIR, source key by identity, one root; unplaced and wrong relation reject with existing code |
| OO-A-03 | same | Same-size separate operands compare equal but not identical; source-only lookup of foreign/equal/unapplied fails INVALID_FEATURE; alias succeeds |
| OO-A-04 | same | Apply free cutter or placed free Hole twice; source-only ambiguous, exact earlier applied result resolves; composed Hole remains INVALID_FEATURE in every mode |
| OO-A-05 | same | Build in two component scopes, including free placed operand not a root; reject cross-owner application/selection CROSS_COMPONENT_REFERENCE; owner roots unchanged after rejection |
| OO-A-06 | tests/unit/ir/test_receiver_history.py | Receiver -> join -> cut -> shell/fillet/rename: ordered exact receiver nodes, never visit right tool's private cut; copy/body-pattern boundary stops; shared earlier branch resolves |
| OO-A-07 | same | Legacy two cuts source_step indices 0/1 unchanged; existing named feature; new Boss after modifier operation_ref=1; malformed negative/bool/out-of-range selector or simultaneous selector rejects INVALID_FEATURE |
| OO-A-08 | same | Named feature/configuration eligibility unchanged, suppress only existing cut; authored contour through qualified copy/mirror stays readable but not pattern seed; existing shell and named edge policies remain bounded |
| OO-A-09 | tests/unit/backend/test_applied_pattern_plans.py | Direct native join/cut/Hole/Boss mapping: receiver then one exact seed then pattern, feature_sources index selects seed, no bodies in feature command; wrong/missing span fails backend_translation |
| OO-A-10 | same | Existing composed cylinder/cone cut maps ordered two-or-more native feature indices; no temp body, unsupported modes rejected as before; named and direct paths resolve same seed |
| OO-A-11 | same | New source valid structurally across all 4 pattern methods (linear/rectangular/circular/path); only qualified native combos accepted; independent path ownership preserved |
| OO-B-01 | tests/unit/backend/test_operation_lowering.py | Exact normalized plans against pinned baseline cases (primitive, attach, cut, join, transform, mirror/remove, sketch, pattern, named edge); equal command count, target/tool and feature indices, symbolic args, preparation metadata |
| OO-C-01 | tests/unit/backend/test_native_result_contracts.py | NEW live={}, created A, bodies A -> A; UPDATE target A live A/B, changed A, bodies A/B -> A; COMBINE target A tool B, removed B changed A -> A; BODY_PATTERN count3 target A, created C/D -> A/C/D; COPY creates C keeps A; RENAME A->C; REMOVE A -> empty |
| OO-C-02 | same | Wrong feature bool/-1/missing when required, duplicate created, created already live, lost receiver, changed foreign body, unexpected remove, wrong pattern count, invalid rename, malformed lists -> BACKEND_INVALID_RESPONSE; no state commit |
| OO-C-03 | same | Mirror removal only allows explicitly qualified immediately preceding surviving mirror; arbitrary other changed body rejected; no extra native calls or retry after invalid response |
| OO-D1-01 | tests/unit/ir/test_authored_support.py | Box 100x80x18 BOTTOM top (0,0,18), bottom (0,0,0), normals +/-Z; move x13 y7 -> top (13,7,18); bottom local Y reversed; existing XZ frame |
| OO-D1-02 | same | Existing supported finite extrusion/loft/join/rotation/reference symbolic cases compare exact original expected frames and expression dependencies; ambiguous/unsupported actual face not replaced by analytic datum |
| OO-D2-01 | tests/unit/ir/test_field_unit_roles.py | Test-local dataclass scalar length=10 mm, angle=30 deg, count=3 unitless, optional tuple counts; resolved roles and dependency order exact without modifying collector |
| OO-D2-02 | same | Shared same-role parameter resolves once, same identity under mm and deg rejects, distinct same-name declarations reject, ratio/atan and existing expression tests unchanged |
| OO-E1-01 | tests/unit/frontend/test_path_segment_normalization.py | current (10,20), LineTo(3,4)->(3,4), LineBy(3,4)->(13,24), ArcBy(through=(2,3),end=(4,0))->through(12,23),end(14,20); ArcTo absolute; named/radius/Close existing tests unchanged |
| OO-E2-01 | tests/unit/backend/test_plastic_option_dispatch.py | Boss/Lip/Rest/SnapFit existing command fields and symbolic dimensions; unknown spec rejected, not SnapFit; hole option error matrix preserved |

These are proposed new modules; if an existing owned module is the real owner, add the case there rather than duplicate it. Record the mapping in the approved change. A source test must not import backend to verify frontend-only behavior; backend tests consume neutral IR or commands; full integration uses public models. Retain existing tests/unit/test_direct_pattern_sources.py including exact indices; tests/unit/frontend/test_hole_pattern_source.py; tests/integration/forge/test_plastic_native.py (four explicit Boss operations), test_direct_hole_pattern_native.py, test_direct_vent_pattern_native.py, test_composed_cut_pattern_native.py, test_shape_patterns_native.py, test_owner_local_feature_names_native.py. Reconcile actual test locations with test-track migrations. Do not duplicate every existing native test.

## V2. Native mandatory new coverage for A2

Use existing fixture contract in tests/integration/forge (native_case, forge_session, native_query). Proposed file test_applied_operation_patterns_native.py. Add its unique basename to qualification.yml primary and traceability entries per accepted schema. All models explicit one receiver, save/reopen, edit and restore, independent geometry and exact command trace. Use same volume tolerance 1e-4 mm³ abs, rel=0 as existing Boss test, coordinate comparisons consistent with existing native fixtures (1e-6 mm where applicable); no relaxation. Check actual feature names returned by timeline inspection against pattern request, not generated strings.

### OO-N-01: additive primitive grid

Box(100,60,2, anchor=BOTTOM, name="Plate"); Cylinder(d=6,h=4,anchor=BOTTOM).move(x=-20,y=-10,z=2); + seed; rectangular_pattern count=(2,2), pitch=(40,20). One closed body, bounds (-50,-30,0) to (50,30,6); centers (-20,-10),(20,-10),(-20,10),(20,10); expected volume 12000+4*pi*9*4. Native one seed cylinder join and one pattern, no transient tool/new independent body. Save/reopen; edit height 4->5 (top 7 and volume 12000+4*pi*9*5); pitch X40->45 (right centers x25); restore. Use named input parameters in source script so actual native edits are observable.

### OO-N-02: additive sketch grid

Separate Box(100,60,2,BOTTOM), attached top Sketch rectangle 6x4 at (-20,-10), extrude positive 4, + seed, same grid. One closed body bounds as N01, volume 12000+4*6*4*4 = 12384 mm³; four raised regions at expected centers. Native one sketch extrude join and one feature pattern; no loft or temporary bodies. Save/reopen; height 4->5 yields 12480, pitch Y20->25 gives upper centers y15; restore. If current native attached join cannot pattern, retain exact failure trace and escalate, do not substitute another geometry.

### OO-N-03: face-relative Boss grid

Box(95,66,24,BOTTOM,name="Tray"), fillet R5 vertical, shell wall 2 open TOP. Seed Boss(d=6,h=4,hole_d=2.5).on(INNER_BOTTOM,x=-39,y=-24.5); apply +; grid count=(2,2), pitch=(58,49). Reuse independent oracle shape from test_plastic_native.py, but independent expected stations:
(-39,-24.5),(19,-24.5),(-39,24.5),(19,24.5).
Outer area O=95*66-(4-pi)*25; inner I(w)=(95-2w)*(66-2w)-(4-pi)*(5-w)^2; volume=24*O-(24-w)*I(w)+4*pi*((d/2)^2-(b/2)^2)*h.
One closed body, bounds (-47.5,-33,0) to (47.5,33,24). Vertical ray at each center hits floor z=w; at x+2 (annulus between bore and outer radius) hits z=w+h. Independently query cylindrical face centers/radii where exposed; ray checks and volume alone must not accept four bosses at wrong stations. Native exactly one plastic.boss and one solid.pattern.rectangular containing one observed feature, no extra bodies. Save/reopen, verify same stations and geometry at each edit:
1 wall 2->3; 2 height 4->5; 3 pitch X58->56 (right x17); 4 pitch Y49->47 (upper y22.5); 5 d6->6.5; 6 bore 2.5->3; 7 restore each individually to baseline, verify after each. Clearances remain sufficient. At bore radius 1.5 and outer radius >=3, x+2 remains annulus. Check parameter change errors empty and actual regeneration plus saved reopen; not only reported success. If native Boss pattern fails, record exact command, runtime version, error, state; no alternative cylinders, no loop, no geometry change to references.

### Capability matrix closeout

For each source/mode in A, document current evidence: frontend structural success, scripted translation, native qualification or explicit unsupported reason. Existing qualified combinations remain green. New rectangular additive cylinder, attached extrusion and Boss are mandatory; nonrectangular modes use common source resolver but require separate native evidence before claiming support. Inspect engine schema and existing tests first; batch focused probes where needed. A failure is an architecture/capability review item, not permission to make another special-case frontend gate. Do not claim a complete Cartesian product of native support.

## V3. Regression and delivery gates

These gates apply at a coherent acceptance milestone, not at each individual work unit. See [implementation plan](06-implementation-plan.md) for exact focused checkpoints, existing collection names, source-only feedback and the proposed M1–M4 grouping. Do not run full native or historical suites per local edit; existing required ready/permanent qualification remains unchanged.

1. Before coding: accepted base SHA, reviewed DSD, approved numbered change and design-impact record; capture existing example IR and normalized plans from exact baseline. Check active PRs and test ownership. Record production parity baseline 538faa7e999b5b40c111d1a7c105bbceb15c7ce5.
2. Work only on approved issue branch. Use existing pyproject ruff formatting/lint and mypy settings, static architecture gate, targeted pytest unit and source tests. Do not alter style gates to allow violations. Static import allowlists are explicit; update only for reviewed new dependencies, preserve layer checks.
3. Run focused native acceptance only after cheap gates pass; use existing build.yml/layer mechanism and native fixtures. Add primary inventory only for new accepted tests, no duplicate basenames. Use existing CI run configuration from accepted base, not copied stale step0096 config.
4. Compare old/new serialized examples, command count, native query count, copy/liveness, root/component identity, saved edits and geometry. No reference/tolerance updates to force green. Report actual differences; behavior-preserving packages must retain plan semantics. No broad isinst­ance-count threshold.
5. Full exact-head required qualification, review evidence, then repository /merge policy only. Permanent qualification and immutable snapshot acceptance before dependent step. Pages/Extended and consumer catalog remain independent of primary Forge merge; do not create new external blockers.
6. After A accepted, CAD #452 uses exact accepted upstream snapshot; independently qualify Pi against existing restored STEP blob f4da31253e08aed2ce2bd698beef67992d97cc4b and all existing saved edits. Update native history contract to one Boss + one pattern only. Do not touch lower edge or other geometry.

## V3a Review R6 — separate Step Report and source-first gate

Accepted review. Each numbered Change defines the approved intended work, design impact and planned acceptance; the separate Step Report records the actual result, deviations, tests and evidence after implementation. Do not put only actual results into Change or treat a green report as approval of a design deviation. Use the authoritative Step Report location/schema after DHF documentation integration; if not yet defined, stop before assigning the milestone and let the documentation owner settle it. Do not create a competing documentation tree.

Before native startup at F2/F3 and final readiness, require source-only API inventory, signatures/bindings, examples/IR fixtures, static rules and targeted/unit checks. S97 run 47532102641 is reviewer-cited evidence of the cost of late inventory failure. Keep final evidence-only validation (native results/trace links, qualification manifest) separate; it cannot replace source-only preflight. Compare actual command and native query counts with comparable baseline, not just wall time. No 899-isinstance reduction target. Maintain existing full ready/permanent primary gates and independent publication/consumer lanes. The proposed plan requests existing gates; no CI implementation changed here.

Add the R1–R5 negative/positive cases from the affected DSD sections to the existing test owners; group native cases with the already planned checkpoints, not a separate full test per review item.

## V4. Handoff report template

For each assigned package record: approved change, base/head SHA, requirement/test mapping, actual files and public contracts changed, exact cheap/native test counts, CI run IDs, source/native identity traces, independent geometry and edit observations, serialization compatibility, planned/native command and query counts, failed attempts and corrective action, explicit unsupported combinations, decisions requiring architect, final merge/snapshot evidence. If a capability cannot be demonstrated, do not mark passed. No background work or fabricated runtime measurements.
