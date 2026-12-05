# Change 0134 — Step0090 native configurations and drives

Approved scope #399, maintainer 2026-12-04. S89 accepted at 4409c898,
permanent 47378905829, immutable snapshot df3447d7247a510b156bf0d95213d50bdba689a5
with identical tree. Production pin:
brainboxemb/lib.py.solidcraft.forge@538faa7e999b5b40c111d1a7c105bbceb15c7ce5.

## Three distinct use cases

1. Native named rows with parameter columns, active Medium default.
   Small/Medium/Large alter multiple dimensions atomically in the saved document.
2. Free/Installed independent checkbox drive of one unitless Parameter.
   Actual HUB75 clamp bore = 9.6 + installed * 0.4 mm, opening =
   90 + installed * 9 deg. Same four-arc sketch/extrude, not a second body.
   Disabled drive restores active row base value on activation.
3. Native timeline suppression of one authored history operation. Actual
   panel-pin clearance is suppressed for Small/Medium, enabled Large.
   Boolean cell True means suppressed, False means enabled.

Combined rows, drives and suppressions must coexist in one saved document,
with no Python replay, alternate frozen models or zero-sized fake features.

## Production comparison and bounded public direction

Production design docs/design/api/configuration/index.md and installed.md;
models/configuration-table and configuration-child-feature; native clamp
probe configuration-installed-parameterized-clamp (46187509022).
Reuse the existing DEV feature(name) context, which already labels one
HoleIR or Boolean cut/native revolve join and binds the actual native
feature via timeline.inspect. The separate operation_name in ShapeIR is
currently modifier-specific edge provenance, not a general suppression
identity. Do not add a competing public naming mechanism.

Proposed parity example (document-level final root):

~~~python
size_mm = Parameter("size_mm", 80)
installed = Parameter("installed", 0, unit="")
body = Box(size_mm, 40, 4 + installed * 2)
with feature("panel_pin") as pin:
    body = body + Hole(d=5).on(body.top)
body.configure(
    active="Medium",
    columns=(size_mm, installed, pin),
    rows={
        "Small": (60, 0, True),
        "Medium": (80, 0, True),
        "Large": (100, 0, False),
    },
    drives={"Installed": (installed, 1)},
)
~~~

The example is a proposed contract, not an already qualified executable.
For real standalone suppression, production feature(name, suppressed=True)
is the parity extension. A Component may expose an exact local feature
by name; final-model configuration remains outside reusable build logic.
No public native config-rule objects, no joint.drive.

## Architecture / review boundaries

- Add neutral immutable configuration metadata to ModelIR, preserving existing
  geometry-only IR and serialization when absent. Existing parameter
  publication resolves declarations and units; configuration columns must
  refer to actual editable parameters, not a same-name unrelated handle.
  Keep typed parameter values distinct from boolean suppression values.
- Compiler must support explicit and implicit final root selection without
  silently dropping configuration, reject duplicate configurations, escaped
  owners and configuration inside reusable component construction. Existing
  component and occurrence ownership is authoritative.
- Bind exact authored feature identity through existing planned-command and
  observed timeline response; no native name guessing or command-offset
  arithmetic. A single authored operation that expands to multiple native
  commands is outside the initial suppression contract. Linked occurrences
  share their definition history: reject claims of independent suppression
  without an independently authored definition.
- Apply native configuration only after observing required parameters and
  feature identities; use config.configure, observed config.table targets,
  config.row, config.rule, config.activate and timeline.suppress. Check
  activation errors, active row, stored rows, rule state and geometry.
  Capture full response evidence; retain explicit diagnostics on failures.
- Production uses unit-bearing string expressions and a single checkbox
  per parameter; DEV uses typed scalar units. Start with finite canonical
  numeric cells, retain production strings only with explicit validated
  semantics; do not silently claim full compatibility before proof.
  Escalate actual public compatibility differences.
- No MitCAD claim, materials/looks/folders/joints/rule-condition DSL or
  arbitrary history groups. No new lifecycle or feature manager.

## Ordered work and checkpoints

