# Change 0141 — Step0091 valid asymmetric Edge stock mirror investigation

Maintainer approved S91–S98 sequence 2026-12-04. S90 accepted at
7be749cb1d16df7d64dafe5da102d907637fec0c, permanent 47389010005,
snapshot/step0090 76dea82f399cd53cc9b9e7fcc55a1f636ffd7fcd, identical tree.
Issue #403 is a different case from S89 #369 (invalid tangent geometry).

## Actual source and independent geometry

CAD brainboxemb/2026-011-02.cad.solidcraft #411 / PR #412. Pinned
01073e4d51db7a4b5b043e7e50ad9fb2f2c0a6bb uses half stock and native
mirror; ac93d37062ecc71789eafcf481a9a3a2c9efd168 uses full direct contour.
File models/components/hub75_frame_coupler_edge_plain/forge/model.py.
Runs 47380224393 and 47380398839 reject Small→Large in Rounded stock:
k28,k29,k3,k4 would change orientation. Direct full 47380618238 passes.
Both Corner variants passed in the same failed catalog run.

Isolate stock without clip, loft, holes or guide-tip mirrors, retain
XZ offset=base_depth and negative extrusion=base+guide.
h=size/2; a=12.6265625+fit+wall; t=fit-1.395+wall;
b=-10.8852578125-fit-wall. Full stock analytic area
4*h*a+2*(h-a)*(t-b)+(1-pi/4)*(4*ri²-8*ro²).
Fit 0.25. Full volume and minimum straight tangent gap:

| Size/wall/base/guide | Volume mm³ | Gap mm | Inner radius mm |
| --- | ---: | ---: | ---: |
| 80/4/3/6 | 32006.50748974752 | 5.9902578125 | 10 |
| 60/2/2/4 | 13284.797617079941 | 0.25 | 8.8734375 |
| 100/6/4/10 | 72354.41828960725 | 9.9902578125 | 10 |

Bounds (-h,-base,-h) to (h,guide,h). Independent sampled boundary check
of tangent arcs found no self-intersections in each row, area error
<0.000009 mm² at 2048 samples per arc; diagnostic only, no native claim.

## Ordered investigation

1. Six public cases: half without mirror, native mirrored half, direct
   full; direct Medium→Large without Small; fresh Large→Small→Large;
   fresh Small→Large→Medium→Small. Actual Medium→Small→Large→Medium
   rows use identical parameter expressions. Assert all intended native
   fillets, mirrors, analytic geometry, saved reopen, radii and positivity.
   Preserve failure evidence, no xfail or weakened tolerance.
2. Raw replay of actual native stream without Forge engine, inspect
   constraints at each stage and before failing edit; distinguish mapping,
   solver path dependence, mirror/seam coupling and valid input.
3. Derive corrective change only from evidence. If native limitation,
   retain exact passing direct control and bounded regression of observed
   failure, document scope and consumer workaround, do not misclassify
   valid geometry as invalid or silently bypass solver guards.
4. Full acceptance/archive before S92. Actual catalog and reference
   qualification remains separate. No production Forge/CAD edits.

Test-track changes 0135–0140 independent; no parallel PR merged here.

## First native result and controlled differential cases

47390055330 reproduced exact Small→Large native orientation rejection on
half/no mirror, half/native mirror, fresh Small→Large, Large→Small→Large,
and raw native replay. Medium→Large without visiting Small and directly
authored full contour both passed. The five failures all target Large;
initial and last Small geometry are valid by analytic oracle. k3/k4
(curves 0/1 against arc 8) and k28/k29 (curves 5/6 against arc 13) are
native tangent constraints on the upper/lower outer rounded corners,
not mirror symmetry constraints. Native raw replay proves no live Forge
execution is necessary to reproduce the rejection; this does not by itself
prove the command construction is the only possible native representation.

Add differential tests: return via Medium before Large (same geometry),
cap inner radius at 8 across all rows (changes geometry, eliminates radius
numeric transition), and rotate the starting vertex of the same half contour
(changes native ordering only). Keep original failing tests strict until
cause/disposition established. No production change or consumer edit.

Differential run 47390686014: same half/mirror geometry passes when
Small→Medium→Large (no direct Small→Large jump). Cap 8 mm passes the
original direct jump with and without mirror, but increases the Small gap
and changes larger rows, so not an equivalent fix. Reordering the start
vertex still fails at the same physical outer corners (constraint IDs
renumbered). Add a cap 8.8734375 constant control retaining the exact Small
radius/gap and native multi-corner fillet tests grouping the two original
radius expressions, both group orders, on the unmirrored half. All original
geometry assertions remain; batch is diagnostic only and may alter native
radius equality/provenance, no public translator change yet.


## Disposition — parked 2026-12-04

Final differential run 47391228041 at f28deb56: same-Small cap 8.8734375
passed with and without mirror; both grouped native fillet orders failed.
Constant caps alter Medium/Large geometry and are not an equivalent fix.
Exact full contour and intermediate Medium remain passing paths. All nine
original/differential failing cases are retained on the diagnostic branch
and not merged into dev. No general fix established. PR #409 closed unmerged;
#403 remains open. Maintainer explicitly authorized proceeding without S91
acceptance because this is not a consumer blocker. No snapshot/step0091.
S92 starts from accepted S90. Resume after a relevant native solver update
or a concrete consumer blocker without the exact full-contour workaround.
