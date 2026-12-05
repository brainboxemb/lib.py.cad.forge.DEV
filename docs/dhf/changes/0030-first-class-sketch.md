# Change 0030 — S11 first-class Sketch

Issue #64. Scope and API category layout approved 2026-11-30.
Exact collection, plane and execution contracts approved 2026-11-30. Base: S10 dev 03dae5f5,
candidate qualification 46504290719 / 46504295781 passed; permanent
qualification 46505816904 passed.

## Public example

```python
from forge import Circle2D, Plane, Rectangle2D, Sketch

with Sketch(name="Plate", plane=Plane.XY) as sketch:
    Rectangle2D(60, 40)
    Circle2D(d=8).move(x=-20)
    Circle2D(d=8).move(x=20)

model = sketch
```

This produces one editable native Sketch, not a solid or a Boolean
tree. Three authored entities represent six native curves (four
rectangle sides and two circles). Closed loops and native regions
are distinct: the two circles inside the rectangle are not two
independent additive solids. Extrude and its region selection are
the next separate design; do not generate implicit extrusions.

## Bounded contract to review

- Sketch(name: str = "Sketch", plane: Plane = Plane.XY) owns ordered
  2D entity definitions. Plane is a public enum (XY, XZ, YZ).
  Use explicit documented right-handed frames: XY (+X,+Y,+Z),
  XZ (+X,-Z,+Y), YZ (+Y,+Z,+X), matching SolidCraft named planes.
  No native names or handles in frontend/IR. Name is a user label.
- Rectangle2D(length: float, width: float) and Circle2D(*, d: float)
  centered at local (0,0), finite positive dimensions in mm.
  Both support move(x: float = 0, y: float = 0) in sketch coordinates.
  No implicit 3D conversion, Boolean operators or profile selection.
- Context manager collects entities in declaration order. Proposed:
  a constructor registers exactly one entity with the active Sketch;
  move updates that same entity's position during authoring and returns
  its handle. This is intentionally a scoped builder, not the immutable
  3D Shape.move contract. Prevent double registration of a moved circle.
  The handle retains identity within the Sketch; freeze an immutable
  SketchIR on successful exit. Reject mutation outside the active owner,
  nested Sketch contexts, reuse of a finished context, and execution of
  incomplete/failed sketches; restore context even when a block raises.
  No process-global mutable active sketch: use a scoped ContextVar.
  Alternative for review: explicit sketch.add(...) and immutable 2D values;
  prefer the concise approved with syntax unless ownership proves unclear.
- First proof is standalone Sketch. A later concrete example may use
  Sketch(name="Holes").on(plate.top); its plane uses the datum's actual
  frame and outward normal, not the 3D solid mating convention. Retain
  authored references; don't add generic topology queries or claim
  persistent face attachments. Decide attached execution ownership
  separately after standalone proof.
- No separate public Placement, History, profile/region selector,
  constraint solver, pattern or mirror API in this slice.

## Architecture / impact

