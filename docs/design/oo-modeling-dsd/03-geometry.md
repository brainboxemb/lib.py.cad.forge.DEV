# D/E — Detailed design: geometry, units and feature ownership

Status: proposed design; do not implement before approval. Keep existing API and native geometry. D1 is bounded to already qualified frame/datum cases; D2 is independent of native planner extraction. E is staged, not a mandatory expansion of native features.

## D1. Authored references and frames

### File map

- ir/primitives3d/primitive.py: extend existing PrimitiveGeometryIR with optional supported cardinal datum contract. Implement only current Box/Cylinder/Sphere behavior in their existing modules.
- ir/operations/origin.py: use AuthoredOriginIR/SourceOperationIR existing delegation; do not make every operation expose an analytic datum.
- New ir/operations/datum.py: typed SupportDatum, cardinal frame construction, symbolic projection and rigid composition helpers (move existing _extrusion_datum helpers here, not duplicate them).
- ir/extrude.py and ir/loft.py: own their finite analytic support query.
- ir/shape.py: ShapeIR/Reference delegate, BooleanIR and transform nodes own supported composition. Preserve Face as unresolved native selector; do not replace with Reference.
- backend/solidcraft/translators/datum.py and existing faces/shell_faces/named_edges modules: use neutral frame result; retain observed topology binding and native error semantics.

### Interface and formulas

~~~python
@dataclass(frozen=True)
class SupportDatum:
    origin: ScalarXYZ
    basis: Frame

class AuthoredSupport(Protocol):
    def support_datum(self, owner: ShapeIR, normal: XYZ) -> SupportDatum: ...
~~~

The supplied normal is a cardinal direction in the existing reference coordinate convention; use the current Reference behavior exactly (primitive local cardinal axes vs existing extrusion authored datum convention). Do not silently reinterpret normals as world coordinates. SupportDatum.basis.point is zero; origin is separately symbolic; evaluate only when Reference.frame requires concrete point. No backend handles or B-rep assumptions.

Primitive: use existing center/anchor/orientation and qualified cardinal half dimensions, not universal bounding-box inference. Cylinder axis orientation and Sphere reference behavior must match baseline; do not extend Cone/Torus datum eligibility without design approval. Extrude: existing signed extent interval projected onto sketch axis; support point is origin+axis*selected bound; side support uses existing exact simple profile extent only. Loft: preserve matching section-axis and max projection rules. For a qualified rigid translation use origin'=origin+offset. For existing qualified literal rotation around authored pivot P use origin'=P+R(origin-P), basis axes'=R*axes. Preserve the existing supported rotation normal semantics; unsupported oblique/symbolic rotations remain explicit. Rename passes source unchanged. Join: only existing supported matching outward normals; compute max projected support a,b using symbolic maximum, origin left + (max(a,b)-a)*normal. Keep all existing constraints. Do not use a max of arbitrary contour points or infer a surviving face from this analytic plane.

Reference.is_extrusion_datum and extrusion_datum must share capability classification rather than two concrete type lists. Implement a small neutral predicate on supported owner family for the existing extrusion-datum path, distinct from primitive cardinal Reference; do not probe native state. If capability is absent, use existing qualified primitive reference or raise UNSUPPORTED_REFERENCE. If capability exists but input violates conditions, propagate specific error; do not fall back to guessed geometry.

### D1a Review R3 — reconcile S97 pose models (normative)

Accepted review: ir/assembly_placement.py has _Pose with symbolic position, apply and compose; ir/pose.py has numeric Pose.apply and matrix. No third transform type is needed. Make existing ir/pose.py Pose the single neutral rigid computation owner. Position is ScalarXYZ, rotation remains literal Matrix3. Move existing symbolic vector add/subtract/scale/project/rotate and cardinal factor snapping helpers from assembly_placement.py to pose.py where shared; reuse shared.geometry.rotation multiply/rotation_matrix and Frame. Preserve existing scalar expression construction order and numeric tolerances. Pose.apply uses current _Pose action rules (move adds parent XYZ; rotate left-multiplies; at replaces position and optional orientation); Pose.compose uses parent.position + parent.rotation * child.position and parent.rotation * child.rotation. Pose.matrix evaluates translation scalars only at existing numeric matrix boundary; no eager evaluation of authored positions. Remove _Pose, delegate _owner_poses and _world_datum to Pose. Datum support may use existing rigid helpers but not create another pose representation. Keep existing Euler inversion and gimbal-lock validation in assembly placement unless shared use is proven.

RelativePlacementIR is canonical authored provenance; PlacementIR.xyz/rotation are its derived executable snapshot at that exact chronological owner prefix. validate_owner must verify a direct IR relative action against resolve_relative(relative, earlier_objects) after prior root/owner validation. Compare exact target identity, operation, normalized scalar expression structure/declaration identity and literal rotation (existing tolerance), not just evaluated numeric position; reject inconsistent direct input with INVALID_OCCURRENCE_DATUM. Avoid recursion: resolver consumes only the already validated preceding prefix, and constructing PlacementIR does not invoke validate_owner. Preserve inspection serialization (both provenance and resolved fields), parameter dependency ordering and current native editability. This is ordered static placement, not a live constraint/joint or automatic follow of later authored moves. Keep public datum/align/on syntax unchanged.

