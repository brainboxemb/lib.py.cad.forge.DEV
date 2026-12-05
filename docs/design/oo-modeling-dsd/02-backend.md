# B/C — Detailed design: backend operation ownership and response contracts

Status: proposed design; start only after A and accepted S97 identity integration. No frontend/public API changes in these packages. The first extraction is behavior-preserving; do not mix it with expanded native capability.

## B. Planner

### B1. File layout and interface

Retain backend/solidcraft/translators/shape.py (ShapeTranslator and existing copy/dependency traversal coordinator). Extract backend/solidcraft/translators/plan.py (PlannedCommand, AttachmentPlan, JoinEdgePlan and new PlannedResult, PlanContext protocol). Re-export existing imported names from shape.py for internal compatibility; preserve class fields and construction order. New cohesive modules in the same directory: patterns.py, modifiers.py, booleans.py, transforms.py. Reuse extrude.py, revolve.py, loft.py and existing primitives3d/*; do not duplicate translators.

~~~python
@dataclass(frozen=True)
class PlannedResult:
    body_index: int
    feature_indices: tuple[int, ...] = ()

class PlanContext(Protocol):
    def realize(self, shape: ShapeIR, parent: XYZ) -> int: ...
    def apply(self, shape: ShapeIR, parent: XYZ, operation: str,
              target: int) -> PlannedResult: ...
    def emit(self, step: PlannedCommand) -> int: ...
    def step(self, index: int) -> PlannedCommand: ...
    def feature_indices(self, node: ShapeIR) -> tuple[int, ...]: ...
    def is_demanded(self, node: ShapeIR) -> bool: ...
    def is_copy_dependency(self, node: ShapeIR) -> bool: ...

class OperationLowering(Protocol):
    def plan(self, node: ShapeIR, parent: XYZ,
             context: PlanContext) -> PlannedResult: ...
~~~

PlanContext is a narrow view of ShapeTranslator's current per-plan command/copy state; implement as private _PlanContext in shape.py, no persistent/global registry, no backend session. emit appends exactly one step and returns its index; all target/tool/dependency indices must refer to earlier commands. step returns existing immutable planned value. feature_indices returns demanded ordered span (empty if not available); no native calls. Keep mutable list and _CopyPlan state in coordinator. During extraction preserve current coordinate accumulation and copy scheduling; the context must not realize a subtree twice. Additional access required for named-edge/attachment planning stays as explicit narrow methods on context only after review, not a bag of mutable dicts.

### B2. Lowering ownership and dispatch

| Owner | Existing code moved | Output contract |
| --- | --- | --- |
| patterns.py / PatternLowering | BodyPatternIR branch in _realize_geometry | One PatternCommand with exact ordered feature_sources or body mode |
| modifiers.py / ModifierLowering | HoleIR, PlasticIR, ShellIR, EdgeModifierIR branches | One or ordered modifier commands, same receiving body; preserve face and named-edge requests |
| booleans.py / BooleanLowering | BooleanIR and _apply direct vs composite paths, composed cut branch | Exact receiver/tool ordering, direct native join/cut or qualified combine, explicit feature span |
| transforms.py / TransformLowering | BodyMoveIR, BodyRotateIR, BodyRenameIR, BodyMirrorIR branches | Preserve current move/rotate/rename/mirror/remove order and feature span |
| extrude/revolve/loft existing modules | Standalone sketch-derived lowering | Existing sketch plans and command, optional move kept separate |
| shape.py | root traversal, copy scheduling, attachment plans, presentation/naming metadata, shared dependency handling | No per-operation native argument construction except existing not-yet-extracted family during migration |

Use explicit instance-local mapping from neutral IR type to lowering (analogous to existing PrimitiveTranslator map). Several types can share a family object. No registry discovery/import side effects. One adapter dispatch is fine; family can distinguish genuinely different native commands locally. Primitive/attachment direct capability decision belongs to adapter's primitive translator lookup, not exclusion list of every known composite. If direct tool lowering is unsupported, use existing qualified realize-and-combine path only where valid; never silently change native pattern semantics. If no lowering registered, BACKEND_UNSUPPORTED_OPERATION/backend_translation.

### B3. Planner sequence and task order

~~~text
ShapeTranslator.plan_model
  -> collect existing roots, copies, demanded authored sources
  -> realize(node) / exact memoized copy dependency
  -> select lowering (one local dispatch)
  -> lowering calls context.realize/apply for earlier dependencies
  -> emits typed commands and returns PlannedResult
  -> coordinator applies existing presentation/name/config metadata
  -> record demanded feature span and schedule copies
  -> return same plan and root indices
~~~

1. Extract plan values and context; no behavior change. Compare command plans before/after, including optional preparation metadata.
2. Extract patterns; prove direct/named/whole-body and composed source plans identical.
3. Extract modifiers; compare native support selectors and edge provenance requests.
4. Extract transforms and Boolean lowering; keep existing direct vs temporary tool semantics, mirror/remove adjacency, copy liveness and symbolic dimensions.
5. Extract standalone sketch-derived lowering into existing files only as needed. Keep no unrelated wrapper. Remove old branches only after equivalent tests pass.
6. Re-run full regression. If any existing plan changes beyond approved internal representation, document and require separate design review.

Do not convert every five-line branch into a class. A family owner is the unit of cohesion; small pure helper functions remain appropriate. No new native call in a translator. No commands skipped because no name is requested.

## C. Native execution

### C1. File layout and values

New backend/solidcraft/results.py: pure normalization/validation of native response and body/feature effects. backend/solidcraft/backend.py retains session lifecycle and ordered coordinator. backend/execution.py BodyExecution remains shared neutral bookkeeping; extend only as necessary to commit validated transitions atomically, no SolidCraft schema there. Native Command subclasses remain serialization/binding owners; add a result-effect method only on solid command family where there is common behavior, not on all sketch/session commands.

~~~python
class Effect(Enum):
    NEW = "new"
    UPDATE = "update"
    COMBINE = "combine"
    COPY = "copy"
    BODY_PATTERN = "body_pattern"
    FEATURE_PATTERN = "feature_pattern"
    RENAME = "rename"
    REMOVE = "remove"

@dataclass(frozen=True)
class BodyResponse:
    bodies: tuple[str,...]
    created: tuple[str,...]
    changed: tuple[str,...]
    removed: tuple[str,...]
    feature: int | None

@dataclass(frozen=True)
class ResultContract:
    effect: Effect
    count: int = 1
    require_changed: bool = False
    require_feature: bool = False

@dataclass(frozen=True)
class ValidatedTransition:
    identities: tuple[str,...]
    consumed: tuple[str,...]
    feature: int | None
~~~

Functions in results.py:
`normalize_response(payload: Mapping[str,Any]) -> BodyResponse` validates list types, distinct nonempty names and optional feature type (exact nonnegative int, not bool). Some commands have a distinct response shape (rename); normalize via an explicit rename adapter using existing observed fields rather than synthesizing absent native evidence.
`validate_transition(contract, response, *, target: str|None, tool: str|None, live: frozenset[str], expected_name: str|None=None, dependent: str|None=None) -> ValidatedTransition` is pure. No mutation/query. All error paths retain BACKEND_INVALID_RESPONSE/backend_execution and evidence. Preserve current special align/rename response checks and mirror-removal exception; the current accepted S97 native physical name must be supplied, not raw authored label.

### C2. Effect rules

| Effect | Result identity / consumed | Required native evidence |
| --- | --- | --- |
| NEW | one newly observed body; consumes none | one created, no changed/removed; no collision |
| UPDATE | same target; bookkeeping consumes then re-records target | no unrelated changed/removed/new; require changed=[target] for Hole/Plastic/Shell/edge/Align as existing contract; exact operation-specific exceptions preserved |
| COMBINE | target and qualified created outputs per existing Boolean contract; target/tool consumed in ledger | tool removed; only target/tool allowed removal, only target allowed changed; preserve current bounded split behavior; join exact receiver check retained |
| COPY | observed created bodies only; consumes none | exact count, original live, no unrelated changes; native Mirror/Copy rules preserved |
| BODY_PATTERN | target plus count-1 distinct new bodies; ledger consumes/re-records target | original-inclusive count; no unrelated removals |
| FEATURE_PATTERN | target; ledger consumes/re-records target | one receiver, no unrelated bodies, feature identity, previously bound source names |
| RENAME | new physical handle; consumes old | response body/name exactly expected, no collision; retain S97 local mapping |
| REMOVE | no result; consumes exact target | removed=[target], no created; only immediately preceding proven mirror survivor may be changed |

Do not require every command to return feature ID if baseline does not; demanded named/pattern source always requires one. Document exact native response exception if baseline uses different body list scope (document may contain other component bodies). Validate live owner bodies are accounted for; do not require global list equality with owner-local set or assume all global bodies belong to this operation. Preserve strict rejection of unexplained identities and no new tolerance. For split behavior, use baseline contract; do not tighten or loosen silently. ResultContract may be constructed by a small explicit adapter-local mapping per command family in results.py during migration; once stable, move invariant effect declarations to command owners if this reduces duplicated knowledge. No mandatory command inheritance migration.

### C2a Review R4 — S97 native owner evidence (normative)

Accepted review: the pure validator cannot issue component.list. The accepted S97 behavior is the mandatory baseline, including #473. Keep authored label, requested physical command name, observed physical result and native owner distinct. Extend validation input with completed-group names and optional native owner. The pure result returns a proposed transition plus an optional required owner-check request (owner, observed body); it is not permission to record state.

| Case | Exact S97 policy |
| --- | --- |
| Standalone explicitly named NEW/COPY/MIRROR | Exact expected physical result, otherwise reject; never use component fallback |
| Component NEW/COPY/MIRROR with requested name mismatch | Exactly one observed result, no collision with completed groups/live foreign bodies; request owner evidence |
| Component applied named operation with mismatch | Result must be the exact existing target; no owner query solely for name mismatch |
| RENAME | Native response body must equal old target and response name exactly the command physical name; reject live/completed collision; no fallback owner query |
| Any result | Reject identities intersecting _completed_body_names, before local record |

Executor performs existing _verify_native_body_owner only for the required check. Normalize component.list observations in the SolidCraft adapter; require the sole matching body membership to identify exactly the expected native owner. Missing/ambiguous/wrong-owner evidence rejects. Pure validation of owner evidence can be a separate function; it cannot invent evidence. Only after body transition, demanded feature identity and owner evidence pass may BodyExecution record local state. No new query for matching names, standalone, rename or unchanged applied operations. Keep existing session poison/trace behavior and accepted physical-name reservation. The four accepted extrude/copy/mirror/rename regressions remain mandatory; add pure scripted cases for wrong/absent/duplicate owner membership, completed-group collision, standalone mismatch, valid fallback, and exact query count. Do not use raw native names as logical authored identity.

### C3. Preparation and commit algorithm

1. Resolve exact live target/tool and demanded feature handles from BodyExecution. Failure before native call must not change state.
2. Existing preparation binds sketches/face/path/edge selectors. Keep current queries and associative support; move focused preparation to existing owner modules only after response extraction. Do not move into IR.
3. Execute once; retain raw response and trace.
4. Normalize and validate full effect, physical names, feature requirements and existing operation-specific checks. Only then record body transition and feature map; if demanded timeline.inspect fails, do not mark successful operation.
5. Commit local state in the existing ordering (record_feature currently precedes record); prevalidate both, or use one existing-owner commit method ensuring no partially recorded transition on local validation failure.
6. Apply demanded presentation/topology/configuration operations using validated handles. Failure stops subsequent operations; no undo or transaction promised. Native runtime may already have mutated the document; preserve accepted session failure/recovery behavior and trace.

Sequence: planner -> executor -> runtime -> results validator -> BodyExecution -> demanded evidence. Result validation is pure; native side effects only in executor. Never retry a failed mutation automatically.

### C4. Task order

C1 extract existing _result_bodies validation unchanged and add pure test matrix. C2 migrate command-specific response branches one family at a time; normalize only proven response schemas. C3 move repeated feature ID validation and effect state recording into the contract; preserve S97 physical name checks. C4 simplify preparation only where proven duplicated; retain native query count/order for unchanged models. Do not replace current native execution layer wholesale. Run existing backend unit/scripted tests, copy/mirror/component local identity and pattern saved-edit regressions. Use exact baseline traces rather than comparing wall time alone.

## Review stop conditions

A new operation must need one lowering owner and its actual native command/effect contract, not edits to unrelated geometry cases. If this requires a new generic framework, stop and request architecture review. If S97 changes the concrete native identity or response shape, architect reconciles this DSD before assignment. No weakening of validation or dropping evidence to obtain green CI.
