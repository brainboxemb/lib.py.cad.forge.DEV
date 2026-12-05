# Model authoring — for people and agents

**Current guide:** Step0096 (accepted). Use this guide with the matching qualified snapshot and generated API reference. The active package is installed from the repository root; the public import is `forge`. For an older snapshot, consult its own qualified guide and examples. S29–S48 automatically name public derived assignments; S49 and later use independent input declarations. Direct applied-source patterns require S58 or later.

## Structure of a Forge model file

1. Import the public Forge API for the selected snapshot.
2. Declare independent dimensions and fixed constants.
3. Calculate derived geometry using symbolic arithmetic or supported cadmath.
4. Construct shapes, sketches and features, then compose them.
5. Keep composing the same body variable. Forge automatically collects the final unconsumed geometry roots; a variable called `model` is not required. Use an explicit selected `model` only when intentionally choosing a root or a function/component entry point.

```python
from forge import Axis, Box, Cylinder, Sphere

size_mm = 50
sphere_radius_mm = size_mm / 1.5
bore_radius_mm = size_mm / 3

body = Sphere(r=sphere_radius_mm, name="CsgCube") & Box(
    size_mm, size_mm, size_mm
)
hole_x = Cylinder(r=bore_radius_mm, h=size_mm, axis=Axis.X)
hole_y = Cylinder(r=bore_radius_mm, h=size_mm, axis=Axis.Y)
hole_z = Cylinder(r=bore_radius_mm, h=size_mm, axis=Axis.Z)
body = body - (hole_x + hole_y + hole_z)
```

Only size_mm is published. The radius expressions are associative, not separately named inputs.

## Parameter and Python rules

| Form | Meaning |
| --- | --- |
| size_mm = 50 | Automatic input if reachable from geometry |
| radius_mm = size_mm / 2 | Symbolic derived expression, no new name |
| radius_mm = Parameter("radius_mm", size_mm / 2) | Explicit named dependent parameter |
| PITCH_MM = 100 | Fixed unit-bearing literal, not a native input |
| CLEARANCE = 2 | Ordinary fixed Python constant |
| _count = 3 | Ordinary internal Python variable |
| _radius = size_mm / 2 | Internal symbolic expression, still associative |
| _count = num(size_mm / 2) | Concrete Python snapshot; not associative at that use |

Use suffixes mm/cm/m/in/ft and deg/rad for explicit unit intent, count/ratio for unitless intent; unsuffixed parameters infer units from use. Geometry uses canonical mm and degrees. Do not call float/int or use symbolic values directly in Python control flow; num() is explicit and may make geometry non-associative. A public assignment of a plain numeric result (including num()) creates an independent input, so keep build-only results local/private. Native parameter changes do not rerun Python loops or branches; use qualified native patterns for variable instance counts.

## Function and component roots

```python
from forge import Box

def plate(width_mm=60, thickness_mm=10):
    depth_mm = width_mm / 2
    return Box(width_mm, depth_mm, thickness_mm)

model = plate()
```

A plain Python function explicitly selected by `model = plate(...)` has automatic argument binding, including defaults and overrides. Local functions, direct imports, aliases and qualified module calls share this contract. Forge primitives retain their own argument semantics. Helpers and local assignments are ordinary Python; passed expressions retain dependencies. Imported module assignments and programmatic construction outside the selected root require explicit Parameter for independent editable inputs. No special import syntax is needed. Plain fixed numbers in imported modules need no wrapper: a known length divided by a fixed number in a unitless count context treats the divisor as a canonical length, while division in a length context is scaling. Imported numbers have ordinary Python semantics (canonical mm/degrees in geometry); suffix-based conversion of noncanonical units only applies to declarations in the selected source. Explicit units and dimension conflicts remain checked.

```python
from forge import Box, component

@component
class Plate:
    def __init__(self, width_mm=60, thickness_mm=10):
        self.width_mm = width_mm
        self.thickness_mm = thickness_mm

    def build(self):
        return Box(self.width_mm, self.width_mm / 2, self.thickness_mm)

model = Plate()
```

Selected standalone component public numeric constructor inputs or class fields may publish, whether the factory is local or imported by name, alias or module qualification. Supported material/appearance chains preserve this binding. Nested defaults stay fixed unless explicitly published, while passed parent expressions remain linked. Do not invent automatic child publication.

## Before selecting API commands

