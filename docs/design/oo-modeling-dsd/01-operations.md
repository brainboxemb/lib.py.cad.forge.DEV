# A — Detailed design: generic applied operations and patterns

Status: proposed normative design for #475. All signatures in this document describe future internal code; no implementation exists as a result of this document. Paths are relative to the repository. Preserve all existing public signatures except widening the accepted source type without changing call syntax.

## A0. Contract freeze and file ownership

| File | Action and exact responsibility |
| --- | --- |
| src/forge/frontend/operations.py | New: internal operand protocol, relation input and application result |
| src/forge/frontend/authoring.py | Add non-root ownership tracking; reuse current scopes and register |
| src/forge/frontend/primitives3d/shape.py | Delegate operators; common pattern source resolver; preserve Shape constructor capture and root registration |
| src/forge/frontend/primitives3d/hole.py | Implement operand contract on existing Hole and PlacedHole; keep composition and identity behavior |
| src/forge/frontend/primitives3d/plastic.py | Implement contract and identity on existing classes; keep placement and native spec |
| src/forge/ir/operations/history.py | New: immutable lineage descriptor, receiver/dependency walk and exact selection |
| src/forge/ir/operations/origin.py | Extend SourceOperationIR with default lineage behavior; no new parallel base |
| src/forge/ir/shape.py | BooleanIR lineage, transform/copy/mirror/pattern continuity, compatibility serialization; migrate history views |
| src/forge/ir/primitives3d/hole.py, plastic.py | Native operation lineage and authored source keys |
| src/forge/frontend/features/feature.py, frontend/provenance.py, ir/configuration.py | Reuse history; keep independent eligibility and diagnostics |
| src/forge/backend/solidcraft/shell_faces.py | Reuse lineage for existing shell ancestry policy |
| src/forge/backend/solidcraft/translators/shape.py | Collect dependencies, normalize named/direct selection and explicit realization spans |
| src/forge/backend/solidcraft/backend.py | Bind validated native source features once; no new engine |
| api/modeling/features/shape-*-pattern.yml | Widen documented source contract, examples, explicit native capability limits |

Do not alter archived evidence. Existing source fixtures and `source_step` semantics are compatibility contracts; use same error code/phase and keep existing error message substring where current tests require it.

## A1. Applied operands

### A1.1 Interface

In frontend/operations.py use an internal runtime-checkable Protocol and frozen dataclass:

~~~python
class Operand(Protocol):
    def _apply_to(self, receiver: ShapeIR, relation: Relation) -> Application | NotImplementedType: ...
    def _source_key(self) -> object: ...

@dataclass(frozen=True)
class Application:
    steps: tuple[ShapeIR, ...]
    consumed: tuple[object, ...] = ()
~~~

Import NotImplementedType from types. Relation is the neutral enum in ir/operations/history.py with JOIN, CUT, INTERSECT, MODIFIER, TRANSFORM, PATTERN, COPY, MIRROR, ATTACH, ALIGN (values are lowercase names). Public operator input may use only JOIN/CUT/INTERSECT. Operand is internal; do not export it from forge/__init__.py. Protocol acceptance is not permission to load unknown external code: all application results must satisfy the typed IR invariants and exact receiver chain. The implementation uses one contract check, not a list of concrete operand classes. For an unrelated object return NotImplemented from binary operators as before.

- Shape._source_key returns self.to_ir() by identity. Shape._apply_to constructs one ShapeIR(BooleanIR(receiver,self.to_ir(),relation.value), name=receiver.name) and consumed=(self,). Require exact owner of both operands. Never register the resulting frontend Shape inside _apply_to.
- Unplaced Hole and PlasticFeature implement the protocol methods to preserve operator-specific diagnostics or NotImplemented as specified in A1.2a; _source_key rejects unplaced pattern sources with INVALID_FEATURE. They are not patternable.
- PlacedHole._source_key returns existing _identity; reject composed source selection with INVALID_FEATURE as today. For JOIN only, expand existing _application_members into steps, each HoleIR referencing immediately preceding ShapeIR. No consumed standalone roots. CUT retains INVALID_HOLE; INTERSECT returns NotImplemented; do not reinterpret + as native join. The neutral Hole operation relation is CUT.
- PlacedPlasticFeature adds _identity: object = field(default_factory=object, compare=False, repr=False) and passes it into PlasticIR.authored_source (new trailing field with same dataclass flags). Only JOIN is valid; other relations return NotImplemented per A1.2a; return one step, no consumed standalone roots. The native operation relation is JOIN for additive plastic features. Existing exact face and placement validation stays in PlasticIR.
- New operations implement the same contract; not necessarily inherit Shape.

