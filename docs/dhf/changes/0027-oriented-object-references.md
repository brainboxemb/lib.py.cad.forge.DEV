# Change 0027 — S9 oriented object references

Issue #56. User approved implementation on 2026-11-30 after discussing
object-owned named references, automatic mating and object-local bottom
following the cylinder when turned. Supersedes both earlier attach signatures.

```python
box = Box(60, 40, 10)
cyl = Cylinder(d=10, h=20)
model = box + cyl.attach(box.right, cyl.bottom)
```

## Bounded contract

- One immutable Reference value owns a ShapeIR snapshot and semantic selector.
  Standard primitive references: origin, center, top, bottom, left, right,
  front, back. Not topology selections. Six face-like datums use the canonical
  primitive frame, not world bounds. Cylinder axis rotates its canonical frame
  by the shortest rotation from +Z (180 degrees about X for -Z).
  S8 Anchor retains its oriented world-bounds meaning.
- Attach(target, child) requires child.owner to be the exact source intent
  (identity, not structural equality). Returns a new attached primitive.
  Coincide the reference points, oppose their outward Z normals, align their
  X tangents. Use local X as tangent unless parallel to the normal, then Y.
  Origin and center use the primitive +Z frame. This deterministic convention
  is a candidate choice; no hidden twist or offset parameter.
- Preserve the original source and both selectors/target snapshot in typed
  AttachmentIR. Derive a neutral rigid transform and effective primitive;
  no backend names, no independent re-creation of the target. An immutable
  target snapshot is a construction reference, not a mutable live constraint.
  A moved or attached primitive supplies its new local references. Reusing an
  older reference deliberately refers to its old snapshot.
- Initial proof: primitive parent/child. Cylinder axis can turn; box child
  supports Cartesian axis permutations only (arbitrary oriented box lowering
  is outside scope). Sphere is rotationally symmetric. Composite reference
  points, corners/edges with orientation, custom handles, offsets, explicit
  rotate API, reattachment of an already attached child, topology references
  and assemblies deferred. Reject unsupported cases explicitly.
- Attachment changes initial placement/orientation; not a Boolean or native
  Move feature. SolidCraft lowering uses resolved primitive dimensions,
  base/center and axis with the existing observed-result binding. Native
  persistent reference support is not established by this proof; no claim of
  native associativity. Keep IR relation for future native-reference proof.
- Preserve S8 moves/at including inherited Boolean origin. On attached
  primitives at() positions the transformed constructor origin by default;
  explicit anchor still selects a world-bounds datum.

## Impact and evidence

REQ-001/002/003/010/011/014/021/024/026/027: pure typed reference/attachment
intent and native join/cut evidence. REQ-012 actual topology and REQ-013
parametric native edits remain deferred. No new Engine or connector owner.
Independent S9 snapshot, source-derived documentation, explicit fixture
requests/results and native volume/bounds checks. Keep #44 single-body
limitation and S8 historical snapshots. Production Forge uses child.attach
with loose target/anchor arguments and no general frame mating; this is a
deliberate source API difference, not a compatibility alias.
