# Change 0037 — S15 Component context

Status: approved by maintainer, 2026-12-01. Issue #84.
Base: S14, dev 790d3022; S1–S14 passed all-step regression at 2910ab29.
No production Forge or frozen snapshot changes.

## Public contract

Introduce a single-use `Component(name: str)` context (explicit name for
this first proof). It owns independently authored local solid shapes.
The scope itself is not a Shape and does not union or move its bodies.

~~~python
from forge import Box, Component, Cylinder

with Component("Bracket") as bracket:
    Box(60, 40, 10)
    Cylinder(d=10, h=20).move(x=45)

Box(10, 10, 10).move(x=-50)
~~~

The implicit script result contains one component with two distinct
solids and a separate design-root solid. The component initially has one
placement at the identity transform. The `as` binding is optional.
`model = bracket` may explicitly select a completed Component, following
the existing explicit-model override. A component name is not a body name.
Within a component, existing Shape composition and placement retain their
local-frame meaning. Overlapping independent shapes stay independent.

Scope: named top-level components, one initial occurrence each, ordinary
solid roots and existing supported solid extrusion (including Sketch
used to construct the extrusion). Standalone planar component roots,
empty components, nested or reentered contexts, cross-owner operations
and component use as a Boolean operand are explicitly unsupported in
this first proof; report actionable errors before native execution.
No new public Occurrence operations, decorator, copy, move, grounding,
constraints, or assembly solver in S15.

## Ownership and IR

The S14 authoring collector tracks roots by object identity but does not
track owners. Add context-local ownership to the same collector, not a
second independent registry. On successful exit, freeze the ordered
solid roots of the component as `ComponentIR(name, objects: tuple[ShapeIR, ...])`
and register it as a root in the parent scope. Restore the original
authoring scope even on an exception; do not register a failed component.
Reject attempted consumption of an object authored by another owner
(including consumed operands), rather than silently copying/migrating it.
Preserve existing unscoped script collection and explicit selection
contracts. A completed Component is a reusable semantic definition value,
but S15 does not expose instancing; one implicit occurrence is created.
Do not invent native IDs, placement paths or backend objects in IR.
Add an explicit occurrence reference in S17 when reuse requires it,
rather than inventing a graph now.

## Native reference comparison (schemas, not fresh execution evidence)

| Concept | SolidCraft 0.50.0 (current S14 pin) | MitCAD 0.77.0 |
| --- | --- | --- |
| Create | component.create, parent=0, activate=true; returns component, occurrence, parent, name, grounded | create_component in active component; returns component, occurrence, name |
| Activate | component.activate, component=0 or "root" restores design | activate_component, C0 is root |
| Inspect ownership | component.list includes bodies, children, placements and active component | components query |
| Reuse | occurrence.copy places same component again | copy_occurrence shares definition; paste_new makes a new definition |
| Placement | occurrence.move accepts relative/absolute rigid motion and capture | set_occurrence_transform accepts rigid parent-relative placement |
| Lock | occurrence.ground, explicit grounded boolean | ground_occurrence, explicit grounded boolean |

Source: brainboxemb/tool.cad.reference,
reference/solidcraft/versions/0.50.0/describe and
reference/mitcad/versions/0.77.0/commands. The 0.50.0 create command
defaults to grounding the first part and not subsequent parts; S15
does not make grounding a new public contract. Inspect and retain the
observed native grounding state; choose explicit policy with S19.
The current runtime pin remains 0.50.0 / v0.3.8; do not upgrade kernels
just for this feature. MitCAD schema supports the conceptual separation,
but native execution remains SolidCraft-only in S15.

Production comparison: pinned brainboxemb/lib.py.solidcraft.forge main
538faa7e999b5b40c111d1a7c105bbceb15c7ce5, public scpf.component decorator
and frontend/model_components.py ModelDefinition/ModelInstance. Production
ModelInstance.copy creates a separate occurrence sharing its definition;
Placement is an absolute occurrence pose. Preserve that distinction.
The context API is an experimental extension, not a claim of decorator
or assembly compatibility. Decorator parity is S16, copy S17, placement
S18, lock S19, nesting S20. No changes to production code.

## Execution

Extend ModelIR root alternatives; retain existing ShapeIR and geometry
lowering. SolidCraft backend creates one native component (validate
observed component and occurrence identities), activates its scope,
executes the existing ordered shape plan for its local roots, and
restores the design root before the next top-level object. Do not model
activation as a geometry command or use component names as predicted
native IDs. Reuse typed native command classes and existing session /
connector seam; distinguish component results from body-result sets.
Use backend-local scope for body identity binding (names can recur across
owners; qualify if necessary after observing responses). Preserve
diagnostic/failure semantics: if native execution fails, stop and retain
trace; failed session is not reused. Keep Forge Engine free of concrete
component commands. Record native ownership/occurrence evidence
separately from geometric measurements; retain existing flat body
results for existing clients. Avoid inventing a generic assembly manager.

Before committing to the execution detail, run a native schema/protocol
probe via the existing qualified runner in the candidate, covering
create, active state, local bodies, root restore, and save/reopen.
Inspect whether existing measurement/screenshot queries include all
components or only the active one; adapt evidence deliberately, not by
assuming global identity. Capture actual response and validate it.

## Acceptance and impact

- IR: exact independently authored ordered tree, optional as binding,
  explicit model selection, independent sibling and root bodies, local
  Boolean and extrude intent; backend-free import. No implicit union.
- Scope: exception restoration, empty/nested/reused invalid contexts,
  cross-owner operand misuse, invalid names and component Boolean misuse.
- Scripted connector: actual typed command requests and observed
  component/occurrence IDs; root activation and separate scoped body
  binding; malformed identity and native error diagnostics.
- Native: Bracket example has exactly two component-owned bodies,
  one initial occurrence and one separate root body. Volumes 24000,
  500π (approximately 1570.796), 1000 mm³, with respective bounds
  [-30,-20,-5] to [30,20,5], [40,-5,-10] to [50,5,10],
  [-55,-5,-5] to [-45,5,5]. Verify actual component.list ownership,
  active root, identity placement, measurements and save/reopen.
  Additional example with two components and an in-component cut or
  extrusion tests local authoring/activation and no leakage.
- Publish tested Python source, neutral IR, native session log, component
  tree, native model and preview; no simulated geometry claims.
- REQ-009/014/016 partial proof; REQ-015 still not fulfilled. REQ-023
  active-step qualification only. Preserve #44: downstream operations
  on multi-body/empty results not supported; no kernel emulation.
- All existing S14 cases must pass in the independent S15 snapshot;
  S1–S14 remain frozen. No stable promotion is part of this proposal.
