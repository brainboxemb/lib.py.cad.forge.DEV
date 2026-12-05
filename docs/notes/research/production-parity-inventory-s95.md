# Production parity inventory — S95 closeout

Status: accepted S95 audit and bounded remediation; not a claim of full
production parity. Reconciles the [S92 inventory](production-parity-inventory-s92.md)
with qualified S93–S95 and the [consumer blocker register](../planning/consumer-blockers.md).
The latter is the maintained source for current actual consumer blockers.

## Exact accepted baseline and evidence

- Production Forge source 538faa7e999b5b40c111d1a7c105bbceb15c7ce5.
- Accepted DEV S93 3f3ba428 (component Material/Appearance); S94
  20199281e7d68dc9833647116fd748861955ae89 (bounded named-operand join edges).
- Accepted DEV S95 source 1597f3dd5772375eb880a06a366954407173b295,
  [permanent run 47510112745](https://github.com/brainboxemb/lib.py.cad.forge.DEV/actions/runs/47510112745),
  evidence 3bdad53da2197306c249fa8c14e140738ff33bec,
  snapshot e1bbe82b149fbd12642b14310c8f9b467c1f70e1
  (tag snapshot/step0095). Source and archive tree both
  3b807840abeb9918bdba569b8d3ce7cb3c3d36a8; archive parents previous S94
  archive and exact accepted S95 source. No S94 rewrite.
- Accepted manifest reports all five layers passed, non-exploratory,
  source-clean verification, primary native scope. 1216 unit, 68 source
  integration, 432 selected native (449 collected, 17 omitted),
  228 tooling passed, 9 skipped. 206 TEST identities / 479 passing case
  links. The existing #454 exact-head payload is integrated; prior 431
  selected native test identities and 203 TEST rows were all retained.
- Accepted modeling.json blob 757e5b89b1466b4825734d44931ee0766e8c0e02:
  126 operations, nine geometry types, 148 usage entries and 130
  distinct referenced example files; 105 observed native support rows,
  21 not verified. These are operation evidence classifications, not
  exhaustive claims for every valid combination or another backend.

## Public exports and intentional compatibility boundaries

Pinned production cadlib/src/scpf/__init__.py and accepted DEV
src/forge/__init__.py have all eight original 3D primitive names, four
hole constructors, four plastic-feature constructors and ten original
2D/slot constructor names in common. Presence is not behavioral parity.
DEV also exposes Loft, declarative Path2D elements, positioned Plane,
Text2D, RegularPolygon2D, Component/Occurrence, and semantic references
as their qualified scopes define.

| Production surface | DEV classification |
| --- | --- |
| Depth; pv; lowercase direction helpers | Intentional alternative authoring: explicit depth/through_all, num, declarative path elements; no mechanical aliases. |
| Shape export; X/Y/Z/CENTER | Shape is an implementation type with public operations documented; Axis and Anchor enums supply authoring values. Not a byte-compatible import API. |
| AnchorFrame / AnchorTopology | Existing Face/Reference and component child references are bounded; custom assembly-owned anchor parity remains #412. |
| compile_model/run_script and error/warning types | Intentional engine lifecycle / structured ForgeError difference; no production runner compatibility promise. |
| Placement, assembly, DrawingView/Note/Revision/Dimension | Actual missing or differently scoped contracts; assembly #412 and drawing work separate. |

## Method-level S93–S95 reconciliation

Compared actual pinned production frontend shape.py, sketch.py,
model_components.py, model_assembly.py with accepted DEV frontend
primitives3d/shape.py, sketch.py and components/component.py. The
historical S92 table retains details, including sheet continuation and
open chains; this table records changed status and remaining limits.

| Production operation family | S95 state / remaining evidence |
| --- | --- |
| Shape.move / at / on / attach | Existing qualified bounded semantic placement; owner-relative transforms and assembly anchors are not identical contracts. |
| Shape.transform | Separate move/rotate; single captured/suppressible combined transform still unproven, not a confirmed new consumer blocker. |
| Shape.taper | Actual missing specialized construction, no generic Shape.taper planned. Maintainer direction #450: native generic tapered Extrude and dedicated TaperedBox. Native 0.54.1 schema provides taper angle (outward positive, inward negative), taper2 for separate second side; no scale input. Loft is not a replacement for native editable taper. |
| Shape.configure / export_feature | S90 bounded binary native configuration, feature()/named-operation identity; broad exported/combined feature contracts not implied. |
| Shape.fillet / chamfer / shell | Existing qualified S75/S87/S94 scoped selection, including named original joined operands. Actual Wall Hook S94 STEP and eight saved edits pass; #294 actual MFT adoption and #302 generated recess faces still separate. |
| Shape.with_material / with_appearance | Body-level qualified, S93 adds component defaults and ownership; actual consumer adoption separate. |
| Shape patterns | Existing qualified native linear/rectangular/circular/path families and explicit source selection. Broader production multi-source / arbitrary axes require separate proof. |
| Sketch.extrude / revolve / mirror / rectangular_pattern | Existing bounded native contracts. S95 adds direct finite detached multi-profile Cut in one operation without separate tool solids; native geometry and saved height/depth edits passed. Actual four-bay profile consumer not yet qualified. Standalone new-body, named/copied/shifted tools, split body and pattern combinations not generalized. |
| Sketch.profile / add / line and connected builders | Declarative closed profiles and Path2D for qualified scope, not fluent syntax parity. Open chains and arbitrary constraints/point-edit handles remain distinct gaps. |
| Sketch.sheet_metal / Shape.contour_flange, flange, perforate, path_flange, hem, fold | Actual missing native manufacturing family, S98–S100 #413. Do not substitute ordinary solids. |
| Component/ModelInstance.copy/feature/configure | Existing reusable definitions and linked occurrence identities, native configuration subset and child references. #435 feature namespace, #436 mirror/remove identity and #210 symbolic placement remain concrete gaps. |
| Assembly/group/attach/anchor/resolve | Actual missing full ownership/semantic relationship and joint contract, #412 S97. Reuse component foundation, no solver rebuild. |
| with_drawing / exploded views / presentation state | Missing production features; separate from actual solid geometry/ownership. Wall Hook drawing and catalog exploded presentation remain. |

## Current consumer implications

Four confirmed upstream blockers remain in the register's first group:
#435 component-local names, #436 dependent mirror/remove, #349 composite
cardinal datum, #210 symbolic occurrence placement. The S95 bounded #440
repair is now in qualified-upstream/consumer-revalidation, not counted as
an unimplemented Forge feature. Catalog C#435 head f7d5a9b0 contains the
exact four Path2D profile detached candidate and its separate attached
candidate. Existing panel_single_cut_verify accepts historical failures;
the detached S95 run must instead require successful native execution,
one targeted cut and independent retained-source STEP plus saved edits.
The attached Box+Loft top reference remains #349. TaperedBox #450 is
requested native parity, not a claim of equivalent Loft intent.

Latest verified catalog heads and evidence remain in the blocker register.
No catalog source, production Forge, reference tolerance or temporary
workflow changed in this audit. Actual Pi default geometry and Wall Hook
geometry/saved edits pass on their S94 pins; full Pi saved edits, native
drawing, frame completion and Installed-state decisions remain independent.

## Completion and efficiency

#457 merged with no change from exact qualified head 68886778. Focused
47506880571 passed 1190 unit, 68 integration and 76 selected native.
The initial combined run 47507510781 stopped at one verification marker
formatter failure before expensive CAD; formatting-only correction
68886778 passed full run 47507813466. Releasing draft status triggered
same-head 47509482984, also passed. Permanent 47510112745 ran from
10:34:59 to 10:38:06 UTC (187 seconds including publication/archive).
Three native workers selected 183+121+128 tests, backend wall time 87.86s;
earlier serial full candidate native phase 232.76s. Do not attribute
parallel runtime savings to new modeling logic. During rechecks, the
modeling track reviewed #435/#210 native boundaries, actual C#435 code
and the S96 generated API defects; S96 design proposal #459 is separate.

No additional numbered step, new public CAD API, runtime dependency,
changed neutral IR, new topology manager or loosened guard. Actual
consumer feasibility is assessed independently of green diagnostic CI.
The next planned S96 is version-bound modeling knowledge (#339);
#459 is design-only for explicit approval. Remaining gaps and
consumer blockers are tracked by their own issues; S97–S101 ordering
unchanged. Full implementation of all production contracts is not
required to close this audit milestone.