Cheap tests: compare current Pose numeric matrices for move/rotate/at order and copied source chronology; symbolic parent+child translations survive compose; nested/linked datum paths, cardinal side on(), parallel align(), rejection of nonparallel/missing/foreign and forged direct IR resolved position. Native checkpoint includes existing S97 static assembly tests with 60→80→60 saved edits, exact occurrence frames/definitions and linked behavior. No third transform model or new joint behavior.

### Sequence and migration

Reference.frame -> owner support implementation -> neutral SupportDatum -> numeric frame if requested. Actual sketch on Face -> backend observed support -> native sketch. These paths do not share a fake face selector. Use common lineage from A to locate prior authored sources but retain strict topology policy. Move helper formulas first without changing them, compare frame/IR values; delegate one operation at a time; remove old dispatch only after equivalence. Retain existing tests for anchors, XZ plane orientation, bottom normal, face lineage and named edge selection. Stop if S97 attachment/align semantics conflict; no new joint design.

## D2. Parameter dimensional roles

### Exact metadata migration

Use dataclasses field metadata key `unit_role` with values "mm", "deg", "" (unitless). Keep current defaults and field order; no new unit class. Mark fields with existing non-length rules:

| File / class | Field | Role |
| --- | --- | --- |
| ir/shape.py BodyRotateIR | angles | deg |
| ir/shape.py BodyPatternIR | counts / angle | "" / deg |
| ir/sketch_pattern.py RectangularPatternIR | count / count2 | "" |
| ir/sketch_pattern.py CircularPatternIR | count / angle | "" / deg |
| ir/primitives2d/slot.py CurvedSlot2DIR | sweep | deg |
| ir/primitives3d/hole.py CountersinkIR | angle | deg |
| ir/revolve.py RevolveIR | angle | deg |
| ir/extrude.py ExtrudeIR | taper_deg | deg |

Before assignment reconcile actual S97 fields and inventory all scalar-bearing dataclass fields. For already supported fields not in above table preserve existing role; additional ambiguous roles (e.g. occurrence or sketch rotations) are separate behavior questions, not silent unit corrections. New non-length fields require explicit metadata. Keep current scalar expression algebra, literal types, aliases and dependency order. A metadata declaration must not change to_dict or dataclass equality.

### Generic collector algorithm

In ir/parameter_units.py retain resolve_parameters/visit and expression handling. Replace _geometry_scalars class-specific imports and checks with generic traversal of scalar, tuple and dataclass fields. At each field choose metadata.get("unit_role", inherited role); validate metadata role is one of three allowed values. ScalarIR yields (value, role) and does not recurse through its dataclass fields; expression visit handles that. Nested dataclass fields may override inherited role. Track visited dataclass/tuple by (id, role), plus active object IDs to reject cycles; never suppress conflict when shared object reached under different role. Keep root default mm. Ignore opaque authored identity tokens and non-scalar values; no backend references. Do not recursively traverse arbitrary Python objects via __dict__. Keep sources dictionary existing declaration identity. New internal identity references from A must not introduce recursive scanning duplicates or cycles; preserve traversal order and use seen by identity/context.

Example test-local dataclass with count: field(unit_role=""), angle field("deg"), length field("mm"), optional tuple count. One instance reaches a shared ParameterIR twice with compatible roles -> one declaration; another case reaches same ParameterIR under mm and deg -> existing unit error. No geometry imports needed to add a test node. Test same-name separate objects remains name conflict. Preserve ratio and atan behavior and native serialization (not just numerical evaluation). Compare prior parameter tables exactly, including order. No new parameter public API.

## E1. Path and sketch

### Path element normalization

frontend/primitives2d/path_elements.py: add internal NormalizedSegment frozen value with end: Point, through: Point|None, radius: ScalarValue|None, name: str|None; Point = tuple[ScalarValue,ScalarValue]. Add internal PathSegment protocol normalize_from(current: Point) -> NormalizedSegment to LineTo/LineBy/ArcTo/ArcBy; Right/Left/Up/Down inherit LineBy behavior. Move existing _point and symbolic _add helpers to this owner or existing neutral coordinate helper, not duplicate. Start/Close stay boundary elements, not ordinary segment. Absolute LineTo returns exact authored point; LineBy adds current; ArcTo returns absolute through/end; ArcBy adds current to both. Line radius applies to previous theoretical vertex; arc radius None. Do not evaluate symbolic expressions except existing validation.

frontend/primitives2d/path.py _normalize: validate Start/Close; call segment.normalize_from once per interior element; assemble current endpoint/through/radii/name lists and existing deterministic allocate_names; reject unknown segment, duplicate radius, invalid symbolic coincident closure as before. Preserve existing ContourIR serialization and names. backend contour translator keeps optimized polyline runs and exact arc command. Do not split runs into individual line commands for OO purity.

