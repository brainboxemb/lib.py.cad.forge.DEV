# Shape, IR and backend — three use cases

Status: APPROVED design direction — maintainer approval 2026-11-30, issue #33.
This document is design pseudocode, not implemented API or runtime evidence.
Baseline: qualified dev f13926b. The use-case numbers below are design
increments, not a renumbering of the existing step0001–step0004 snapshots.

## 1. Scope and responsibilities

Start with the three concrete modeling cases and no assembly, configuration,
feature-history or topology framework. Build each case through the entire
chain before expanding the design.

~~~text
Public modeling contract (api/modeling/)
                 |
             Python API
                 |
       Frontend Shape object
                 |
          Shape.to_ir()
                 |
        Neutral geometry IR
                 |
            Forge Engine
                 |
           Backend adapter
                 |
              CAD runtime
~~~

The API contract describes public syntax and meaning. The frontend gives
the user a programmable Shape with common geometric operations. The IR
describes the intended geometry, relationships and placement, independent
of native commands. Forge manages execution. The adapter chooses actual
commands and consumes returned identities. The public API specification
is not a runtime dependency.

Keep one representation of model intent. Do not construct a second
parallel frontend tree and then copy it into IR. In this proposal a Shape
holds an immutable ShapeIR value; methods return new Shapes and to_ir()
returns that value. Constructing the value during a frontend call does
not execute a backend. The existing engine may wrap the root into its
internal ModelIR envelope at the boundary; no public Model object.

## 2. Use case 1 — one Shape

### Modeling code

~~~python
from forge import Box

model = Box(10, 10, 5)
~~~

### Minimal frontend and IR pseudocode

~~~python
# IR: neutral data, not a backend command
@dataclass(frozen=True)
class BoxIR:
    length: float
    width: float
    height: float

@dataclass(frozen=True)
class ShapeIR:
    geometry: BoxIR

# Frontend: one common object with modeling methods
class Shape:
    def __init__(self, intent: ShapeIR):
        self._intent = intent

    def to_ir(self) -> ShapeIR:
        return self._intent

class Box(Shape):
    def __init__(self, length, width, height):
        super().__init__(ShapeIR(BoxIR(length, width, height)))
~~~

Pseudocode omits validation already required for positive finite dimensions.
Box can remain the existing frontend constructor/class; a factory is an
alternative, not a reason to change the public API.

### IR example

~~~yaml
geometry:
  type: box
  length: 10
  width: 10
  height: 5
~~~

### Backend translation

~~~text
execute(shape_ir):
    assert shape_ir.geometry is BoxIR
    corner = (-length/2, -width/2, -height/2)
    return native_create_box(dimensions, corner)
~~~

The native adapter receives the neutral definition, not the frontend object.
The actual SolidCraft command is selected in the adapter; native identity
comes from its response. The expected closed body has bounds
[-5,-5,-2.5] to [5,5,2.5] and volume 500 mm³. The scripted connector verifies backend and protocol behavior,
not geometry.

## 3. Use case 2 — one placed Shape

### Modeling code

~~~python
from forge import Box

original = Box(10, 10, 5)
model = original.move(x=3, y=-2, z=6.5)
~~~

### Extend the existing types, not the hierarchy

~~~python
@dataclass(frozen=True)
class ShapeIR:
    geometry: BoxIR
    position: tuple[float, float, float] = (0, 0, 0)

class Shape:
    # Same constructor and to_ir as use case 1

    def move(self, x=0, y=0, z=0):
        delta = (x, y, z)
        position = add_vectors(self._intent.position, delta)
        return Shape(replace(self._intent, position=position))
~~~

Here position is a property of any Shape, rather than a new subclass for
each geometry or transformation. add_vectors is pseudocode for three
coordinate additions, not a proposed helper framework. Relative offsets
must be finite. Moving the original never mutates it. Repeated geometric
moves accumulate in the local coordinate system; do not treat these as
explicit authored native history features.

### IR example

~~~yaml
geometry:
  type: box
  length: 10
  width: 10
  height: 5
position: [3, -2, 6.5]
~~~

### Backend translation

~~~text
execute(shape_ir):
    center = shape_ir.position
    corner = center - half_dimensions
    return native_create_box(dimensions, corner)
~~~

A backend that requires a separate move may instead create at the origin
and move the observed native body. Both realizations must produce bounds
[-2,-7,4] to [8,3,9], one closed body, volume 500 mm³. This is placement,
not a promise to produce a separate Move history feature.

