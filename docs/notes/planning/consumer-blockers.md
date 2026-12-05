# Consumer blocker register — S95 parity audit

Last reviewed: 2026-12-05. Owner: Forge DEV modeling track (#423).
This is a live engineering register, not a new numbered step, a replacement
for issue evidence, or an instruction to merge catalog diagnostics. Update it
when a consumer reproduces a failure, a Forge contract is accepted, or a
consumer independently qualifies the replacement. Keep these events distinct.

Baseline: accepted S94 source `20199281e7d68dc9833647116fd748861955ae89`,
SolidCraft 0.54.1. Accepted S95 source `1597f3dd5772375eb880a06a366954407173b295`, permanent run [47510112745](https://github.com/brainboxemb/lib.py.cad.forge.DEV/actions/runs/47510112745), immutable `snapshot/step0095`. Production reference `538faa7e999b5b40c111d1a7c105bbceb15c7ce5`.
See [S92 method inventory](../research/production-parity-inventory-s92.md) for historical
coverage. Here F# means an issue in Forge DEV; C# means an issue or PR in
[the CAD catalog](https://github.com/brainboxemb/2026-011-02.cad.solidcraft).
Priority is a proposed work order, not a reservation of step numbers.

## A. Confirmed upstream blockers

| Proposed priority | Forge issue | Consumer and last evidence | Acceptance needed |
| --- | --- | --- | --- |
| P1 | [#435](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/435) component-local sketch/feature names | C#430/#431, S94 run [47501330923](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47501330923): duplicate local Profile rejected, unique-name linked control passes | Distinct owner scopes with identical local labels, linked copy, native identities and saved reopen; complete frame |
| P1 | [#436](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/436) mirror/remove result identity | C#431, S94 run [47500343289](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47500343289): surviving dependent mirror reported as changed, strict result guard rejects | Proven dependent identity and unchanged intended geometry, one removal, no unrelated changed body; full 33-body assembly |
| P1 | [#349](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/349) composite cardinal datums | C#435 same run: attached Box+Loft top rejected; C#380 Center originally had multiple front faces | Associative semantic datum, not arbitrary normal match or largest face; distinguish explicit Face selection |
| P1 | [#210](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/210) typed constants and associative occurrence translation | C#436, runs [47446468967](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47446468967), [47450084811](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47450084811): typed fixed constant and editable expression rejected by numeric Vector | Separate unit-checked dependency-free constants from actual associative placement; native saved edit for editable offsets; no num() flattening |

## B. Requested native parity / remaining contract gaps

These are not all absolute geometry blockers. Equivalent-looking temporary
consumer geometry is not proof of equivalent native editable modeling intent.

| Forge issue | Consumer motivation | Remaining scope |
| --- | --- | --- |
| [#450](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/450) | Detailed HUB75 housing C#432/#435 | Generic native tapered Extrude and dedicated TaperedBox. Loft is not a replacement. Scale factor separate; no generic Shape.taper. |
| [#302](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/302) | CornerBracket recessed seats | Generated floor/side-face references. Existing exact four-operation reusable seat is qualified with local/absolute placement. |
| [#297](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/297) | MFT Corner Insert diagonal symmetry | Arbitrary rotated Plane and native mirror; existing copy/rotate/mirror is expressible. |
| [#412](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/412) | Hinge and HUB75/MFT assemblies | Assembly owner, semantic attachments, native joints; existing reusable Component/Occurrence is foundation. |
| [#413](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/413) | Mounting Rail M8, latch and sheet bracket | Native sheet rules, base/contour, bends, folds and flat-pattern manufacturing. |
| [#423](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/423) | Wall Hook drawing; C#227 exploded views | Drawing and exploded presentation parity, separate from solid modeling. |
| [#403](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/403) | C#412 valid Edge stock | Parked S91 native tangent regression reproduced without Forge; exact full-contour control passes. No general radius/mirror fix claimed. |

## C. Qualified Forge capabilities; consumer adoption/verification separate

Do not schedule a duplicate Forge implementation merely because the issue
is still open. Keep any broader unqualified scope explicit.

| Forge issue | Accepted or independently proven | Remaining |
| --- | --- | --- |
| #253 | S64 numbered adjacency; latest C#349 head c411f888, run [47504285862](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47504285862): actual Wall Hook STEP max 0.0041754 mm, eight saved edits, same topology | Drawing and catalog activation, not chamfer repair |
| #294 | S94 named operand Boolean join edge selection | Actual MFT Corner Insert migration, exact STEP and eight saved edits |
| [#440](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/440) | S95 bounded finite detached multi-profile cut, permanent run 47510112745; one receiver, one native cut, two cavity locations, four saved height/depth edits | Actual four-bay C#435 detached candidate against S95; independent STEP and saved parameter checks, no temporary cutters. Attached composite top remains #349; other profile/pattern cases not implied. |
| #327/#326 | S87 shell face identities, S88 native Boss and plastic family | Pi full model saved edits and permanent adoption; arbitrary faces not claimed |
| #310 | S74 symbolic diagonal slot and MFT independent proof | Consumer adoption, broader symbolic cases not claimed |
| #249 | S62 exact Bolted Flange native contract | General composite datums remain #349 |
| #317/#273 | S75 operation/profile adjacency, S68 bounded blend lineage | Broader split/coplanar/generated face behavior distinct |
| #314/#291 | S93 component material/appearance, S92 positioned sketch planes | Consumer cleanup/independent requalification |
| #399 | S90 native binary configuration | Consumer adoption and broader variants as separately specified |
| #371 | Exact reusable composed truncated-floor hole pattern independently accepted C#396/#372 | No actual blocker; dedicated Hole API optional |

## D. Consumer-only qualification, design or integration

Latest exact-head CI checks on 2026-12-05. Green diagnostic CI is not green
permanent owner activation. No catalog PR here is unconditionally mergeable.

| Catalog PR | Evidence and classification |
| --- | --- |
| [#377](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/pull/377) Pi | Latest head 104a8307 [47504387081](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47504387081) green: all nine stage volumes match, independent full default STEP passes (23821.895358879832 vs 23821.895358879872 mm³). Log explicitly says full saved edits remain; earlier 48.148 mm³ default mismatch superseded. |
| [#349](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/pull/349) Wall Hook | Head c411f888, actual geometry and eight edits passed as above; drawing remains. |
| [#431](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/pull/431) frame | Head da6e51aa, [47503920154](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47503920154) green diagnostic, partial 31 placements/10 definitions; do not infer full 33-body success. F#435/F#436. Never merge temporary runtime hooks. |
| [#435](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/pull/435) housing | Head f7d5a9b0, [47504001724](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47504001724) green CI metadata; detailed job log unavailable in this review. Prior exact housing evidence retained; F#440 accepted upstream at S95 but actual four-bay retest is pending; F#349/F#450 remain. Never merge diagnostic. |
| [#436](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/pull/436) details | Head d7b53b6f, [47504075401](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47504075401) seven placements/four definitions; pair 16 placements and grid 40 placements, five definitions; saved shared bore 3→3.2→3 passes both housings. Fixed placements not associative offsets (F#210). Never merge diagnostic. |
| #410/#412 | Radius-domain design diagnostics, green historical CI but conflicting branches and changed Small/Large geometry need independent source/fit approval; #403 is a distinct parked kernel issue. |
| #297 | Historical visual evidence only; not mergeable as an implementation. |
| #282 | Installed physical clamp-state design requires approval, not a demonstrated missing Forge API. |
| #227 | Historical green exploded presentation, conflict and catalog-local integration; not a new solid modeling failure. |

## Maintenance and proposed next actions

1. Prioritize a small owner-scoping fix (#435) and a separate dependent
   mirror/removal diagnostic (#436), with exact native identity guards.
2. Requalify the exact C#435 detached single-cut candidate against accepted
   S95; the old verifier accepted the historical blocked outcome. Require
   positive qualification for detached, retain the separate attached #349
   diagnostic, independent STEP and saved edits. Do not merge temporary hooks.
3. Separate typed fixed occurrence offsets (#210) from editable native
   dependency semantics. Do not equate numeric control with parametric pose.
4. Qualify generic native taper before the dedicated TaperedBox (#450);
   retain production geometry, reference and native edit requirements.
5. Keep consumer geometry/STEP/saved-edit adoption distinct from upstream
   acceptance; do not block immutable accepted Forge snapshots on optional
   consumer cleanup. Update this register from new evidence, not PR title or
   open/closed state alone.

This document changes no API, source, step number, accepted snapshot, tests,
or roadmap ordering. Production and CAD catalog repositories remain read-only
for this audit.