### A1.2 Registration and ownership algorithm

Add track_owned(obj, *, support: object | None = None) to frontend/authoring.py. It is a non-root identity registration in the current AuthoringScope, no-op outside a scope, requires existing support ownership if supplied, refuses an already recorded foreign owner; records the same (object, scope) tuple used by register. Use it for placed Hole/Plastic values created through at/on and for derived placed Hole values from copy/move/rotate/compose. When attaching, pass face.owner (registered IR). For composite Hole creation verify all member owners; track new composition, and fresh generated members stay scoped to the same application. Do not register Hole/Plastic as geometry roots. Require ownership of applied operands (including placed), consumed Shapes and current receiver. Outside script scope preserve direct Python unit usage; exact IR face owner validation still applies.

In Shape add private _apply_operand(other, relation). Delegate operators using the atomic preflight/commit contract in A1.2a below. Verify every exact receiver and nonempty steps; do not register intermediate roots or mutate feature capture during preparation. Preserve existing public operator behavior.

Precondition: same owner, exact face where attached; valid relation. Postcondition: exactly the same ordered material operations and final root as before for legacy calls. Plain alias retains same source; new placement or copy has new source token; equality and repr are unaffected. A free operand belongs to its authored owner inside scripts, even though no body root exists.

### A1.2a Review R2 — atomic authoring contract (normative)

Accepted review: S97 register() removes roots and records ownership after checking configuration, while Shape.__init__ captures a Feature and registers itself earlier. The earlier sequential registration proposal is not safe. Replace that algorithm with the following transaction on the existing AuthoringScope, not a second collector.

1. Dispatch the existing operator semantics before validating a supported operand. Preserve the matrix: Shape supports +,-,&,|; Hole/PlacedHole supports + only (unplaced + raises INVALID_HOLE, - raises INVALID_HOLE with existing text, & and | return NotImplemented); PlasticFeature/PlacedPlasticFeature supports + only (unplaced + raises INVALID_PLASTIC_FEATURE; -, &, | return NotImplemented). Unrelated objects return NotImplemented. An internal operand method may return NotImplemented for unsupported relation; do not teach Shape the family list. | remains the solid-only alias via an explicit solid-union capability on Shape, not a placed-operation alias.
2. Check exact current receiver, authored source and support ownership, including every composed Hole member before generating application members. Preserve old unknown-owner policy for top-level values; new placed values are tracked at construction in active scope, no roots. Generated member identities inherit the validated composition owner; do not require them to be previously registered roots. Check consumed configured operands (including receiver) via the existing register guard factored into a pure preflight helper. No root/owner/feature changes yet.
3. Build every candidate ShapeIR in order, validate its exact preceding receiver, verify placement and all neutral invariants. A failure at member two leaves member one unregistered. Preflight active Feature capture against the complete application: zero or multiple operations are invalid under an active Feature; already captured context rejects; one eligible operation may produce a named immutable replacement through a pure prepare_capture(intent) helper. Do not assign Feature._intent until commit.
4. Allocate resulting Shape wrappers without automatic registration or capture through a private construction path (initialize the same _configuration and _intent fields, no new public constructor). For multi-member application only final wrapper is returned; record intermediate wrapper/IR ownership as before, but no intermediate root survives. Compute root replacements on the existing ordered scope: pop receiver and consumed material roots, then append final result; preserve unrelated order. Validate exact identity of all operands before mutation.
5. Commit prepared roots, ownership records and prepared feature intent together. Reuse existing scope dictionaries in place (nested owners share the owners dictionary; never replace it). If any exception escapes commit, restore original ordered roots, owners and Feature._intent from precommit snapshot, then re-raise. Outside scope, Feature capture still commits only after validation. The ordinary Shape constructor keeps its existing public behavior; refactor its capture/register path to use the same validated commit primitive where needed, not separate collectors.