Test zero, negative and fractional offsets, repeated moves, and an
unchanged original. Verify the same neutral IR independently of backend.
No RotationIR, TranslationShape, PlacementManager or anchor API is needed
for this use case. Absolute at() and anchors are separate later API reviews.

## 4. Use case 3 — two related Shapes, joined geometry

### Modeling code

~~~python
from forge import Box

lower = Box(10, 10, 5)
upper = Box(20, 20, 8).move(z=6.5)
model = lower | upper
~~~

Existing production Forge and the accepted DEV API define + and | as
Boolean union, not a group of independent bodies. Preserve that meaning.

### Minimal IR extension

~~~python
@dataclass(frozen=True)
class BooleanIR:
    operation: Literal["union"]
    left: ShapeIR
    right: ShapeIR

@dataclass(frozen=True)
class ShapeIR:
    geometry: BoxIR | BooleanIR
    position: tuple[float, float, float] = (0, 0, 0)

class Shape:
    # Same constructor, to_ir and move as use case 2

    def __add__(self, other):
        return Shape(ShapeIR(BooleanIR(
            "union", self.to_ir(), other.to_ir()
        )))

    def __or__(self, other):
        return self + other
~~~

Forward type references are implicit in this pseudocode. The spelling
union versus existing join in serialized IR is not yet a migration
decision; the example uses the geometric term union consistently.
No generic GeometryIR base class is necessary for only two payload types.
The same Shape can be moved before or after a union. The root holds both
operand definitions with their positions. The expression retains
relationship, nesting and operand order without a central mutable registry.

### IR example

~~~yaml
geometry:
  type: boolean
  operation: union
  left:
    geometry:
      type: box
      length: 10
      width: 10
      height: 5
    position: [0, 0, 0]
  right:
    geometry:
      type: box
      length: 20
      width: 20
      height: 8
    position: [0, 0, 6.5]
position: [0, 0, 0]
~~~

### Backend translation

~~~text
execute(shape, parent_position = (0, 0, 0)):
    position = parent_position + shape.position
    if shape.geometry is BoxIR:
        return native_create_box(dimensions, position - half_dimensions)
    if shape.geometry is BooleanIR:
        left = execute(shape.geometry.left, position)
        right = execute(shape.geometry.right, position)
        return native_union(left, right)
    report unsupported geometry
~~~

This is a neutral lowering algorithm, not proposed SolidCraft command
names. Each operand execution returns actual backend identity. Pass
these identities to the union and return the observed result. Do not
predict body names or retain native handles in ShapeIR. Both operands
belong to the same execution context. For this simple value-based CSG
case, reusing a Shape value as an operand means independent geometry
materialization; sharing a native mutable body or caching it implicitly
would change semantics. Explicit feature reuse is a later case.

The resulting body must be closed, have bounds [-10,-10,-2.5] to
[10,10,10.5] and volume 3700 mm³. The lower top and upper bottom touch
at Z=2.5. Also qualify an overlapping, non-contained pair to avoid
testing only a kernel's contact behavior. Test a translated union and
nested union to verify the parent position is applied exactly once.
Report failures instead of silently returning two unjoined bodies.

### UC3 extension — three boxes and nested composition

~~~python
a = Box(30, 30, 5)
b = Box(20, 20, 8).move(z=6.5)
c = Box(10, 10, 5).move(z=13)

model = a + b + c
~~~

Python evaluates addition left to right: `(a + b) + c`.
Every addition returns a Shape whose geometry is a BooleanIR.
The complete model therefore contains one root Composite Shape,
two Boolean operations and three primitive Shapes:

~~~text
ShapeIR (position = 0)
  geometry: BooleanIR(union)
    left: ShapeIR (position = 0)
      geometry: BooleanIR(union)
        left: ShapeIR (position = 0)
          geometry: BoxIR(30, 30, 5)
        right: ShapeIR (position = 0, 0, 6.5)
          geometry: BoxIR(20, 20, 8)
    right: ShapeIR (position = 0, 0, 13)
      geometry: BoxIR(10, 10, 5)
~~~

The primitive/composite distinction is explicit in the geometry payload
type. No additional CompositeShape frontend class or generic GeometryIR
base is required to express it. The nested left-hand result is the target
of the next union. Do not flatten the authored Boolean tree into an
unordered list of boxes, or infer a new Component from each addition.

A generic adapter can realize the left subtree, then the right operand,
then join the returned bodies. A backend with native additive primitives
can create the first body and add each subsequent primitive directly to
that body. Both must honor placement and the dependency tree. An example
lowering for the latter is:

~~~text
owner = existing model execution component context
body = create_box(owner, a.dimensions, a.position)
body = add_box(owner, body, b.dimensions, b.position)
body = add_box(owner, body, c.dimensions, c.position)
return body
~~~