Sketch: keep neutral structural invariants in ir/sketch.py (source ordering, owner, profile identities). For existing suppression and text limitations, consolidate duplicated native capability validation into existing backend/solidcraft/translators/sketch.py helper reused by extrude.py when appropriate; keep any existing model_definition errors/eligibility unless approved to change their phase. No blanket new text/suppression combinations. Generic eligibility beyond existing circle suppression requires separate design and native proof. Do not move native limits into public geometry class names. The junior may extract the common helper only after comparing both callers' contexts; if error contracts differ, preserve them explicitly.

## E2. Hole/plastic specification families

In ir/primitives3d/plastic.py add internal PlasticFeatureSpec ABC with semantic kind property and declared neutral dimension/vector fields (class-specific properties, not generated from class name). BossIR, LipIR, RestIR, SnapFitIR implement with existing names and values. Keep frozen dataclasses, same constructor order, validation, serialization kind values (inspect existing SnapFit serialized spelling; preserve it even if native command uses snap_fit). PlasticIR accepts typed spec under existing closed supported set initially; remove catch-all translator assumption. Receiver/face rules remain in PlasticIR where context exists; individual dimensions and optional vectors stay in spec. No new plastic feature family in this refactor.

backend/solidcraft/translators/plastic.py: explicit exhaustive local mapping by spec type or semantic kind to native arguments; unknown spec -> BACKEND_UNSUPPORTED_OPERATION, never else-as-SnapFit. Reuse native_scalar. Keep native command type and parameter names. For Hole options, existing CounterboreIR/CountersinkIR/HoleThreadIR own dimension invariants; move option-specific receiver validation to method `validate_for(diameter, depth) -> None` on those existing specs if it eliminates repeated type checks; no new options hierarchy unless shared interface is demonstrated. Backend _hole_options mapping stays exhaustive and backend-owned. Preserve exact errors for countersink recess, counterbore depth, thread depth/modeling. No change to public Hole placement or composition beyond A.

## E3. Model roots and components — reviewed S97 design

Accepted review R5: S97 demonstrates residual duplication, but the shared helpers _place, _relative_place, _datum and _copy_occurrence already own substantial behavior. Do not rewrite ComponentIR/OccurrenceIR/PlacementIR or create a universal model-object base. Keep public Component and Occurrence wrappers where needed for return typing and docs. Only consolidate repeated behavior that has more than one real owner.

### E3.1 Concrete file and contract changes

In frontend/components/component.py introduce a private structural occurrence capability for a completed placeable owner (to_ir() -> ComponentIR | OccurrenceIR, datum() and existing public wrappers). Use it for shared helpers' internal typing rather than new public inheritance; keep Component and Occurrence classes and Assembly(Component) unchanged. The existing named Assembly and unnamed sum checks in Assembly.to_ir()/root validation remain authoritative. ChildReference is read-only and not placeable. Share default-child-datum selection for on() in _relative_place (accept child=None only for on); align still requires explicit child. Shared _place and rotation_arguments remain owners; do not extract trivial identical wrappers just for line reduction.

Add one module-level internal ordered_occurrence_roots(roots: Iterable[object], *, selected: tuple[object,...] | None = None, phase: str) -> tuple[ComponentIR | OccurrenceIR | PlacementIR,...] in frontend/components/component.py; compiler imports it. Do not add a separate roots.py forwarding module. No new public export. When selected is None, emit completed Component/Occurrence and existing PlacementIR in authoring order; ignore nonoccurrence geometry and incomplete component roots as current _relative_place does. When selected is supplied, require exact selected root membership first (INVALID_ASSEMBLY_MEMBER/model_load), convert only selected completed members, preserve original root order, include only PlacementIR whose target is selected exact intent. Never synthesize missing copy sources, support roots or placements; neutral validate_owner rejects omitted earlier source/support. Keep no configuration inference in helper.

Replace _relative_place's concrete root-conversion loop and model_compiler._assembly_objects's selected-root loop with the same helper. Keep compiler's ordinary implicit mixed geometry path, explicit root selection and configuration/import binding logic unchanged; do not convert everything to occurrences. Keep named assembly build validation and unnamed selection flattening in component.py. Preserve exact existing error phase and root chronology. No new class if protocol typing does not reduce real coupling; helper is the substantive required change.

### E3.2 Verification

Add tests to existing assembly/component/root modules: unnamed sum cannot be placed/copied, named assembly group ungrounded until explicitly placed, nested path validation, omitted linked source/support rejection, same-owner selection, selection of earlier root vs foreign, copy before/after move chronology, exact action order with selected subset, existing configuration and imported root binding. Existing public wrappers return same handle/type and retain signatures. Native checkpoint s97-assemblies plus affected configuration/parameter/presentation cases. If further S97 successors remove duplication, architect closes the corresponding task with evidence; no mandatory cosmetic rewrite.

E3 now has a concrete S97-based design, but remains conditional on approval and current-baseline reconciliation before assignment.
