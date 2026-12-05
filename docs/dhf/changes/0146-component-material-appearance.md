# Change 0146 — Component material and appearance (proposed S93)

Status: implementation authorized by the maintainer's affirmative continuation after the explicit S93 fluent API proposal (2026-12-05 local time).
Issue #314. Baseline S92 merge cde3dd926e8703b7056789b7c7e7f2e272d76b01;
accepted repaired S92 source 6430d952e3912258f5fd3f598ea6f858137ab837 and snapshot/step0092 verified before implementation.

## Production comparison and need

Pinned production Forge 538faa7e999b5b40c111d1a7c105bbceb15c7ce5
supports body-level `with_material(name, *, density_g_cm3, color=None)`
and `with_appearance(color)` in `cadlib/src/scpf/frontend/shape.py` and
`presentation.py`. DEV already implements both, including exact native
material/appearance assignment, validation and conflict detection.
Production does not supply the proposed component-level contract, so this
is a deliberate extension rather than routine parity restoration.
The actual MFT insert at CAD exp 95f80faa8 has material and appearance
class fields and calls the body methods in build(); its accepted workaround
must remain valid until the consumer chooses to migrate.

## Public contract proposed for review

```python
from forge import Box, Material, component

PETG = Material("PETG", density_g_cm3=1.27, color="#707070")

@component
class Bracket:
    def build(self):
        return Box(20, 10, 4)

bracket = Bracket().with_material(PETG).with_appearance("#202020")
other = Bracket().with_material(Material("Aluminum prototype", density_g_cm3=2.7))
linked = bracket.copy(name="Linked")
```

Material is an immutable reusable value, with the same validated name,
density (g/cm³) and optional opaque RGB default look as existing MaterialIR.
It is not a CAD parameter, a native handle or an automatically populated
material database. Reuse the existing validator; do not duplicate it.

Component.with_material and Component.with_appearance return the same
completed component handle, selecting defaults for its directly owned
final bodies. An explicit body material or appearance takes precedence
over that respective component default; nested component definitions
keep their own assignments. Material and appearance are independent:
a color override never changes density or mass. An unassigned body remains
unassigned. Component defaults apply to all its directly owned final
bodies, not construction tools or consumed operands.

First slice: assignment after build, before placement/copy/child
references or final configuration. Reject later changes with a clear
diagnostic instead of invalidating immutable ComponentIR references or
silently changing linked occurrences. Linked copies share the definition
and therefore its selected physical material; independently built
components can select different materials. Do not expose a per-occurrence
physical material or silently make a copy independent.

Direct Component context construction may take the same optional typed
material and appearance defaults. Constructor sugar on decorated
factories, e.g. Bracket(material=PETG), needs an explicit compatibility
decision: existing classes already declare fields of that name and some
constructors accept arbitrary kwargs. Recommend starting with the fluent
form and direct context defaults; preserve all existing decorated
constructor arguments without conditional interception. A later decision
can add explicit factory options if required. Existing body signatures
remain unchanged.

## Design impact

- Keep one immutable material value/validator and extend the neutral
  component definition with optional presentation defaults. Omit unset
  fields from serialized IR. No geometry, placement, parameter, feature
  identity or native-ID changes.
- ComponentIR identity is significant: copy, placement and child paths
  retain the exact object. Do not replace it after dependent references
  exist; validate that boundary in the frontend. Preserve the underlying
  ShapeIR objects for feature/configuration references.
- Existing SolidCraftBackend._execute_components already isolates owner
  scopes and records direct final bodies; ShapeTranslator.plan_model
  returns final root indices. Bind defaults to the exact observed final
  root identities, respecting explicit annotations and preserving
  existing assignment order. Do not infer identity from display names
  or assign to consumed tools, children, or linked copies separately.
- Extend the existing material conflict preflight to component defaults
  before native edits. Reuse presentation.py's material.create/list/
  inspect/assign and appearance.assign validation; no new native
  geometry commands or parallel material manager. Validate supported
  multi-result roots by actual observed identities, failing closed if
  identity/precedence is ambiguous.
- Backend-neutral authoring, no engine dependencies in frontend/IR.
  Existing unsupported backends remain explicit.

## Ordered work and evidence (after approval)

1. Document public API examples and exact precedence, immutability and
   linkage constraints. Add cheap unit/IR cases for validation, defaults,
   construction equivalence, unchanged old calls, identity-safe
   ordering, no extra parameters, nested definitions and conflict cases.
2. Implement existing backend presentation reuse with scripted adapter
   tests for exact final-body target selection and conflict before edits.
   Cover mixed explicit/default and independent/linked definitions.
