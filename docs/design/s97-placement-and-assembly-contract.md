# Step0097 — Position, align, attach and compose

Status: maintainer direction 2026-12-05; S96 accepted at 4b84ba1b and
archived as snapshot/step0096. Proposed receiver/target contract
for review under [#412](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/412).
This is a forward design, **not** a claim of implemented or qualified S97
behavior. The currently qualified API reference remains authoritative.

## Choose the operation by intent

- Position or align geometry without a mechanical connection: `at`, `move`,
  `rotate`, `align`, or `on`.
- Mate two reference frames with `attach`. For a Shape this is the existing
  geometric positioning operation; it never fuses bodies or creates a joint.
  For independently movable component occurrences, `attach` additionally
  declares a persistent native mechanical joint (rigid by default; explicitly
  select revolute for a hinge). No joint from alignment or grouping.
- Combine physical material: Shape Boolean operators. A Boolean **join**
  and a mechanical **joint** are different operations.

### Receiver matrix — proposed static S97 and later joint target

| Operation | Shape (body/tool) | Component (first occurrence) | Occurrence (linked instance) | Assembly/subassembly occurrence | Creates joint? |
| --- | --- | --- | --- | --- | --- |
| `at` | Absolute body position | Absolute instance pose | Absolute instance pose | Absolute group pose | No |
| `move` | Relative body translation | Relative instance translation | Relative instance translation | Translate group | No |
| `rotate` | Rotate body | Rotate instance | Rotate instance | Rotate group | No |
| `align` | Align datums; return positioned Shape | Align instance datums | Align instance datums | Align an exposed group datum | No |
| `on` | Place local bottom on a target datum | Proposed same placement convenience | Proposed same placement convenience | Proposed if an explicit bottom datum exists | No |
| `attach` | Full-frame geometric positioning; return Shape, no joint | Mate and create native joint on actual occurrence | Mate and create native joint on actual occurrence | Resolve named assembly datum to an actual member occurrence; no implicit joint to a browser folder | Occurrences only |
| `copy` | Independent geometry copy | Linked occurrence | Linked occurrence | Proposed linked subassembly instance; relationship remapping needs proof | No implicit external joint |
| `+` | Boolean union/material feature application | Compose into assembly | Compose into assembly | Compose into assembly, preserving nested ownership | No implicit joint |
| `-`, `&` | Boolean subtraction/intersection | Unsupported | Unsupported | Unsupported | No |

A Component authoring handle refers to a reusable definition and its initial
occurrence. Positioning that handle does not change the reusable definition.
An Occurrence is a distinct instance of the same definition. Shape
transformations return a new shape; existing component/occurrence placement
methods return the same handle. Group operations must not edit the geometry
of shared definitions or silently clone their members.

### Target and receiver combinations — proposed

Read the row as the object being moved or connected; columns identify the
target object that owns the datum.

| Receiver → target | Shape | Component / Occurrence | Assembly / subassembly occurrence |
| --- | --- | --- | --- |
| Shape | Align: yes; attach: geometric, no joint | Align/attach geometrically via accessible datum (proposed) | Align/attach geometrically via exposed datum (proposed) |
| Component / Occurrence | Align: via an explicit accessible datum; attach: no (no occurrence endpoint) | Align: yes; attach: yes | Align: exposed datum; attach: exposed datum resolving to member occurrence |
| Assembly / subassembly occurrence | Align: exposed datum; attach: no (no occurrence endpoint) | Align: exposed datum; attach: actual member occurrence | Align: exposed datums; attach: actual member occurrences at both ends |

“Yes” is the intended public contract, not blanket support for every
combination of geometry, transform, cross-owner scope or backend. Require
explicit unambiguous owner paths and compatible reference frames. A mechanical attachment
must have two actual independently movable native occurrences in a valid
assembly relationship scope; reject self-joints, stale/ambiguous references and
unsupported scopes instead of choosing a member or grounding the group.
A raw Shape inside a component may supply a datum of that component, but it
does not itself become a separate joint endpoint. Backend capability
restrictions remain visible.

## Hierarchy is not a mechanical relationship

Nested assemblies are intended, not a flat-only collection:

```text
Display assembly
  Wood frame (subassembly)
    Bottom board (component occurrence)
    Side board (component occurrence)
  Panel frame (subassembly)
    Left panel (component occurrence)
    Right panel (linked occurrence)
    Rail (component occurrence)
  Window (component occurrence)
```

| Composition | Intended behavior |
| --- | --- |
| Component inside assembly | Independent physical occurrence; no automatic joint |
| Assembly inside assembly | Nested reusable subassembly, own frame and named references |
| Assembly containing another subassembly containing parts | Preserve complete occurrence paths and definition identity |
| Shape inside component | Geometry owned by the component, not a new joint endpoint |
| Raw Shape directly inside assembly | Prefer explicit component ownership; do not silently create an occurrence |
| Attach subassembly to subassembly | Use named exported member datums; actual native joint connects resolved occurrences |
| Copy a subassembly | Preserve linked definitions and internal relationship intent; qualify identity remapping and independent instance placement before claiming support |

A browser group or assembly scope does not automatically ground its members,
create rigid joints, or make the group a rigid body. Moving a subassembly as a
group is a separate action from constraining individual members with joints.
An exported assembly anchor is a reference to a specific member occurrence
and datum, not a new anonymous body. Production uses this same idea in
AssemblyAnchor. Grounding and degrees of freedom need an explicit, reviewed
contract. No implicit public Placement constructor; retain existing
`at`, `move`, `rotate` and internal placement IR.

## Compatibility: what is actually supported before S97

| Operation | Shape | Component / Occurrence | Assembly |
| --- | --- | --- | --- |
| at / move / rotate | Existing | Existing (bounded symbolic placement in S96) | No separate public Assembly yet |
| align | Parallel-plane translation only; no joint | Not exposed | Not exposed |
| on | Local bottom to datum; bounded native associative cases | Not exposed | Not exposed |
| attach | Full-frame geometric positioning only; no joint | Not exposed | Not exposed |
| nested ownership | Geometry belongs to current scope | Existing nested components and linked occurrences | Separate public Assembly not exposed |

Preserve the existing Shape.attach contract. It positions and orients a shape;
the Boolean operator determines the material relationship independently:

```python
from forge import Box, Cylinder

box = Box(60, 40, 10)
cyl = Cylinder(d=8, h=20)
model = box + cyl.attach(box.right, cyl.bottom)
```

Plus joins material, minus subtracts a positioned cutter, and ampersand takes
an intersection. None of these Shape operations creates a mechanical joint.
Without a Boolean, placement does not fuse shapes. Preserve plane-only align,
which retains tangential coordinates and orientation. For occurrences, align
must not create a joint, whereas attach creates an explicit mechanical
relationship. Do not remove Shape.attach or silently treat a raw Shape or
assembly folder as a joint endpoint.

## Delivery split — consumer first

Maintainer direction 2026-12-05: do not make native joints a prerequisite
for the existing HUB75 display enclosure. Production's current wooden
enclosure uses explicit symbolic Placement, not authored mechanical joints.
DEV should express the equivalent using at/move/rotate, geometric alignment,
linked occurrences and nested assemblies. Preserve Shape.attach and all
existing Shape Boolean behavior. No public Placement class.

### S97: static assembly composition and positioning

| Expression | Shapes | Components / occurrences / assemblies |
| --- | --- | --- |
| `a + b` | Boolean union | Compose distinct members without automatic joint |
| `a + b.align(...)` | Align then Boolean union | Align and compose without joint |
| `a + b.attach(...)` | Geometric mate then Boolean union (existing) | Compose with native joint (deferred joint phase) |
| `a - b` | Boolean cut | Unsupported |
| `a & b` | Boolean intersection | Unsupported |

S97 restores Assembly/@assembly, explicit nested ownership, linked copies,
exported member references, static group placement and joint-free geometric
alignment. Prioritize native editable linear positions and exact hierarchy
needed by the existing HUB75 case. Do not promise all cross-owner reference
forms or arbitrary symbolic pose composition without evidence. Component and
assembly addition must retain independent native bodies and stable occurrence
paths, not fuse geometry. The exact declaration and grouping syntax is
subject to review; use production patterns where compatible.

Illustrative target API (not implemented):

```python
bottom = Board()
left = SideBoard().at(x=-side_center_mm, z=board_thickness_mm)
right = left.copy().at(x=side_center_mm, z=board_thickness_mm)

# Composition, not a mechanical joint.
frame = bottom + left + right
model = frame + HUB75Panels() + WindowAssembly()
```

Nested subassemblies must remain explicitly identifiable, rather than
flattening all addition operands or silently grouping every partial sum.
Review the production group()/@assembly contract and use existing
Component/Occurrence definitions instead of parallel geometry hierarchies.

Gate: demonstrate a representative joint-free wooden frame with repeated
linked brackets, nested panel subassembly, correct absolute and reference
placements, shared parameters, and width/height/depth edits after reopening
the saved native design. Assert no joint commands or accidental grounding
from composition/alignment. Consumer may migrate independently once this
slice is accepted. Actual HUB75 catalog acceptance belongs to the consumer.

### S97 implementation design — reuse what already works

Read against accepted S96 source 4b84ba1b, not the pre-S96 production audit.

| Existing implementation | Reuse / required extension |
| --- | --- |
| `frontend/components/component.py` | Existing Component local owner, Occurrence linked handle and at/move/rotate; assembly authoring should reuse these rather than create a parallel geometry hierarchy. |
| `frontend/authoring.py` | Context-local root collection, exact ownership and ordered placement actions. Composition must preserve identity and dependencies when grouping members. |
| `ir/component.py` | ComponentIR already permits nested component definitions, linked occurrences and ordered placement actions. Use it for static native hierarchy unless a concrete semantic difference requires a small explicit marker. |
| `backend/solidcraft/backend.py` | Existing recursive native component.create, occurrence.copy, occurrence.move and parent activation. Qualify new assembly semantics on these commands, not on simulated fused bodies. |
| S96 `model_loader.py`, `model_parser.py`, component parameter binding | Explicit root factories share parameter binding; extend that contract to @assembly, including ordinary direct/aliased/module-qualified imports and nested fixed defaults. No new import mechanism. |

Proposed user-level grouping contract (review before coding any incompatible
overload): explicit named assembly scope or reusable decorated assembly
defines a nested ownership boundary. Addition composes sibling instances;
a chain of additions must not create one browser folder per binary operator.
A named assembly supplied to another composition stays nested. Do not infer
a named group from the Python variable receiving an intermediate sum.

```python
from forge import assembly

@assembly
class WoodFrame:
    width_mm = 844
    depth_mm = 100
    thickness_mm = 12

    def build(self):
        bottom = Board(
            width_mm=self.width_mm + 2 * self.thickness_mm,
            depth_mm=self.depth_mm,
            thickness_mm=self.thickness_mm,
        )
        side = SideBoard(thickness_mm=self.thickness_mm)
        other = side.copy()
        side.at(x=-(self.width_mm + self.thickness_mm) / 2)
        other.at(x=(self.width_mm + self.thickness_mm) / 2)
        return bottom + side + other

model = WoodFrame()
```

This is illustrative assembly composition (Board/SideBoard are consumer
component factories, not Forge primitives). The side copy is intentionally
made before either symbolic pose is authored: S96 rejects a copy from an
already symbolically positioned occurrence. S97 should qualify the intuitive
copy/absolute-placement workflow, preserving the shared definition and
independent editable transforms; do not make a consumer manually duplicate
part geometry. Explicit Assembly construction/context signature and the
semantics of placing an unnamed intermediate collection remain review items.

Ordered checkpoints, static phase only:

1. Compose sibling components via + and restore named assembly ownership.
   Assert no material Boolean, no implicit joint and no spurious partial-sum
   group; exact local root/action and occurrence identity.
2. Reuse component parameter binding for reusable assembly roots. Test
   local, imported and nested factories with passed symbolic parent values.
3. Preserve hierarchy, linked copies and ordered parent-relative placement.
   First qualify absolute editable poses (including independent copies),
   rotated children and a nested group's position. Avoid freezing symbols.
4. Add geometric align/on on exact accessible instance/member datums, with
   explicit no-joint behavior and support/diagnostic matrix. Prefer the
   existing reference and pose logic; no arbitrary solver or guessed datums.
5. Native HUB75-like wooden enclosure gate: 12 mm board thickness, variable
   width/depth/opening height, nested panel group and repeated corner
   brackets. Verify default and safe saved native edits, parent paths,
   definition IDs, full occurrence transforms and no joint commands.
6. Publish current qualified reader-facing matrix and native examples;
   retain later joint cells as planned/not qualified.

Repository governance prerequisite #470: main's local merge policy is active
and has passed a real docs-only squash. Carry its exact workflow and
policy files plus the primary-job test step into S97's working tree before
promotion; do not overwrite S96's immutable archived evidence with a
separate governance-only software merge.

### Subsequent native-joint phase (separate delivery)

Restore occurrence attach, rigid/as-built and revolute relationships,
named mechanical endpoints, motion and limits. Retain the same static
composition API. Mechanical attachment has to be explicit: adding members
alone never creates a rigid joint. Use the Production #64/#65 regression
with eight corner brackets and the floating parent-chain grounding case.
Do not start this implementation before the static slice is accepted.
Keep the existing sheet-metal roadmap numbering until the maintainer
agrees whether to allocate a new milestone or defer joints after it.

```python
# Later joint phase, illustrative:
model = base + hinge.attach(
    base.hinge_axis, hinge.hinge_axis, kind="revolute", limits=(0, 180)
)
```

## Qualification plan

Compare pinned production Forge
`538faa7e999b5b40c111d1a7c105bbceb15c7ce5` (model_assembly.py,
model_components.py, model_factories.py, assembly_ir.py and SolidCraft
assembly.py) with the accepted DEV baseline. Reuse existing occurrence
ownership, transforms and runtime native joint.create/joint.origin/
joint.as_built sequences, without a new solver or public Placement.

1. Preserve existing Shape placement and Boolean behavior. Establish receiver
   and reference semantics and ownership; test valid and invalid matrix cells
   at the cheapest reliable layer. No native joints for geometric operations.
2. Qualify nested assembly authoring, exported member datums, group movement,
   linked copies and exact occurrence paths without accidental grounding.
3. In the later joint phase only: qualify rigid and as-built joint relationships, followed by revolute
   motion/limits, on unambiguous occurrence endpoints. Verify native types,
   identities, transforms, degrees of freedom and saved/reopened edits.
4. Use the explicit placement HUB75 baseline for S97; in the joint phase,
   reuse the historical HUB75 eight-corner A/B AnchorFrame comparison against
   explicit placements, including width/height/depth native edits and floating
   parent versus grounded cases (Production #64/#65, #941/#944). The actual
   catalog migration is separate. Do not require joints for the wooden case.
5. Update the versioned model authoring guide and generated public API
   reference together; expose a reader-facing operation matrix and hierarchy
   example on the current documentation site, with qualified/unsupported
   cells and links to executable examples and native evidence. Keep proposals
   out of the accepted capability table until tested. Coordinate Pages
   navigation with the documentation workstream (#467).

Not included by default: slider/cylindrical joints, automatic constraints,
arbitrary cross-assembly joint loops, drawings, exploded presentations or
manufacturing BOM. No consumer source changes or production Forge changes.