The names are pseudocode; use actual returned body identity or verified
identity-preserving response semantics at every step. All operations
belong to the same component context. If the selected backend needs
explicit activation/creation of a native owner, the adapter must
establish it before the first operation. This is not a new public
Component API or ComponentIR for these three cases.

Expected geometry: one closed body, volume 8200 mm³, bounds
[-15,-15,-2.5] to [15,15,15.5]. Both contact planes are exact.
Change 0021 widens the base for a clear three-tier preview; the original
4200 mm³ overhanging geometry remains covered by moved_join.
Also test an overlapping variant to avoid depending exclusively on
face-contact behavior. A translated composite must translate all
children once. Test mixed nesting when further operations are added;
do not generalize associative union rewriting to difference.

### Comparison with production Forge (source inspection)

Reference revision: production main `b115b13ae7164dcbda48ee6910bd019b5c330fa3`.
This is a source-level walkthrough, not a new runtime qualification.

1. [frontend/shape.py:310](https://github.com/brainboxemb/lib.py.solidcraft.forge/blob/b115b13ae7164dcbda48ee6910bd019b5c330fa3/cadlib/src/scpf/frontend/shape.py#L310-L319):
   `Shape.__add__` delegates to `_boolean_shape(..., "join", "+")`.
   [frontend/operations.py:10](https://github.com/brainboxemb/lib.py.solidcraft.forge/blob/b115b13ae7164dcbda48ee6910bd019b5c330fa3/cadlib/src/scpf/frontend/operations.py#L10-L24)
   defines BooleanShape with operation, target and tool; it also
   retains legacy kind/data via TypedShape.
   [The helper](https://github.com/brainboxemb/lib.py.solidcraft.forge/blob/b115b13ae7164dcbda48ee6910bd019b5c330fa3/cadlib/src/scpf/frontend/operations.py#L55-L77) validates the
   operand and constructs that node. Each addition nests another node.
2. [frontend/shape.py:356](https://github.com/brainboxemb/lib.py.solidcraft.forge/blob/b115b13ae7164dcbda48ee6910bd019b5c330fa3/cadlib/src/scpf/frontend/shape.py#L356-L363)
   delegates move to placement.
   [frontend/placement.py:141](https://github.com/brainboxemb/lib.py.solidcraft.forge/blob/b115b13ae7164dcbda48ee6910bd019b5c330fa3/cadlib/src/scpf/frontend/placement.py#L141-L163)
   constructs TranslationShape(source, offset).
3. [ir/normalize.py:16](https://github.com/brainboxemb/lib.py.solidcraft.forge/blob/b115b13ae7164dcbda48ee6910bd019b5c330fa3/cadlib/src/scpf/ir/normalize.py#L16-L32) creates
   ModelIR with a normalized root.
   [ir/normalizers/body.py:32](https://github.com/brainboxemb/lib.py.solidcraft.forge/blob/b115b13ae7164dcbda48ee6910bd019b5c330fa3/cadlib/src/scpf/ir/normalizers/body.py#L32-L55)
   combines nested translations; the
   [Boolean branch](https://github.com/brainboxemb/lib.py.solidcraft.forge/blob/b115b13ae7164dcbda48ee6910bd019b5c330fa3/cadlib/src/scpf/ir/normalizers/body.py#L96-L160) recursively
   normalizes target and tool and produces BooleanIR for typed bodies.
   The same branch also recognizes specialized attached features and
   has a LegacyShapeIR fallback. [ir/body.py:61](https://github.com/brainboxemb/lib.py.solidcraft.forge/blob/b115b13ae7164dcbda48ee6910bd019b5c330fa3/cadlib/src/scpf/ir/body.py#L61-L78)
   defines the typed recursive Boolean relationship.
4. [backends/solidcraft/operations.py:310](https://github.com/brainboxemb/lib.py.solidcraft.forge/blob/b115b13ae7164dcbda48ee6910bd019b5c330fa3/cadlib/src/scpf/backends/solidcraft/operations.py#L310-L333)
   first lowers the target recursively, then applies the tool to the
   same logical body name. [Tool lowering](https://github.com/brainboxemb/lib.py.solidcraft.forge/blob/b115b13ae7164dcbda48ee6910bd019b5c330fa3/cadlib/src/scpf/backends/solidcraft/operations.py#L247-L307)
   supports placed primitives directly and recursively handles certain
   union tools. [Translation lowering](https://github.com/brainboxemb/lib.py.solidcraft.forge/blob/b115b13ae7164dcbda48ee6910bd019b5c330fa3/cadlib/src/scpf/backends/solidcraft/operations.py#L202-L231)
   pushes relative offsets into primitive placement through a CSG tree.
5. [backends/solidcraft/primitives.py:130](https://github.com/brainboxemb/lib.py.solidcraft.forge/blob/b115b13ae7164dcbda48ee6910bd019b5c330fa3/cadlib/src/scpf/backends/solidcraft/primitives.py#L130-L183)
   emits `solid.box` with dimensions and center/corner.
   A new primitive uses `operation: "new"` and `body_name`;
   a Boolean primitive uses `operation: "join"` and `targets: [name]`.
   Consequently the direct primitive CSG path for a + b + c is
   conceptually three solid.box calls: new, join, join. The source
   lowering uses a common logical body name; DEV must independently
   prove native result identity handling instead of assuming a name.

Production already implements the essential recursive composition and
native additive-primitive strategy. Preserve those semantics, not its
entire implementation. Its parallel frontend/IR trees, compatibility
kind/data, normalization recognition and legacy fallback are additional
complexity beyond these three cases. The DEV design proposes a single
immutable intent value held by Shape and common placement; the adapter
can still use the same direct-new/join strategy. Do not port specialized
feature recognition, configuration, legacy compatibility or assembly
logic until an actual approved use case needs it.

## 5. Is Shape + Shape a Component?

There are three different meanings of composition:

| Concept | Meaning | Needed now? |
| --- | --- | --- |
| Composite Shape | An expression whose geometry depends on child Shapes | Yes; BooleanIR carries left and right |
| Body | Actual realized solid geometry / native result identity | Yes; backend execution result |
| Component | A reusable definition with ownership of one or more bodies and its own local frame | Not yet; a separate use case must justify it |

A union is already a composite Shape; its operands are related, not
independent top-level objects. It need not become a new public Component
class. All primitives and Boolean operations of the composite must execute in
the same native model owner context. The backend must establish that
context where required. A default root component or explicit native
component activation is a backend implementation decision for these
cases, not a reason to add a frontend Component wrapper.

When a user must retain two independent bodies as a single reusable part,
or instantiate that part twice with different placement, a Component
definition and occurrence semantics become meaningful. At that time
review explicit component creation and local frame ownership using a
new use case. Do not overload union to mean component grouping. An
alternative is a private component root for all authored Shapes; it
adds no observable capability here and is not recommended now.

## 6. What the IR should and should not say

The proposed IR is a desired geometry definition. A Box at position X
does not intrinsically say CreateBox followed by MoveBox. Those are
possible native implementations of the same intent. A Boolean geometry
definition does preserve its dependency on both operands. That is
sufficient to lower these three cases.

A later feature-history use case may require an explicit ordered
Transform feature with an identity, parameter dependency and suppression.
Flattening such a feature into a position would lose required history.
Do not collapse authored history when it becomes part of the public
contract. Conversely, do not introduce a full feature-history IR now
just to represent a relative geometric placement.

For this proposal the chosen alternative is common immutable ShapeIR
plus geometry payload and optional position. The existing S4 alternative
(BoxIR, TranslationIR and BooleanIR as ShapeIR subclasses, matching
frontend subclasses) preserves order but creates two inconsistent
hierarchies. A flat generic command list would preserve ordering but
would conflate neutral geometry, feature history and backend realization.
Neither alternative is selected for the initial three cases.

## 7. Review and acceptance sequence

| Design increment | Public proof | IR proof | Backend proof |
| --- | --- | --- | --- |
| UC1 | Box | Centered geometry, validated dimensions | Actual closed box, bounds and volume |
| UC2 | Box.move | Position property, immutable original | Actual placed box, unchanged volume |
| UC3 | A + B / A \| B | Ordered children, placement composition | Native identity, one closed union, bounds and volume |

For each case: review the API contract, follow frontend code top-down,
inspect the exact neutral IR, then review the backend lowering and
observed native evidence. Scripted connector evidence stays labeled simulated (change 0018).
Do not introduce a fourth use case until the third has a reviewed
end-to-end proof.

Approved direction: common ShapeIR with geometric position; composite
Shape preserves the Boolean tree; component ownership belongs to the
backend context for these use cases. Keep accepted S1–S4 unchanged and
implement the design as S5 (change 0016). Explicit history, reusable
components and occurrences remain later use cases. Native qualification
is required before implementation acceptance.

REQ-001/002/003, REQ-006/008, REQ-010/011 and REQ-024 are directly
affected. REQ-009/014/016 are deliberately deferred, not discarded.