Forge loads trusted Python source, parses and preprocesses eligible declarations, executes once to build frontend objects and a backend-neutral IR, resolves reachable parameters and units, then the Forge engine translates to backend commands and executes them. The backend owns native topology and command vocabulary. Author Forge calls, not raw SolidCraft JSON or guessed native IDs. Inspect the selected snapshot's API reference/cheatsheet for signatures, placement, supported operations and native evidence; do not infer support from a newer snapshot. Keep booleans explicit with parentheses; distinguish relative move from absolute at; use the qualified sketch/extrusion and reference contracts. Validate the generated model by compiling/loading, examining IR and parameter names, then running native geometry and save/reopen/edit checks where available. Do not claim qualification from schema or stub alone.

## Positioning and mechanical relationships

Choose the method by intent and by the object being positioned. In the
current pre-S97 API, alignment and attachment on Shapes are geometric
operations, not native mechanical joints.

| Operation | Shape | Component / Occurrence |
| --- | --- | --- |
| at / move / rotate | Position geometry; return a new Shape | Position the instance; return the same handle |
| align | Translate along a parallel datum normal, keep orientation | Not available |
| on | Place local bottom on a target datum | Not available |
| attach | Mate two reference frames geometrically | Not available |
| copy | Independent geometry copy | Linked occurrence |

A component may contain nested components; a separate public Assembly
contract and native occurrence joints are not yet qualified. The
[Step0097 positioning and assembly design](docs/design/s97-placement-and-assembly-contract.md)
records the proposed complete receiver/target matrix, nested assemblies,
and the proposed delivery split: joint-free nested assembly composition and
positioning first, then native mechanical joints. Existing geometric
Shape.attach and Shape Boolean operators remain unchanged. It is not a
description of current capabilities.

## Profiles versus material operations

A slot is a closed planar profile, not an automatic subtractive feature. To make a physical slot, use a sketch on an existing body and subtract the extrusion. A standalone positive extrusion is valid for a matching key or an independent Boolean tool, so it is not an error or warning. Through-all requires a target. Public slot examples use real cutouts; standalone extrusions are retained as analytic verification fixtures.

## Parametric mounting rail (S51)

The mounting rail uses a fixed start anchor, a single length_mm input and three native sketch patterns. Count expressions derive from the last complete opening, not from the number of complete repeat units. See the mounting_rail_m8 example. No Python loop creates hole copies.

## Native Hole primitives

Apply a placed Hole using +, not -. For example `body = body + Hole(r=4).on(body.top)`. The Hole family is target-dependent, not a standalone solid. Use d or r, not both; recesses also accept diameter or radius. Keep the placed Hole in a variable when you want to repeat it. Pass it directly to the body pattern after application; no named feature context is required. Cardinal face intent is resolved on the actual receiver by the backend; ambiguous or unsupported local frames fail explicitly. Use solid subtraction for cutting with a Cylinder or extruded tool.

## Repeat an applied operation, not a body

```python
from forge import Anchor, Box, Hole, half

length_mm = 100
width_mm = 60
thickness_mm = 10
hole_diameter_mm = 8
hole_spacing_x_mm = 70
hole_spacing_y_mm = 30

plate = Box(length_mm, width_mm, thickness_mm, anchor=Anchor.BOTTOM)
hole = Hole(d=hole_diameter_mm, through_all=True).on(
    plate.top,
    x=-half(hole_spacing_x_mm),
    y=-half(hole_spacing_y_mm),
)
plate = plate + hole
plate = plate.rectangular_pattern(
    hole,
    count=(2, 2),
    spacing=(hole_spacing_x_mm, hole_spacing_y_mm),
)
```

The original is included in the counts. Use the same exact placed Hole or previously
applied cut tool, not a newly created equal object. For a sketch cut, keep the
extrusion in a variable, subtract it, then pass that variable to the pattern.
Without a source argument, the pattern copies the entire body. A pattern must
resolve to exactly one applied cut of the receiver's current Hole/Boolean history.
References across other modifiers or copied bodies and multiple source groups
are not qualified by this step. The native backend owns the
actual feature identity. The optional feature() context is for explicit named
history; suppression/configuration and component export are separate
capabilities, not prerequisites for a pattern.


For a vent, author one rectangle in the exact receiver's face sketch, not a
grid of duplicate rectangles when a native history pattern is desired:

```python
from forge import Anchor, Box, Faces, Rectangle2D, Sketch

plate = Box(120, 80, 4, anchor=Anchor.BOTTOM + Anchor.LEFT + Anchor.FRONT)
with Sketch("Vent", plane=plate.face(Faces.TOP)) as sketch:
    Rectangle2D(6, 14).move(x=21, y=19)

vent_cut = sketch.extrude(through_all=True)
plate = plate - vent_cut
plate = plate.rectangular_pattern(vent_cut, count=(6, 3), spacing=(16, 22))
```

This is one source cut followed by one native pattern. The face sketch uses
the native attachment frame, not an automatically centered face origin.
For this corner-anchored, unrotated plate on SolidCraft, the top sketch uses
the XY origin at the plate corner. Use positive offsets from that origin;
do not subtract half the plate dimensions. Other face orientations and
backend frames must be verified independently. A sketch pattern is a
separate useful operation when repeating planar geometry is actually intended.


## Composite TOP references (S62)

Use the actual body after its preceding features, not a calculated stack of
heights. For example, the catalog Bolted Flange first applies the bolt pattern,
then attaches its hub and finally drills the central bore:

```python
from forge import Anchor, Axis, Cylinder, Hole, half

flange_diameter_mm = 100
flange_thickness_mm = 10

hub_diameter_mm = 44
hub_height_mm = 16

bore_diameter_mm = 24
bolt_diameter_mm = 9
bolt_circle_mm = 70
bolt_count = 6

flange = Cylinder(d=flange_diameter_mm, h=flange_thickness_mm, anchor=Anchor.BOTTOM)

bolt_hole = Hole(d=bolt_diameter_mm, through_all=True).on(
    flange.top, x=half(bolt_circle_mm)
)
flange = flange + bolt_hole
flange = flange.circular_pattern(bolt_hole, count=bolt_count, axis=Axis.Z)

flange = flange + Cylinder(d=hub_diameter_mm, h=hub_height_mm).on(flange.top)

flange = flange + Hole(d=bore_diameter_mm, through_all=True).on(flange.top)
```

The exact authored receiver snapshot is retained in neutral IR. The backend
selects the unique highest outward planar support along the inherited local
TOP direction from actual topology, and uses native associative history.
A literal height sum is not a substitute. `face(Faces.TOP)` remains the
explicit unique-normal selector and does not choose the highest match.
Distinct equally high faces are ambiguous. This step qualifies the bounded
Cartesian Box/Cylinder placement and joined-body TOP hole; arbitrary rotated
history, other composite datums and broader backend parity remain deferred.
Native parameter edits follow the selected persistent support; automatic
reselection when an edit reverses the order of competing surfaces is not
qualified.

## Create-time Enum choices (S63)

Standard Python Enum members can select a branch in component build(). They are ordinary Python values, not editable native parameters. Only numeric dimensions actually used by the selected feature are published. Changing the enum choice requires authoring a new model; native feature suppression and configuration tables are separate contracts.

```python
from enum import Enum

from forge import Box, Edges, component


class CornerType(Enum):
    SHARP = "sharp"
    FILLET = "fillet"
    CHAMFER = "chamfer"


@component
class CornerBracket:
    inner_corner_type = CornerType.FILLET
    inner_corner_size_mm = 4

    def build(self):
        body = Box(60, 40, 12)
        match self.inner_corner_type:
            case CornerType.FILLET:
                body = body.fillet(self.inner_corner_size_mm, edges=Edges.VERTICAL)
            case CornerType.CHAMFER:
                body = body.chamfer(self.inner_corner_size_mm, edges=Edges.VERTICAL)
            case CornerType.SHARP:
                pass
            case _:
                raise ValueError("Invalid inner corner type")
        return body


model = CornerBracket(inner_corner_type=CornerType.CHAMFER)
```

## Composed edge selections and directed segment endpoints (S65)

Use `Edges.at_start("segment")` or `Edges.at_end("segment")` for the solid extrusion edge generated by the corresponding authored vertex. In a closed contour, one segment's end is the next segment's start. `Edges.between(a, b)` remains available. Combine semantic selections with `+`, including named and current face/axis selectors. A single fillet or chamfer resolves all members against the same receiver and deduplicates native indices. Unknown, removed or ambiguous members fail, including rounded theoretical vertices. Fixed XYZ point lists retain their separate native pick contract, not composition. Mitcad support remains bounded to its existing slice.

