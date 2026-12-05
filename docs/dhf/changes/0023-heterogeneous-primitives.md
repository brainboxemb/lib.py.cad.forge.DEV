# Change 0023 — Heterogeneous primitive geometry (S7)

Status: APPROVED, 2026-11-30, issue #48. Maintainer approved Axis and
Vector(x, y, z) with arbitrary cylinder directions; no angle constructors. This is UC4 from
[modeling-next-use-cases.md](../design/modeling-next-use-cases.md).
S6 permanent dev qualification 46448170837 passed.
Preserve all earlier snapshots. No new architecture layer.

## Public API

Proposed centered primitives, following the production Forge constructor
names and default origin:

~~~python
from forge import Axis, Box, Cylinder, Sphere, Vector

cylinder = Cylinder(d=10, h=20)
horizontal = Cylinder(d=10, h=20, axis=Axis.X)
diagonal = Cylinder(d=10, h=20, axis=Vector(1, 1, 0))
sphere = Sphere(10)

model = Box(60, 40, 10) - cylinder
~~~

Cylinder accepts keyword-only d (diameter in mm), h (axial height
in mm), axis (Axis.X/Y/Z or Vector, default Z). Sphere accepts radius in mm,
not diameter. Axis and Vector are auxiliary value types, not shape constructors.
Both are centered in all three axes. Explicit anchors, angle-based vector constructors, rotation, taper and
rounding remain outside S7. The old Box signature
and every existing Shape operation remain unchanged.

Source inspection: production Forge main frontend/primitives.py defines
Cylinder(*, d, h, axis=Axis.Z, anchor=Anchor.CENTER) and
Sphere(radius, *, anchor=Anchor.CENTER). S7 deliberately implements
a subset, not the complete production contract.

## Frontend and IR

~~~python
class Axis(str, Enum):
    X = "X"
    Y = "Y"
    Z = "Z"

@dataclass(frozen=True)
class Vector:
    x: float
    y: float
    z: float

@dataclass(frozen=True)
class CylinderIR:
    diameter: float
    height: float
    axis: Axis | Vector = Axis.Z

@dataclass(frozen=True)
class SphereIR:
    radius: float

class Cylinder(Shape):
    def __init__(self, *, d: float, h: float, axis: Axis | Vector = Axis.Z):
        super().__init__(ShapeIR(CylinderIR(d, h, axis)))

class Sphere(Shape):
    def __init__(self, radius: float):
        super().__init__(ShapeIR(SphereIR(radius)))
~~~

Pseudocode omits validation and serialization for brevity. Axis and Vector
live in a shared backend-neutral geometry package. Vector preserves its
finite Cartesian components and magnitude. Zero vectors are valid values,
but cannot be cylinder axes. Normalize only when a direction is needed;
use robust scaling for very large or small nonzero vectors. Accept the old
uppercase string axis tokens X/Y/Z as well. Serialize axes as uppercase
strings or authored XYZ lists. IR validates positive finite dimensions (reject bool)
and valid axes, even for direct IR construction. Share only proven
repeated validation if useful; do not introduce a general GeometryIR
base, registry or generated code. Extend the existing ShapeIR geometry
union; common placement and BooleanIR stay as in S6.

For the cut above:

~~~yaml
type: model
objects:
  - position: [0, 0, 0]
    geometry:
      type: boolean
      operation: cut
      left:
        position: [0, 0, 0]
        geometry: {type: box, length: 60, width: 40, height: 10}
      right:
        position: [0, 0, 0]
        geometry: {type: cylinder, diameter: 10, height: 20, axis: Z}
~~~

## Native lowering

Keep the existing ordered plan and observed identity binding. A primitive
may be a BoxIR, CylinderIR or SphereIR; a BooleanIR still follows the
existing recursion. A small explicit primitive dispatch constructs its
typed native command, shared by new/join/cut/intersect. Avoid copying
Boolean traversal for each primitive. A composite tool is still lowered
independently when needed. Forge, Session and Connector require no
primitive-specific behavior.

SolidCraft 0.50.0 describes solid.cylinder (diameter/height, base, axis)
and solid.sphere (radius, center), both with operation and targets.
Sources: tool.cad.reference/reference/solidcraft/versions/0.50.0/describe/
solid.cylinder.json and solid.sphere.json. These are command schemas,
not runtime qualification.

Cylinder base is world center minus half the height along the selected
unit direction. For a Vector, pass the normalized direction to SolidCraft;
retain the original components in IR. Sphere center is the accumulated position. For the example cut:

~~~text
solid.box(length=60, width=40, height=10,
          corner=[-30,-20,-5], operation=new, body_name=Box)
=> observe target identity

solid.cylinder(diameter=10, height=20, axis=Z,
               base=[0,0,-10], operation=cut, targets=[observed target])
=> observe surviving result
~~~

