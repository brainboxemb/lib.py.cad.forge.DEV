# Change 0069 — Basic 3D primitives (S46 preparation)

Status: maintainer approved 2026-12-02, including the reviewed Cone and Torus contracts. S45 accepted; implementation authorized.

## Public modeling contracts

```python
Cone(*, d=None, r=None, h, top_d=None, top_r=None, axis=Axis.Z, anchor=Anchor.CENTER, name=None)
Torus(*, major, minor, anchor=Anchor.CENTER, name=None)
```

Cone: diameter at base, positive axial height, top diameter zero for a full cone or positive for a frustum; positive base diameter. The direction is an Axis, a nonzero Vector, or the existing principal-axis string compatibility form. Torus: major radius from the axis to the tube center, minor radius of the tube, 0 < minor < major. Native default Z axis; use rotate for another orientation, no new axis keyword. Both use the existing Shape API. Constructor anchor selects min/mid/max of the oriented bounds, not a new native coordinate convention.

## Design impact

SolidCraft 0.53 exposes native solid.cone and solid.torus with length expressions, explicit target binding and native history. Keep two typed primitive IRs and translators, no synthetic polygon or Boolean approximation. S45's symbolic placement arithmetic is the foundation.

For a cone with unit axis u, base radius R, top radius r, and height h, the support interval on coordinate i relative to the native base center is:

- s = hypot(other two components of u)
- min_i = min(-R*s, h*u_i - r*s)
- max_i = max(+R*s, h*u_i + r*s)

Compute native base from the selected datum in those intervals; use typed min/max and dimensionless coefficients rather than freezing initial extrema. Cone AABB midpoint need not equal axial midpoint for a diagonal frustum. The older production axial-only anchor calculation is not sufficient proof for this DEV contract. Torus bounds relative to its native center are ±(major+minor, major+minor, minor). Avoid duplicate anchor offset algorithms; preserve numeric center/frame inspection separately from native placement expressions.

Native names, Boolean operands and ordered transformations use existing command/result binding. Extend actual planar face selection only where uniquely observed; do not silently treat circular/curved construction datums as exact faces. Relative attachment coordinates and nonqualified topology remain explicitly limited. No new public reference API.

## Qualification plan

- YAML-first signatures and executable examples, strict public exports, typed neutral IR and native command dictionaries.
- Full cone: d=40, h=30; volume pi*20^2*30/3. Frustum: d=40, top_d=20, h=30; volume pi*30*(400+200+100)/3. Test inverted frustum separately. Independent axis X/Y/Z and diagonal support-bound cases, including signs and combined anchors, literal and symbolic dimensions.
- Torus: major=30, minor=5; outer diameter 70, inner diameter 50, height 10, volume 2*pi^2*30*25. Verify BOTTOM anchor, move/rotate and native Boolean target identity; no geometric tolerance relaxation.
- Save/reopen, edit d/h/top_d for positive frustum, major/minor for torus; preserve selected datum and original user parameters, no replay. Test extrema changes for a diagonal frustum. Changing topology from apex to positive top diameter is unqualified until observed. Record native command, bounds, volume, closed status, exact identity and parameter table.
- Compare production cone-boolean and native-torus models at pin 538faa7e999b5b40c111d1a7c105bbceb15c7ce5, but use DEV placement contracts and independently derived analytic expectations.
- Full active-step gate before merge; preserve S45 and earlier snapshots. Carry #179, #184, #205 follow-up reference limitations and the later Shell-dependent tube family forward.

## Approved round primitive size consistency (2026-12-02)

Maintainer approved radius/diameter alternatives in S46. Circle2D and Cylinder accept exactly one of `d` or `r`; Sphere accepts exactly one of legacy positional/keyword `radius`, `r` or `d`. Cone accepts exactly one base size (`d`/`r`) and at most one top size (`top_d`/`top_r`), omitted top is zero, mixed base/top conventions allowed. Existing Sphere(10) remains radius 10, never diameter. Keep Torus major/minor and corner radius vocabulary unchanged. Normalize in frontend only using typed symbolic arithmetic, preserve existing IR/backend contracts and all previous syntax. Reject conflicting/missing sizes and invalid booleans/dimensions. Add YAML-first examples, equivalence and validation tests, native radius/diameter edits after save/reopen, unchanged anchor and no proxy parameters. Preserve S45 and earlier snapshots; propagate accepted S46 changes into S47/S48 before their qualification.