## Standard sketch planes (S66)

| Plane | Right (+u) | Up (+v) | Positive extrusion |
| --- | --- | --- | --- |
| XY | +X | +Y | +Z |
| XZ | +X | +Z | -Y |
| YZ | +Y | +Z | +X |

Left and Down reverse the local directions. They never mean global 3D translations. A right-handed frame requires normal = u cross v. For example, on XZ this local path rises in world +Z:

```text
       +v / +Z
       ^
       |     +---+
       |     |   |
       +-----+---+--> +u / +X
```

Migration from S65 or earlier: for a geometry-preserving XZ conversion, negate local v (including arc through/end and profile-pick v coordinates), swap Up/Down, and negate signed extrusion or swap explicit positive/negative direction. For a signed interval (lo, hi), use (-hi, -lo). Direction.BOTH is unchanged. Do not negate world coordinates, or remap attached or reference sketch frames. XY/YZ remain unchanged. Review geometry and native saved-edit behavior; do not silently repin old models.

## Native tangent propagation (S67)

By default fillet and chamfer modify exactly the selected edges. Add `tangent_chain=True` to request native propagation along smooth continuations, e.g. around a pre-existing inside-corner fillet. This is separate from composing explicit selections with +. Sharp joins stop the tangent chain. Native feasibility depends on geometry; Mitcad does not yet support the opt-in. Production Forge relied on the native default true, so opt in when migrating that behavior.

## Named operations (S68)

Fillet and chamfer accept an optional `name=` for the operation, not the body. `Edges.from_operation("outer_corner", faces=(Faces.FRONT, Faces.BACK))` selects current boundaries of exact generated faces adjoining either specified cardinal face. Omit faces to select all generated-face boundaries. Compose with +. Labels are exact and unique in the receiver history; no new meaning for Feature or feature patterns. The SolidCraft adapter captures exact generated face names only when referenced, and resolves current edge indices on demand. Missing/renamed/split lineage is rejected conservatively. General vertex identity, cut-generated topology, copy/join and Mitcad named operations are not qualified.

Step0073: same-owner through-all subtraction may use a Box-derived top/bottom datum. Preserve the datum's local origin and axes; do not silently substitute a Face with a different frame. Other owner histories and unsupported moved literal support require an explicit Face or a separately qualified contract.

Step0074: fixed-direction straight native slots may move by symbolic X/Y offsets. Native mirror handles contain only the reflected copies, while repeating pattern handles include the seed and generated instances. This avoids duplicate regions in mirror-of-mirror chains.

Step0075: `Edges.between` also accepts an earlier named modifier and an original profile segment, or two named modifiers. The backend intersects their exact observed current face lineages. Existing two-profile shared-vertex semantics remain unchanged; stale, colliding or nonadjacent provenance fails explicitly.

## Tube family (S77)

`Tube(d=40, wall=2, h=30)` uses an exact cylinder and native shell with both axial ends open. `RectTube(80, 50, 2, 30)` uses an exact box and native shell. `OvalTube(60, 40, 2, 30)` uses a true ellipse, extrusion and constant inward shell; it is not an approximation with two scaled ellipses. Use `Tube` for equal axes. All three retain the approved outer-bounds anchor convention; use the qualified examples for parameter-edit evidence. S82 temporarily holds the expensive native Tube-family and true-offset ellipse Shell performance cases outside the routine gate; do not describe them as passed on the current revision.

## Reusable drilling compositions (#333)

Compose placed native holes using `+`, then copy, rotate and position the
complete intent before adding it to a receiver. The first entry is the pivot.
Each native hole retains its type, symbolic dimensions and authored order.

```python
from forge import Box, Hole, Vector

seat = Hole(d=6, direction=Vector(0, 0, -1)).at(0, 0, 0) + Hole(
    d=6, direction=Vector(0, 0, -1)
).at(10, 0, 0)
model = Box(60, 40, 10, name="Plate") + seat.copy().at(0, -5, 5).rotate(z=90).move(x=5)
```

A group is not an independent body or a single named feature-pattern source.
Exact face-bound groups and symbolic rotation angles remain outside this slice.

## Historical and current cardinal datums (S82)

A cardinal Reference such as `base.front` is authored against that exact
immutable body intent. An explicit `face(Faces.FRONT)` requests a unique
native planar face and can fail when several parallel faces exist. Do not
substitute one for the other. The XZ base can retain its original front and
back even after later material changes:

```python
from forge import Circle2D, Direction, Plane, Rectangle2D, Sketch

depth_mm = 10
with Sketch("Base", plane=Plane.XZ) as sketch:
    Rectangle2D(60, 40)
base = sketch.extrude(depth_mm)
with Sketch("Guide", plane=base.back) as sketch:
    Rectangle2D(20, 10)
body = base + sketch.extrude(3)
with Sketch("Marks", plane=base.front) as sketch:
    Circle2D(d=4).move(x=15)
body = body - sketch.extrude(2, dir=Direction.NEGATIVE)
```

On this XZ base the front is at Y=-depth_mm and the back at Y=0.
The marks cut the current material receiver, not a recreated base body.
XY and YZ normal-axis caps follow their authored signed extrusion extents.
Exact side supports are available for single unpatterned rectangle,
rounded rectangle and circle profiles. Literal rigid rotation carries the
authored frame. For bounded extrusion-derived unions with matching support
normals, a current-body datum uses the exact symbolic outer support of both
operands and can switch supports after a saved edit. This differs from
a historical owner datum and the S62 observed highest-face path.

General contour-side extrema, arbitrary cut/intersection extrema, symbolic
angular bases and unsupported attached/rotated combinations must fail
rather than invent a frozen numeric support. The HUB75 Center Coupler is
qualified using historical XZ cap datums and native saved size edits;
native configuration tables remain a separate capability.

## Native plastic features (S88)

Apply `Boss`, `Lip`, `Rest` or `SnapFit` using `body + feature.at(x, y, z)`.
Absolute placement is literal owner XYZ, and feature dimensions may be
symbolic. The inner-bottom Boss placement uses the exact shell
face and literal owner XY coordinates, not arbitrary local sketch offsets:

```python
from forge import BOTTOM, Boss, Box, Faces

wall_mm = 2
boss_height_mm = 4
tray = Box(95, 66, 24, anchor=BOTTOM).shell(wall_mm, open=Faces.TOP)
tray = tray + Boss(d=6, h=boss_height_mm, hole_d=2.5).on(
    tray.face(Faces.INNER_BOTTOM), x=-39, y=-24.5
)
```

Each successive Boss binds the current receiver. Other face-relative plastic
operations and symbolic placement coordinates are not supported by this slice.

## Native configurations and feature suppression (S90)

Configure the final authored root, after its geometry has been defined:

```python
from forge import BOTTOM, Box, Cylinder, Parameter, feature

size_mm = Parameter("size_mm", 80)
installed = Parameter("installed", 0, unit="")
body = Box(size_mm, 20, 4 + installed * 2, anchor=BOTTOM, name="Plate")
cutter = Cylinder(d=5, h=20)
with feature("panel_pin") as pin:
    body = body - cutter
body.configure(
    active="Medium",
    columns=(size_mm, installed, pin),
    rows={
        "Small": (60, 0, True),
        "Medium": (80, 0, True),
        "Large": (100, 0, False),
    },
    drives={"Installed": (installed, 1)},
)
```

Columns refer to the exact editable parameter or named history feature.
Numeric cells use the parameter's declared display unit; native expression
strings are also accepted subject to native validation. True in a feature
column means suppressed; False means enabled. A drive starts disabled and
overrides one parameter when enabled; activation applies the selected row
and the current drive state, without rerunning the Python model.
Use `with feature("panel_pin", suppressed=True):` for one initially
suppressed cut without a table.

For reusable components configure the completed document root, not the
component build() method. A completed component or occurrence supports
`feature("panel_pin")`; use `model.child("Right").feature("panel_pin")`
for a selected child. Linked occurrences share their definition's feature
history; independent suppression requires independent definitions.
Native timeline joins, multi-operation feature groups, MitCAD configuration,
and GUI automation are outside this scope. Check the matching qualification before consuming this revision.

## Check the selected revision

- `snapshot/step0083` and later contain the installable library at their root.
  Keep older commit-based subdirectory pins if maintaining an older consumer.
- Read the matching generated API, authoring examples and qualification
  evidence. The source-only path and simulated connector do not demonstrate
  native CAD geometry.
- Check actual saved parameters, geometry and persistence against independent
  expectations for a new model. A successful command alone is not validation.