Frontend owns context and mutable authoring handles, IR owns immutable
SketchIR and Rectangle2DIR/Circle2DIR with local position and ordered
semantic identity (entity index within sketch). A rectangle remains one
authored entity even when lowered to four curves. No native point/curve
IDs in intent. Retain identity binding in backend execution only.
Extend ModelIR's one-root contract to ShapeIR or SketchIR and the loader
to accept Shape or a completed Sketch. Sketch is not a subclass of 3D
Shape; preserve existing Shape semantics. No new Engine orchestrator.
ExecutionResult should distinguish created sketches from created bodies;
a sketch-only result is valid with zero created bodies, without relaxing
the existing Boolean single-survivor restriction (#44).

SolidCraft 0.50.0 captured API supports sketch.create (plane/name),
sketch.rectangle.center (center/corner), sketch.circle.center
(center/diameter), sketch.finish (sketch ID/profile count), and
sketch.inspect (id/name/plane/curves/profiles). Use existing connector
and session. Validate actual observed sketch ID and entity results;
do not predict native IDs or funnel sketch responses through body
identity checks. Retain request/result trace. Verify name, plane,
one sketch, entity geometry and zero bodies; save and reopen the native
design. A visual preview alone is insufficient. Verify exact region
counts only against an independently specified and observed native
profile contract; no solver in Forge. Check context cleanup and invalid
input at unit level; independent IR and connector fixtures; actual
native evidence and full earlier-step regression.

## Public documentation layout (approved)

Physical peer directories under step0011/api/modeling/:
geometry/, primitives2d/, primitives3d/, sketch/, transformations/,
booleans/. Display names Geometry, Primitives 2D, Primitives 3D, Sketch,
Transformations, Booleans. Plane belongs in Geometry. 2D operations
have distinct owner-qualified bindings (e.g. primitives2d.move);
no ambiguity with Shape.move. Existing S1–S10 metadata and URLs remain
unchanged. No empty future categories.

Shared API validator currently assumes one Shape owner and Shape return
type. Extend it to explicitly validate multiple declared modeling
owners and return contracts from source, retaining legacy validation
for historical steps. Do not weaken missing/duplicate public binding
checks or hard-code Sketch exceptions. Verify Pages renderer reads
S11 categorized data from permanent evidence, including main renderer
compatibility.

## Production lessons and deferred work

Production issues #61, #267, #282, #561, #678, #698 are linked in #64.
Do not collapse Sketch, profile/region and Extrude into one primitive
specific compiler node. Preserve authored and observed feature identity
for later native sketch/feature patterns and mirrors. Never replace
associative native patterns with silent Python expansion. Separate
native constraints/dimensions, connected profiles, extrusion region
selection and positive/negative/symmetric/through-all extents. Native
timeline.group can organize consecutive features, but is a future
History grouping proof, not a single fused feature. General topology
queries remain deferred until a concrete authored-reference gap.

REQ-001/002/003/005/006/008/014/018/021/022/024/025/026/027: separate
sketch intent, native history and independently verified discovery.
REQ-012/013/016 remain deferred. Carry #44 forward.

## Approved refinement — OO translators (2026-11-30)

Before accepting S11, split the growing SolidCraft translation module.
The maintainer approved separate Shape/Sketch translators, specialized
2D/3D primitive translator objects, and ordinary lists of Command objects
for Sketch. Each primitive translator declares its IR type and implements
one typed translation. Explicit instance-local mappings select them;
no global plugin registry or generic mapping language. The Shape translator
retains the ordered Boolean/body-move algorithm and observed-result index
plan. Native Command owns binding of its own body inputs; no central
union of all concrete Command classes. Sketch entity commands own expected
curve cardinality. The backend still selects the root execution path and
validates native results; avoid a forwarding-only root translator class.
No API, IR, command ordering or wire fixture change. Preserve S1–S10.
Add unit proofs of specialized dispatch and list ordering, fail closed for
unsupported types, and document input/output/ownership of each translator.

## Approved refinement — independent 2D objects (2026-11-30)

The maintainer approved independent 2D authoring and explicit Boolean
expressions, in addition to the existing named Sketch context. Target:

```python
rectangle = Rectangle2D(60, 40)
circle = Circle2D(d=20)
profile = rectangle - circle
# S12: model = profile.extrude(40)
```

Also support union (+ or |) and intersection (&) as 2D set operations.
Do not confuse collecting sketch contours with material union: nested
contours have default hole semantics, whereas union with a contained
circle is the rectangle. Standalone 2D objects must be reusable values;
retain explicit Sketch context collection and local handle semantics.
Reject mixed 2D/3D operands. Retain the Boolean expression tree in neutral
IR rather than converting it into independent 3D extrusions or discarding
operands. S11 owns the 2D frontend/IR and explicit Sketch proof; S12 owns
extrusion and verification of actual selected material. Do not claim
arbitrary overlapping 2D CSG native support until region mapping is proven.
No coordinate-based public region selector in this slice.

Production comparison: main's frontend/profiles.py ProfileShape extends
Shape; register_profile returns it even outside a Sketch. Shape operators
construct BooleanShape, but Sketch.add accepts concrete ProfileShape or
ConnectedProfileShape, and _profile_ir_from_shape has no BooleanShape
case. Sketch.extrude accepts point picks and exact_regions; RegionIR can
hold boundary membership internally. This is partial authoring support,
not the proposed independent 2D Boolean-to-Extrude public contract.
SolidCraft sketch.cut is clipboard deletion and sketch.intersect creates
section curves, not planar Boolean operators. Native profile selection
must be qualified separately with authored/observed curve identities.

## Explicit enum contracts

S11 declares every enum member, scalar value and semantic description in
geometry YAML. Aliases explicitly name their canonical member. Source-only
validation checks member coverage and values; generated machine-readable
contracts and reference pages retain the descriptions. Historic steps use
their previous extraction behavior; new steps inherit explicit contracts.
