# Next modeling use cases and implementation strategy

Status: direction recorded 2026-11-30; conceptual design, not an approved
new API or implementation change. Keep the S5 architecture simple.
The approved [S5 design](../../dhf/history/design/shape-ir-backend.md) remains the reference.

## Purpose

Prove the behavior of different kinds of modeling operations before
choosing a mechanism for implementing a large catalog. The current
handwritten typed path is the baseline. Do not introduce a generator,
runtime mapping interpreter, plugin registry or new compiler now.

For each next case, review the public usage, frontend, concrete neutral
IR, engine responsibility, backend lowering, scripted connector requests
and real geometry. The snippets below are design pseudocode. Only Box,
move and union are implemented in S5; names and signatures for later
features require separate review against production Forge.

## UC4 — More than one primitive geometry type

Illustrative script:

~~~python
plate = Box(60, 40, 10)
pin = Cylinder(diameter=10, height=20)
model = plate + pin.move(z=10)
~~~

Use a second shape with different dimensions and an axis, then a shape
without that axis-dependent height (e.g. Sphere). Do not add ten shapes
just to demonstrate a registry.

~~~text
ShapeIR(geometry=BooleanIR(join,
    ShapeIR(BoxIR(60, 40, 10)),
    ShapeIR(CylinderIR(diameter=10, height=20), position=(0,0,10))))
~~~

The primitive constructor validates its own dimensions. Shared Shape
placement and composition remain unchanged. The backend adds the
primitive-specific native translation. Forge Engine and Connector do not
acquire primitive-specific branches. Prove native cylinder and sphere
origin/axis conventions, dimensions, mixed-primitive composition and
invalid values independently of the chosen backend.

Retain the planned cut/intersect proof (S6); a cylinder cutter through
a box is a useful subsequent mixed-primitive example. Cut is ordered,
and intersection must preserve its distinct semantics. The direct
additive new/join lowering of S5 is not a general CSG implementation.

## UC5 — Anchors and geometric placement

Start with a fixed, semantic anchor of a primitive, then align two
objects. Distinguish the definition's local geometry from its placement.
For example (illustrative API only):

~~~python
plate = Box(60, 40, 10)
pin = Cylinder(diameter=10, height=20, anchor=BOTTOM)
model = plate + pin.move(z=5)
~~~

A bottom-origin cylinder begins at its local Z=0, so a placement at
Z=5 locates its bottom at the top of the centered plate. The intent
must carry enough local-frame information to avoid guessing from the
backend's native origin. Compare an explicit local anchor definition
with normalizing its known offset into geometric placement. Keep an
authored anchor reference when later dependency semantics require it;
do not add a generic placement framework just to translate a literal.

Prove center versus bottom, different dimensions, translated composite,
and anchor alignment. Review existing Forge conventions before choosing
the public API. No native topology lookup is necessary for a known
primitive anchor.

## UC6 — Faces and topology-dependent references

A face is not necessarily a fixed primitive anchor. A Boolean or other
feature may alter the realized topology. First prove one face query on
a known body, then use a face reference for a subsequent operation.

~~~text
model intent: base box -> select top face -> sketch on face -> extrude
IR: ordered dependency on base result and semantic face reference
execution: realize base -> query/resolve face -> execute dependent feature
~~~

The IR must retain reference intent and dependencies, not SolidCraft
face IDs or guessed native names. The backend resolves a supported
reference against actual geometry, or reports missing/ambiguous results.
The Engine coordinates dependencies if execution needs intermediate
results. Do not query CAD from a frontend constructor or during plain
IR construction. Whether a selector is analytic or requires a native
query is a design decision for the concrete example.

Prove face selection on an unmodified box, a translated box and a
modified result; prove an ambiguous/missing selection fails explicitly.
Check the actual resulting geometry, not only a successful command.

## UC7 — Components and occurrences

A union produces composite geometry. A Component establishes ownership
and a reusable local coordinate frame; it may own independent bodies.
An occurrence places one reusable definition. These are different from
a Boolean expression.

~~~text
Component definition: bracket
    local body 1: composite shape
    local body 2: independent shape

Assembly:
    occurrence A -> bracket at placement A
    occurrence B -> bracket at placement B
~~~

First prove one component with two independent bodies (no implicit
union); then instantiate a single reusable definition twice. Review
whether the IR needs ComponentIR and OccurrenceIR at that boundary,
and how local versus world placement is composed. A native root
component context for a single S5 shape does not establish a public
component API. The backend realizes native ownership and occurrences;
the Engine coordinates execution and identity dependencies if necessary.
Do not place native component handles in the neutral IR.

Prove body ownership, independent geometry, reuse, occurrence transforms
and separate identities. No assembly solver or configuration framework
is implied.

## Deferred architecture decision — scale to a shape catalog

Revisit when the fundamental cases above are understood, or when
adding roughly ten primitive shapes would require demonstrably repetitive
implementation. Ten is a review trigger, not a requirement or deadline.

| Approach | Benefits | Costs / risks |
| --- | --- | --- |
| Handwritten typed code (current) | Explicit behavior, IDE navigation, type checks, direct debugging | Repeated dimension validation, IR fields and native command mapping |
| Build-time code generation | Typed, inspectable source and deterministic output from declarative contracts | Generator ownership, regeneration/drift checks, generated/manual boundary |
| Runtime declarative mapping | Small mappings for straightforward command parameters, per-backend/version variation | Runtime validation, expression complexity, weaker static visibility, debugging |
| Hybrid | Keep complex semantics in Python and reduce actual repetitive mappings | Requires a clear ownership boundary; avoid maintaining duplicate definitions |

Illustrative mapping (not a selected schema):

~~~yaml
ir: box
command: solid.box
parameters:
  length: geometry.length
  width: geometry.width
  height: geometry.height
  corner:
    - position.x - geometry.length / 2
    - position.y - geometry.width / 2
    - position.z - geometry.height / 2
~~~

Candidate input: independently versioned native command reference in
brainboxemb/tool.cad.reference, after checking applicable version and
schema provenance. It describes native commands, not Forge modeling
semantics. The public API contract remains Forge-owned; native reference
data should not accidentally define the public API or neutral IR.

Compare equivalent representative cases (a primitive, placed primitive,
mixed Boolean, anchor and face-dependent operation) on actual source
size, review effort, runtime diagnostics, type checking, testability,
backend/version portability and generated artifact drift. Retain the
same independent expected IR and wire/native tests across alternatives.
Do not generate acceptance fixtures from the implementation being tested.

If a mapping approach is selected later, limit expressions to an
explicitly validated safe subset; never execute arbitrary YAML strings
as Python. Keep recursive composition, runtime identity binding, query
resolution, lifecycle and transport in ordinary code. Avoid creating a
second general-purpose programming language.

Decision now: continue the direct typed implementation, expand by small
end-to-end use cases, and review scale only on concrete evidence. No
code generation or interpreted mapping work is authorized by this note.
