# Step0097 — Position, align, attach and compose

Status: maintainer direction 2026-12-05; proposed receiver/target contract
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

### Receiver matrix — proposed S97 target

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