3. One batched native qualification: two small known-volume solids,
   explicit override, nested component, linked and independent parts.
   Assert physical material, calculated mass, RGB, unchanged bounds/
   volume and native occurrence/definition identity; save/reopen and
   edit a dimension, verify material/appearance and changed mass persist.
4. Update modeling reference and design log, run focused cheap gate then
   native, full exact-head and permanent acceptance; publish immutable
   snapshot/step0093. Consumer catalog migration/STEP acceptance remains
   independent. Preserve original body-level API and all existing
   qualification gates.

No material database, per-occurrence overrides, assembly joints, sheet
metal or general appearance inheritance expansion in this slice.

## S92-closeout implementation preparation

Reviewed accepted S92 source 6430d952e3912258f5fd3f598ea6f858137ab837.
Reuse existing body presentation tests and owner-local execution.

- Component.__exit__ freezes ComponentIR and registers the frontend handle.
  AuthoringScope keeps the handle, but OccurrenceIR.source, PlacementIR.target
  and ChildReference.path hold the actual immutable IR object. Replacing it
  after any of these exists invalidates identity-based owner resolution.
  Explicit external to_ir() access must also seal that revision; don't merely
  search the active scope for placements. Use the existing handle lifecycle,
  not a second registry. Preserve geometry and configuration feature identity.
- ShapeTranslator.plan_model returns ordered final root indices;
  BodyExecution.final verifies all surviving identities but flattens
  multi-result roots. In _execute_components, contiguous solid groups are
  interleaved with nested components and placements. Pass definition defaults
  into the direct solid-group execution; do not zip a flattened all-component
  body list with authored roots or repaint nested bodies. Bind defaults via
  observed per-root identities, preserving existing validation and ordering.
- Resolve material and appearance together, then assign physical material
  before the effective explicit color. Applying a default material after
  existing explicit body appearance without restoring that appearance can
  violate the already-qualified precedence contract.
- Body copies differ from linked component occurrences. The existing
  test_public_copy_material_reuse_and_saved_edit proves a native independent
  copy inherits source material and can override its look. Recommend
  preserving explicit inherited copy annotations unless overridden on the
  copy, before applying component defaults; confirm this precedence with
  the proposed public contract. Do not equate unannotated native defaults
  with explicit user assignments.
- _validate_materials currently walks annotated ShapeIR and validates
  case-insensitive material names, density and color before geometry.
  Extend the existing preflight to effective component definitions. Never
  create an unused material solely because a parent default exists. Confirm
  conflict handling for a fully shadowed default rather than silently
  relaxing authored-material conflict rules.

### Minimal additional qualification matrix

| Case | Expected independent evidence |
| --- | --- |
| Context defaults versus fluent assignment | Same neutral defaults and geometry; no extra CAD parameters. |
| Explicit body material + component appearance | Body density wins, explicit component display color only. |
| Component material + explicit body appearance | Component density wins, body display color survives. |
| Both categories in either order | Same effective assignment and native mass/color. |
| Direct final bodies separated by a nested definition | Both direct groups receive defaults; child remains independent. |
| Linked and independently built definitions | Linked occurrence shares identity/material; independent component does not. |
| Copy of explicitly annotated body | Existing native copy inheritance remains compatible. |
| Assignment after copy/placement/child reference/configure/exposed IR | Explicit diagnostic; original owner references remain valid. |
| Conflicting effective material definitions | No native geometry or material edit before rejection. |
| Saved dimension edit | Exact geometry/bounds, analytical mass and effective appearance survive reopening. |

Use one batched native fixture where possible; source and scripted tests
cover ordering/validation. Existing S69+ material creation, RGB validation,
native inheritance, body-level conflict and copy tests remain required.
The intended S93 surface, constructor compatibility and copy precedence
remain subject to specific maintainer review; this preparation does not
advance step.txt.

## Implementation decision

Use the existing immutable MaterialIR as the value; expose `Material(name, *, density_g_cm3, color=None)` as its public construction function (no duplicate class or validation). Keep the existing Shape.with_material signature. Component context accepts typed defaults; decorated factory arguments are unchanged. Resolve explicit inherited body-copy annotations before component defaults and keep authored material-name conflict checks even when a default is shadowed. No native material is created for unused defaults. Seal the completed component on first to_ir() exposure, including placement, copy, child/feature references, configuration and parent freeze. Multi-body pattern defaults are deferred if the plan cannot guarantee a single observed body per root. No changes to production or catalog.

Design-owned materials retain the existing S69 native conflict policy: a built-in material name (for example Aluminum) is not a custom material definition. The first native copy test correctly rejected that collision before geometry; use a distinct authored name. Do not weaken existing validation to pass the test.
