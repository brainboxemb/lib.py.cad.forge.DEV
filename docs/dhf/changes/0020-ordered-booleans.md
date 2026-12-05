# Change 0020 — Ordered Boolean Cut and Intersect (S6)

Status: approved scope for step0006, 2026-11-30, issue #37.
New independently installable S6 snapshot, preserve S1–S5.
No new primitive, component, anchor, history or configuration API.

## Use cases

~~~python
a = Box(60, 40, 10)
b = Box(20, 10, 20)
model = a - b
~~~

One closed body, volume 22000 mm³, bounds [-30,-20,-5] to [30,20,5].
Intersection a & b retains volume 2000, bounds [-10,-5,-5] to [10,5,5].
Moved cutter and nested left expressions preserve ordered intent.
A valid non-overlapping cut or containing intersection may leave the
target unchanged. A missing, split, or replaced result identity is
outside the single-body S6 proof and must fail explicitly.

~~~python
a = Box(60, 40, 10)
b = Box(20, 20, 20).move(x=-5)
c = Box(20, 20, 20).move(x=5)
model = a & (b + c)
~~~

The right operand is a composite, with union span X=[-15,15].
Expected intersection volume 6000 mm³, bounds [-15,-10,-5] to [15,10,5].
Applying two successive intersections would produce only 2000 mm³.
This case proves that preserving operand relations matters.

## API and IR

Shape.__sub__ and Shape.__and__ construct the same immutable ShapeIR
as existing join. BooleanIR.operation is join/cut/intersect. Left and
right are ShapeIR with local placements. No new frontend subclasses.

~~~text
ShapeIR(position=0)
  BooleanIR(intersect)
    left: ShapeIR(BoxIR(60,40,10))
    right: ShapeIR(BooleanIR(join,
      ShapeIR(BoxIR(20,20,20), position=(-5,0,0)),
      ShapeIR(BoxIR(20,20,20), position=(5,0,0))))
~~~

## Native lowering

Pinned SolidCraft 0.50.0 describes solid.box with operation new/join/
cut/intersect and solid.combine with target, tools, operation and
keep_tools. See tool.cad.reference versions/0.50.0/describe/solid.box.json
and solid.combine.json. These are native contracts, not runtime proof.

For a primitive tool, lower directly against the observed target:
create box A; solid.box(operation=cut/intersect, targets=[actual A]).
For a composite tool, materialize its subtree independently and then
solid.combine(target=actual A, tools=[actual tool], operation=intersect,
keep_tools=false). Join-only associative right nesting may use the
existing direct additive lowering. Never distribute intersect over
union as repeated intersections. Propagate parent position once.

Keep the translator pure: a small ordered plan pairs each typed command
with prior command result indices (target/tool), not guessed native
names. Backend binds these references to the observed responses and
validates that only the expected bodies are created, changed or consumed.
For the example above: new A, new B, join C into B, combine A with B.
A temporary tool is not an independent public Component. Keep the
same native component context and one root result. Engine, Session and
Connector responsibilities remain unchanged.

## Verification

Exact API/IR examples, independent scripted wire fixtures, actual
native previews and measured volume/bounds. Preserve the S5 six cases;
add cut, intersection, moved cut, ordered nested left, right union
intersection, unchanged cut and containing intersection. Verify explicit
native failure and unexpected identity changes; no fake geometry.
The planned scope is a single surviving body, not arbitrary multi-body
CSG or feature-history semantics. Qualify all snapshots before merging.
