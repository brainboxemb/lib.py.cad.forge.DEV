# Change 0129 — Step0089 parametric corner radii and native mirror

Maintainer priority 2026-12-04; #369. Accepted S88 #387 at
0b9c1877f2238d093aa5161864de3a7c914bed23; permanent 47369960371 passed,
snapshot/step0088 74f30885639a48e56c8cd56db1b4f5de35c5a62d verified.

## Ordered investigation

1. Retain the actual rounded cross from CAD f18a58b9, with explicit
   radius expressions and atomic size/wall/depth rows (80,4,3),
   (60,2,2), (100,6,4), (80,4,3). Fit stays 0.25; guide depth is
   deliberately excluded from this isolated base. Compare no mirror,
   one mirror, and three mirrors with exact three-point arc control.
   Check saved document reopen, analytic volume, bounds, closure,
   native arc radii, actual mirror commands and inspected constraints.
2. Isolate native lowering versus native solver by replaying the
   actual failing command stream without Forge, including the
   fillet virtual corner and mirror constraints. Capture the precise
   failure and constraint identities; no expected-failure waiver.
3. Derive a fix only from the evidence. Preserve Path2D radius syntax,
   exact geometry, symbolic parameter edits, semantic curve names and
   native mirror semantics. Do not prescribe an implementation before
   identifying the cause or silently approximate the shape.
4. Qualify the isolated regression, broader sketch/parameter tests,
   full exact-head and permanent gates and immutable snapshot. The
   catalog consumer comparison remains separate.

For h=size/2, a=12.6265625+fit+wall, b=9.9909375+fit+wall,
ro=min(6,min(a,b)-0.01), ri=min(10,h-max(a,b)-0.01), the independent
quadrant area is h*(a+b)-a*b+(1-pi/4)*(ri^2-2*ro^2).
All original rows retain ro=6 and ri=10: moving corners, not changing
numerical radii, expose the defect. Add a separate radius-edit regression
if needed to verify the eventual solution. Keep existing named contour,
edge provenance and sketch fillet contracts intact.

No production Forge or external CAD edits. No new public contract.

## Additional control: directly authored whole cross

Maintainer request 2026-12-04: compare the full twelve-corner cross drawn
as one Path2D with twelve native fillets and zero mirrors against the
quadrant-based paths. No internal seam lines or origin corner. Identical
analytic full volume, bounds, radii, saved rows and tolerances. This is a
diagnostic, not a change to the public API or the CAD consumer.
The first native run 47371574449 reproduced the identical k10/k11/k15/k16
flip on a single quadrant; mirror is not necessary to trigger it.

## Native reproduction and regularity control

Run 47374598481 on fbe4774b confirmed the original Small edit fails
on one, two and four mirrored quadrants and on the directly drawn entire
cross. Exact direct native command replay (no Forge engine) reproduced
k10/k11/k15/k16. Inspection proves all four are tangent constraints
between the concave arc and the two adjacent segments and between the
outer arc and its two adjacent segments. The explicit-arc control passed.

The shared horizontal tangent segment length h-a-ro-ri changes from
+7.1234375 mm (Medium) to -0.8765625 mm (Small) to +15.1234375 mm
(Large). Thus original Small dimensions are outside the domain of a
regular tangent rounded cross. Explicit arc points can create a reversed
segment; successful volume/STEP alone cannot prove tangent continuity.
Test a separate radius expression min(10,h-max(a,b)-ro-0.25), giving
positive 0.25 mm minimum tangent length and Small inner radius 8.8734375.
Keep original negative reproductions unchanged until the controlled native
comparison completes. This diagnostic deliberately changes geometry at
Small; do not adopt it silently in the CAD catalog or claim STEP parity.

## Disposition: invalid model input, not a Forge defect

Run 47375326392 on bcf881cd: all three positive-gap native tests passed
all saved size edits and analytic geometry assertions (one quadrant, four
mirrored quadrants, directly authored whole cross). All five original
native paths rejected Small, and the explicit-arc historical control passed.
Maintainer 2026-12-04 approved rejecting the issue as a library bug. No
production change or new public API is required. Preserve explicit negative
assertions for the known tangent orientation error, not xfail or ignored
failures; positive cases must still pass every row. Do not claim failed-edit
transaction rollback: the native response contains errors and changed values.

Historical source brainboxemb/2026-009-01.cad.HUB75-display-frame at
87b12b705c1a50ae95dfe10a11b15fec4cd1e48d, file
`dsg/openscad/components/hub75/middle-coupler/hub75_middle_coupler.scad`
lines 719–779, has the same independent inside/outside radius clamps and
polygon ordering. The old model does not subtract the adjacent radius.
Historical commit 80f8cfb02c7cc1469c81deef98bfd8943c26a2ff separately fixed
Small guide disappearance from morphological opening with a 1.5 mm radius
on a 2 mm guide wall. Preserve that existing protection; it is not the
same defect. CAD handoff brainboxemb/2026-011-02.cad.solidcraft#408 owns
actual model correction and changed Small reference/fit acceptance. No
OpenSCAD or CAD source was changed in this investigation.