The native body name request is not a prediction of the returned identity.
Temporary command names may be allocated deterministically, as in S6.
Keep the single-result limitation explicit, not a universal Shape
invariant (issue #44).

## Concrete acceptance cases

All dimensions and positions below are millimeters. Analytic volumes
are independent expected values, not captured from the backend.

| Example | Model | Expected volume (mm³) | Bounds min -> max |
| --- | --- | --- | --- |
| Cylinder Z | Cylinder(d=10,h=20) | 500π | (-5,-5,-10) -> (5,5,10) |
| Cylinder X | Cylinder(d=10,h=20,axis=Axis.X) | 500π | (-10,-5,-5) -> (10,5,5) |
| Cylinder Y | Cylinder(d=10,h=20,axis=Axis.Y) | 500π | (-5,-10,-5) -> (5,10,5) |
| Cylinder diagonal | Cylinder(d=10,h=20,axis=Vector(1,1,0)) | 500π | ±(15/√2,15/√2,5) |
| Cylinder scaled axis | axis=Vector(2,2,0), same dimensions | 500π | same as diagonal |
| Cylinder arbitrary | axis=Vector(1,2,3), same dimensions | 500π | ±(10 abs(uᵢ)+5√(1-uᵢ²)), u=(1,2,3)/√14 |
| Cylinder negative | axis=Vector(0,0,-1), same dimensions | 500π | (-5,-5,-10) -> (5,5,10) |
| Sphere | Sphere(10) | 4000π/3 | (-10,-10,-10) -> (10,10,10) |
| Moved sphere | Sphere(10).move(x=3,y=-2,z=6) | 4000π/3 | (-7,-12,-4) -> (13,8,16) |
| Round through-hole | Box(60,40,10) - Cylinder(d=10,h=20) | 24000 - 250π | (-30,-20,-5) -> (30,20,5) |
| Round boss | Box(60,40,10) + Cylinder(d=10,h=20).move(z=10) | 24000 + 375π | (-30,-20,-5) -> (30,20,20) |
| Mixed intersection | Cylinder(d=30,h=10) & Sphere(10) | 2750π/3 | (-10,-10,-5) -> (10,10,5) |

The boss overlaps the plate by 5 mm; no reliance on tangency.
The mixed intersection is the central spherical slab from z=-5 to +5.

Prove all cases through the real public model.py, expected IR fixture,
scripted connector fixture, actual native commands and native geometry.
Check one closed body and observed result identity, analytic volume,
bounds, screenshot and session log. Investigate actual curved-solid
measurement precision before choosing a justified tolerance; keep
existing box regression tolerances. Test invalid dimensions/axis and
immutable placement/composition. Replace the unsupported Sphere example
in S7 with Cone or another actually unavailable primitive; keep earlier
steps unchanged. The public API reference should expose Axis and Vector as
auxiliary types, not Shape constructors; validate the real signatures and
examples. Do not create a general type metadata system.

## Impact and deferred review

REQ-001/002/010/011/024/025/027: heterogeneous geometry through the same
typed path and connector substitution; no new execution subsystem.
Carry S6-L01/#44 and S6-L03 (placement versus history) forward into S7's
design log. S6-L02's Box-only constraint is resolved only on successful
S7 qualification. Anchors are the next proposed conceptual case; faces
and Components remain separate reviews. Reconsider code generation or
declarative mappings only when repetition is demonstrated across a
larger primitive catalog. Implementation authorized within this scope; angle-based direction and
rotation API remain separate design questions.

## Compatibility with production Forge

Source baseline: brainboxemb/lib.py.solidcraft.forge main at
b115b13ae7164dcbda48ee6910bd019b5c330fa3, frontend/primitives.py,
frontend/selectors.py and public __init__.py.

| Contract | S7 vs production | Status |
| --- | --- | --- |
| Cylinder(d=, h=), Sphere(radius), centered default | Same usage and geometry | Preserve |
| Axis.X/Y/Z and uppercase string axis | Same values and meanings | Preserve |
| Cylinder axis=Vector(x,y,z) | New public Vector and arbitrary primitive direction; old Cylinder only accepts principal axes | Extension |
| Cylinder/Sphere/Box anchor= | Old Forge supports it; S7 does not | Deferred compatibility gap, anchor review |
| Box(thickness=...) | Old keyword is thickness, DEV uses height since S1 | Existing signature incompatibility, not introduced in S7; review before migration |
| AxisLine, patterns, revolve, transform, occurrence rotation | Old APIs exist; DEV does not yet expose them | Deferred, not removed from production |
| Vector angle constructors, rotate, Euler angles | Not selected | Deferred until actual use case |

Do not claim full source compatibility. Package name differs (forge vs
scpf), and production remains untouched. S7 preserves S6's accepted
public contracts and extends them. Record the comparison in each new
snapshot's design log, distinguishing additions, preserved contracts,
deferred gaps and actual breaking changes.

## Approved S7-only union history correction (2026-11-30)

The maintainer approved preserving native union grouping in S7 only.
Earlier snapshots and production Forge remain unchanged. Compare the same
three stacked boxes, 30 x 30 x 5, 20 x 20 x 8, 10 x 10 x 5 at Z=0, 6.5, 13.
Left-associated union uses NEW A, JOIN B, JOIN C. Right-associated union
uses NEW B, JOIN C, JOIN A, with the overall X=2 placement accumulated
in each command. A completed right subtree may be the native target of
union; never flatten a composite operand into another target. Two
composite operands use independent results and a native combine. Cut
and intersection keep their authored operand order. This changes native
history/target identity relative to S6, not the public signature or IR.
Both examples must measure 8200 mm3 and have one closed body. The moved
example bounds are (-13,-15,-2.5) to (17,15,15.5). Verify independent IR,
scripted connector, native command sequence and actual geometry. Existing
single-result limitation and tolerances remain in force.
