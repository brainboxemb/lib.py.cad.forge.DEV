# Change 0040 — S17 Linked component copy

Status: approved by maintainer, 2026-12-01. Issue #93.
Prerequisite: S16 (#90) accepted and permanently qualified.

## Public contract

~~~python
from forge import Box, Component

with Component("Plate") as plate:
    Box(60, 40, 10)

second = plate.copy()
third = second.copy()
~~~

One component definition and three separate placements, not three
independently rebuilt components. The original Component retains its
initial placement from S15; copy() returns a distinct Occurrence handle.
Both the context and decorator can create the original Component.
Copying a copy retains the same definition and identifies the actual
source occurrence. Copies inherit the source occurrence's effective placement, not a reset to
origin; in S17 that placement is always identity. S18 must verify inherited
translation and rotation, independent later placement, and absolute versus
relative transforms. Component-local geometry remains location-independent.

Do not infer reuse from matching names or dimensions: two independently
authored Components are still two definitions. No deep copy, geometry
Boolean, name override, placement argument, grounding API or nesting.
Calling copy before successful completion or inside a Component/Sketch
scope must produce a structured diagnostic. Occurrence is not a Shape
and cannot participate in solid Boolean operations.

Implicit script root collection includes the source and each requested
copy in authoring order. Existing explicit model selection of Component
selects only that component's initial placement. Explicit selection
of an Occurrence alone is deferred: it needs a separate definition
without forcing an unwanted initial placement. Reject it explicitly
rather than silently adding that placement.

## Neutral IR and execution

Preserve the S15 ComponentIR local solid tree. Introduce OccurrenceIR
with an explicit reference to the source ComponentIR or OccurrenceIR.
The existing ordered ModelIR.objects list provides model-local reference
identity: source objects must already occur in the same model, checked by
object identity (not structural equality). Serialize a copy as
{type: occurrence, source: <zero-based source root index>}. The index is
a deterministic evidence reference, not a native ID or an API selector.
The definition geometry is serialized once. Reject unresolved, forward
or duplicate roots and copies of unsupported objects before native edits.
No separate graph manager, backend handles or predicted native names
in the frontend or neutral IR.

The backend retains observed component and occurrence identities as it
executes each ordered root. Copy sends a typed occurrence.copy request
using the observed source occurrence ID. Require the response to identify
the same definition and a new occurrence. No extra solid creation, no
implicit activation and no construction of native IDs. Keep the existing
component result contract for definitions; expose separate occurrence
evidence for the copy. Existing flat body results refer to created
definition bodies, not duplicated world instances. Native world
measurement may enumerate multiple placed bodies; do not confuse that
with definition ownership. Preserve diagnostics and session tracing.

## Native and production comparison

- SolidCraft 0.50.0, occurrence.copy: source occurrence or component;
  returns component and occurrence IDs, copies the selected effective
  transform. Use explicit observed occurrence ID and omit translation.
- MitCAD 0.77.0, copy_occurrence: linked copy of the same component;
  paste_new creates a different definition with copied history.
  MitCAD remains schema-only at this step, not a second qualified backend.
- Production Forge pinned 538faa7e999b5b40c111d1a7c105bbceb15c7ce5,
  ModelInstance.copy(name=None, placement=None): shares definition,
  inherits placement unless explicitly replaced, clears attachment state.
  Preserve linked-copy meaning; name/placement/attachment options
  are deferred. No full production parity claim.

## Acceptance

- Backend-free example proves original plus two distinct occurrence
  references, same definition, deterministic serialization; separate
  equal-named/equal-sized components do not accidentally deduplicate.
- Unit errors: incomplete/failed component, copy within active scope,
  unrelated/forward references and invalid Boolean use; explicit
  selection behavior.
- Scripted connector: one native component.create and solid build,
  two occurrence.copy requests bound to observed occurrence IDs,
  rejection of changed definition ID or repeated occurrence ID.
- Native: component.list shows one definition, one local body,
  three occurrences, identity transforms, root active. Save/reopen
  preserves that structure and observed geometry. Verify actual world
  instance measurement semantics and retain screenshot/model/session log.
  Overlapping copies at identity are intentional in this step.
- Public API inventory, exact tested source and evidence; all prior S16
  tests remain in the independent S17 snapshot. S1–S16 stay frozen.
- REQ-016 partial proof; no native parameter/assembly solver or kernel
  extension. S18 placement, S19 locking and S20 nesting remain separate.