Negative tests must catch the exception inside the script/active Feature and inspect root order, exact roots, owner records and Feature._intent before/after; then perform a valid operation to show the context remains usable. Cover configured receiver and configured tool; foreign placed member/support; invalid second generated member (inject deterministic invalid member in unit test); multi-member capture; previously captured context; wrong operator results. Preserve original diagnostics and phase. No native runtime is needed.

### A1.3 Class relationships

~~~text
Shape ------------------+
Hole / PlacedHole ------+--> Operand (internal structural contract)
PlasticFeature / Placed-+     | creates Application of ShapeIR snapshots
                              v
ShapeIR --geometry--> BooleanIR / HoleIR / PlasticIR / ...
BooleanIR -----------> AuthoredOriginIR (existing)
SourceOperationIR ---> AuthoredOriginIR (existing)
HoleIR, PlasticIR, transforms, patterns, modifiers -> SourceOperationIR
~~~

The operand is authoring behavior; the neutral IR is data plus its own semantic relationships. No frontend reference in IR.

### A1.4 Neutral lineage and identity

In ir/operations/history.py define Continuity enum (SAME, BOUNDARY), frozen Lineage:

~~~python
@dataclass(frozen=True)
class Lineage:
    receiver: ShapeIR
    tools: tuple[ShapeIR, ...] = ()
    source_keys: tuple[object, ...] = field(default=(), compare=False, repr=False)
    relation: Relation = Relation.MODIFIER
    continuity: Continuity = Continuity.SAME
~~~

Use TYPE_CHECKING for ShapeIR. Extend AuthoredOriginIR with lineage() -> Lineage | None, default None. SourceOperationIR implements lineage() returning its source, modifier relation, SAME. Override relation and continuity only where behavior differs. The generic walker makes one check for AuthoredOriginIR, never a concrete operation list. Existing geometry validation can remain closed during A; do not broaden supported root geometry just to add a test subclass. Remove repeated history type lists from callers, not valid input guards.

| Node | lineage() |
| --- | --- |
| BooleanIR | left; tools=(right,); source_keys=(right,); relation based on operation; SAME |
| HoleIR | source; key=authored_source if present; CUT; SAME |
| PlasticIR | source; key=authored_source if present; JOIN; SAME |
| EdgeModifierIR/ShellIR | source; MODIFIER; SAME |
| BodyMoveIR/BodyRotateIR/BodyRenameIR | source; TRANSFORM; SAME |
| BodyPatternIR | source; PATTERN; SAME for selected feature, BOUNDARY for whole body |
| BodyCopyIR/BodyMirrorIR | source; COPY/MIRROR; BOUNDARY |
| AttachmentIR/AlignmentIR | child.owner; target.owner as dependency; ATTACH/ALIGN; BOUNDARY |
| Root primitive, ExtrudeIR, RevolveIR, LoftIR | None; sketch/profile dependencies still handled by their existing owners |

Attachment/alignment need not inherit AuthoredOriginIR if already implementing independent frame behavior; add the existing base only if its origin contract is satisfied, otherwise a separate small LineageProvider protocol with explicit lineage() is used by the walker. Freeze this choice on the accepted S97 baseline; do not change origin semantics to force inheritance. A boundary node itself is visible; receiver_history does not walk past it. Legacy contour lookup may explicitly cross Copy/Mirror because it asks for authored contour source, not a pattern seed. Keep this policy separate.

Functions (all return exact ShapeIR objects, never copies):
- lineage_of(node: ShapeIR) -> Lineage | None
- receiver_history(node: ShapeIR) -> Iterator[ShapeIR]: newest first, yield current if it has lineage; stop after boundary; stop at root. Use id-based seen and raise INVALID_FEATURE/model_definition on cycle. Do not yield tool histories.
- material_dependencies(node: ShapeIR) -> tuple[ShapeIR,...]: receiver then tools for explicit lineage; no recursive call; all material branches available even at boundary. Existing sketch/path/component dependency handling remains in its owner (not a universal graph scanner).
- resolve_applied(receiver: ShapeIR, source_key: object) -> ShapeIR: collect history matches if node is source_key or any key is source_key. Only candidates in A1.4a's explicit eligibility matrix (exact source or exact eligible operation result). Exactly one or INVALID_FEATURE. Preserve legacy error substring “exactly one applied cut” for old cut tests or explicitly review diagnostic updates without weakening assertions.
- history_offset(receiver, target) -> int and at_history_offset(receiver, offset) -> ShapeIR: offset 0 immediate receiver; use same walk, require nonnegative exact int (not bool), reject boundary/unreachable/root and non-eligible source. No name/equality matching.