A. Native integration: one synthetic parametric solid with named native
   cut, 3 rows, disabled/enabled rule, suppress/restore, save/reopen, change
   row while drive enabled, disable and restore the active row. Verify
   dimensions, volume, table/feature identity, and independent direct
   parameters.change vs rule reactivation semantics. Native-only tests
   use no frontend/engine. This isolates the unknown 0.54.1 interaction.
B. Frontend/IR parity contract, validation and compiler integration;
   backend translation with observed feature IDs. Tests for invalid
   column/cell counts/types/units, drive targets, ambiguity and ownership.
C. Public native table, suppression and independent drive examples;
   qualify consumer-shaped four-arc clamp and single native panel-pin
   cut, including separate reusable components and linked definition
   semantics as supported. Avoid synthetic probe as sole consumer evidence.
D. Full exact-head regression, permanent acceptance and immutable snapshot.
   Actual catalog geometry and independent STEP (0.05 mm) remain CAD track.

Reuse known production behavior rather than redesigning. Document any
unresolved API deviations before implementing them. No production Forge
or catalog edits. Parallel #374 track remains independent; Change 0134
reserved after staged Change 0133.

Native combined probe 47380002845 passed (76 selected native, 1105 unit,
59 integration). Reuse its native table and rule sequence. First implementation
slice: one final Shape, exact existing Feature handles and editable parameters,
row numbers in declared display units or nonempty expression text (production
parity, native validation). Correct the draft Hole example: DEV applies native
Hole with +, not -. Component configuration and standalone suppression remain
next work packages; do not claim those from this slice.

Standalone initial suppression uses production feature(name, suppressed=True)
for a single cut only; keep the full history, collect the observed native ID,
apply timeline.suppress at the end of its owner history and reject failing
dependencies. Native revolve joins remain nameable but suppression is not
claimed in this slice. Native face-relative Hole regression restores and
re-suppresses the saved feature without rerunning Python.

Public final-body rows/drives/cut columns passed 47382020552 (1107 unit,
65 source integration, 77 selected native). Extend the existing final-model
contract to Component.configure and exact Component/Occurrence/ChildReference
feature(name) lookup. Neutral column identity is the actual definition's
ShapeIR, serialized with owner-local structural indices; linked occurrences
resolve the same definition and duplicate columns are rejected. Adapter binds
exact authored target to observed feature ID/name, verifies name lookup returns
that ID, and configures after returning to root. Separate independent child
definitions can use the same semantic feature name. Native proof pending.

Free/Installed consumer-shaped ring proof: retain production native trig
command sequence as direct backend test; the public Path2D uses exact
three-point arcs and exact direction vectors at installed=0/1 only. Current
production and DEV cadmath lack symbolic sin/cos. Do not invent a public trig
extension during S90 or claim continuous interpolation. Native angle and bore
are independently measured via analytic ring volume, bounds and radii at both
supported binary states. The real clamp's additional slot/dovetail features
remain CAD consumer acceptance.

Component independent-child native proof 47383522341 green (79 selected
native); source examples for Component.configure and three feature lookup
forms passed. Initial native Hole suppression also passed 47382515904.
Strengthen table observation to compare stored cell expressions and rule
payloads, not only names; invalid row shape and discarded configuration tests
are additive. Clamp ring proofs pending.

Exact focused head b311b7d7 passed 47385445041: 1108 unit, 68 integration,
82 native, 184 tooling. Both actual clamp ring paths and linked occurrence
configuration passed, including analytic volumes, bounds and radii at binary
states. Native table comparison includes exact target identities and stored
cell/rule values, excluding only native-added length_unit metadata. The
full test-track bundle #400 at 986cedb9 is incorporated without build.yml;
qualification.yml retains S90 additions and removes only legacy ownership
of the two migrated Fillet/Chamfer files. Full combined acceptance required.
Maintainer approved S91–S98 execution order on 2026-12-04; see plan.

Combined ready full run 47386966832 on dfe972e8 passed 1112 unit,
68 integration, 418 primary native and 207 tooling; native wall 92.2 s.
Complete native API evidence links before acceptance: use exact configured
body and component examples, persist matching execution/geometry evidence,
and observe the actual shared definition/occurrence tree across row changes.
This adds a size-only example regression, not another public API.