For neutral named features, eligibility remains bounded to existing Hole/cut/native revolve-join contract for naming; configuration suppression remains named cut only. Extract predicates into one owner in history.py (can_name, can_suppress), implemented through neutral relation plus existing bounded revolve predicate. Do not automatically extend configuration or naming to Boss with pattern work. `operation_names` follows existing receiver policy; `join_operands` requires pure join spine and existing operand validation. `contours` and shell source queries use lineage edges plus their explicit existing stop rules; do not turn an authored contour into a claim of surviving native topology. Tests preserve prior bounded provenance. New pattern candidate lookup is broader than legacy named feature eligibility.

### A1.4a Review R1 — explicit eligibility and compatibility

Accepted review: receiver continuity is not feature eligibility. Apply these rules in resolve_applied, named selection and backend lowering; a node being reachable is never sufficient. This table supersedes the earlier broad candidate wording.

| Existing operation | Direct selected node / operand | Cross as receiver history | Native qualification |
| --- | --- | --- | --- |
| Root primitive, standalone extrude/revolve/loft | No applied source | Root stop | Whole-body pattern remains separate |
| Boolean cut | Exact applied result or right source, one match | Yes | Preserve existing qualified cut modes, legacy indices |
| Boolean join | Exact applied result or right source, one match | Yes | Existing direct revolve; new cylinder/attached extrude required; other join forms explicit unsupported until proven |
| Boolean intersection | Never a feature seed | Yes for authored ancestry only | Pattern across intersection unsupported until proven; no implicit material equivalence |
| HoleIR | Exact result or exact member identity; composed group rejected | Yes | Preserve existing qualified modes |
| PlasticIR (Boss/Lip/Rest/SnapFit) | Exact result or placed source | Yes | Boss rectangular mandatory; others explicit unsupported until qualified |
| Shell / fillet / chamfer | Not a feature seed in A | Yes for authored ancestry | Crossing may locate earlier source but native repeat after topology change requires evidence |
| Move / rotate / rename | Not a feature seed | Yes | Crossing does not imply native placement or topology equivalence; legacy behavior retained, new cases require proof |
| Feature pattern | Not a new pattern seed in A | Yes | Repeating or crossing prior pattern not newly supported without proof |
| Whole-body pattern / copy / mirror | Not a feature seed | Stop at boundary | Whole-body mode remains distinct; do not search another copy's private history |
| Attachment / alignment | Not a feature seed | Stop at boundary | No new feature-repeat semantics |
| Component / occurrence / placement | Not a Shape feature seed | Owner boundary | No cross-definition selection |

Legacy source_step keeps contiguous Boolean/Hole history and old index ordering; no newly reachable nodes alter legacy indices. Preserve the exact existing legacy native capability and error phase. Newly reachable but unqualified source/receiver combinations fail with explicit backend_translation diagnostic rather than silently selecting a different feature. Repeated application of the same authored source: ambiguous; exact applied result selects its unique node. Alias of same source remains valid; equal separately authored source does not. Named Feature eligibility and configuration suppression remain their existing bounded contracts, independent of generic history. Use the neutral direct-revolve structural predicate described in 05-external-evidence.md; native capability belongs to adapter. Include negative selector cases for every nonseed class and boundary, and positive legacy source_step / exact applied result fixtures.

### A1.5 Serialization and selection

Keep BodyPatternIR.source_step and feature fields unchanged. Add optional trailing `operation_ref: int | None = None` (receiver-spine offset). At most one of three selectors may be set; no selector means whole-body pattern. feature_source() normalizes all three to the exact operation node. Retain the old `pattern_history` compatibility view for legacy indices: while the contiguous history is Boolean/Hole only, collect cuts newest first, then qualified native revolve joins newest first. Implement this through lineage and explicit legacy eligibility, not another traversal of arbitrary concrete classes. Stop at first node outside legacy policy. Do not silently change index order.

Shape._pattern_source returns selector values: if supplied source, resolve once by source_key. If target appears in legacy view, emit source_step with original index; otherwise emit operation_ref with offset. If named Feature supplied, resolve exact named target and retain feature string for compatibility; reject source plus feature. All four public pattern methods call this one binding helper; path remains keyword-only and retains ownership/validation. Existing `BodyPatternIR.to_dict()` keys remain unchanged; emit operation_ref only for new nonlegacy selectors. Never serialize process identity tokens. Example after Shell -> Boss -> Fillet: receiver is Fillet, Boss offset=1; emit operation_ref=1; equality of Boss spec is irrelevant. Root or boundary selection fails before backend. Keep legacy tests that assert source_step 0/1 and existing expected-ir files byte-equivalent in meaning.

### A1.6 Source selection sequence

~~~text
Shape.rectangular_pattern(source,...)
  -> operand._source_key()
  -> resolve_applied(current.to_ir(), key)
  -> exactly one applied node (or model_definition error)
  -> choose legacy index / operation_ref
  -> construct immutable BodyPatternIR
  -> Shape/register (consume current receiver only)
~~~

Foreign owner error precedes history lookup inside script. A source from a sibling branch is valid only if the exact application is shared in the current receiver spine. A tool's private prior operation is not part of receiver history. Reapplying same key twice is ambiguous; selecting exact applied result remains valid. Composed Hole source stays rejected in all four methods; existing composed-cylinder/cone tool pattern remains supported as one authored application with multiple native feature handles.

## A2. Native lowering and evidence

### A2.1 Planner changes

In existing _CopyPlan.collect, normalize any feature selector via feature_source() once and add id(exact node) to pattern_sources (including named selector); traverse material_dependencies for receiver/tool edges, preserve existing copy scheduling and nonmaterial paths. Keep one map applied_results: dict[int, tuple[int,...]]. When selected operation is realized, explicitly record its feature-producing command indices (not incidental final transform). For legacy single-command cases default to exact command known to produce feature; do not silently default unsupported operations to their final body index. Keep composed cut span in order. All indices must precede pattern and be on current target dependency chain; no foreign or consumed-source mapping. Distinguish missing native mapping from invalid authored selection: BACKEND_UNSUPPORTED_OPERATION/backend_translation.

Initial rectangular targets: direct primitive Cylinder join on plate, direct attached sketch Extrude join, and face-relative Boss on shell. Existing native primitive/through-all cut, Hole, revolve join and composed cut support remains. For other modes (linear/circular/path), use the same normalized source binding; assess native command support with existing schemas and focused probes, record each cell as qualified or explicitly unsupported, not a family-specific frontend API. For intersection, non-qualified modifier/transform-crossing, unsupported composed join, pattern-of-pattern, whole-body result as feature seed: fail closed; do not invent semantics. Preserve existing legacy named feature behavior. If mandatory targets fail in native runtime, report exact trace and do not merge A2 until architect resolves the design/capability decision.

### A2.2 Native execution sequence

~~~text
plan receiver -> native seed command -> observe feature response
  -> timeline.inspect(feature id) -> exact physical feature name
  -> BodyExecution.record_feature(seed index,name)
  -> bind PatternCommand.features from ordered seed indices
  -> solid.pattern.rectangular (or selected existing mode)
  -> validate one retained receiver, no extra bodies, correct feature identity
~~~

No native name in IR; use current S97 owner-local physical mapping. Validate feature identity is nonnegative exact int; verify inspected feature name is nonempty and owner-correct under existing policy. Observe only demanded feature identities. PatternCommand.bind_features requires distinct ordered names, matching span cardinality. A feature-mode command includes features not bodies; body mode includes bodies not features. No duplicate seed creation, no native body copy as substitute, no loop. Preserve symbolic pitch/count and native editable operation parameters.

### A2.3 Mandatory independent native models

Use tests/integration/forge/test_applied_operation_patterns_native.py (new, unique basename; primary qualification); existing native fixtures and cheap frontend/IR/backend tests in corresponding owned directories. Exact geometry and edit values in verification specification. The Raspberry Pi product remains independently consumer-owned, #452: unchanged STEP, existing wall edits and one native Boss+pattern. Do not modify the existing four-Boss test to make the new pattern pass. Native feasibility of plastic.boss pattern is not yet demonstrated; this is a gate, not a promise.
