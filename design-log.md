# Current design log — Step0088 (S80–S88 decisions)

Design PR #332 records the two-section contract and retained seam acceptance. Loft([foot, tip], name=None) is the initial review candidate. Keep both owner-local symbolic sketch offsets and order; consume both roots. No generic feature manager, rails, arbitrary frame or approximated slices. Dependent on provisional S79; incorporate all S79 corrections before acceptance. No qualification results claimed.

## Step0081 — test architecture

Accepted design: Change 0103, maintainer 2026-12-04. Adopt the real qualified
#356 migration (run 47301975673) in this successor snapshot. No public API
change. Preserve all remaining original native and source coverage. The
legacy native root is transitional and explicitly reported, not an exemption
from qualification. Further review must reduce duplicate native matrices only
with a concrete proof mapping. #344 is superseded and closed; CAD #380 remains the independent consumer.
The actual Forge blocker is #349, not a second Center Coupler implementation.

## Step0082 — consumer blocker and performance hold

Change 0104 / issue #349. The native Tube family and the ellipse Shell
saved-edit test are temporarily excluded by explicit maintainer direction.
See tests/integration/retired/README.md. No inherited native success claim.
Step0083 is documentation/test review after S82 acceptance.

The Step0082 candidate keeps authored Reference and native Face selection
separate. Historical cap joins and cuts lower an associative component sketch
plane on the current material receiver. Standard XY/XZ/YZ caps, exact simple
profile side extrema, literal rotated frames and matching-normal authored
unions are the bounded implementation. For a union, the current support is
the scalar maximum of both operands along the outward normal, not its first
operand's historical cap. General contour side extrema, symbolic angular
bases and current cut/intersection extrema remain open in #349. No native
configuration support is inferred. Native XZ cap save/edit/restore was
observed in run 47314200053; expanded coverage awaits current-head qualification.

Production comparison, pinned `brainboxemb/lib.py.solidcraft.forge@538faa7e999b5b40c111d1a7c105bbceb15c7ce5`:
`cadlib/src/scpf/frontend/sketch.py` exposes Sketch(on=target, parent=Anchor.TOP)
with a default largest +Z planar face, or an explicit world plane/origin
and fixed XYZ rotation. Its finite signed extrusion and symmetric extent
provide the established modeling behavior, but the syntax and owner binding
are not DEV's explicit Boolean and Reference contract. S82 preserves DEV's
existing named planes and explicit Face ambiguity, extends historical
associative owner datums without requiring manually calculated world offsets,
and does not claim production on=/parent=, sym= or exact_regions= syntax
compatibility. Shared neutral rotation mathematics already used by IR pose
is reused for rigid datum frames; no frontend, engine or backend dependency
is introduced into the IR.

## Step0083 — repository restructuring

Change 0106 / #364, approved 2026-12-04. No public modeling behavior is
changed from accepted Step0082. The production comparison remains pinned at
brainboxemb/lib.py.solidcraft.forge@538faa7e999b5b40c111d1a7c105bbceb15c7ce5;
all preserved behavior, extensions and deferred compatibility gaps from S82
remain unchanged. Source, API, examples, runtime and native inventory move
byte-for-byte to the root. The distribution name becomes the stable
`forge-dev` (import remains `forge`); the clean-install test changes only that
metadata lookup. Legacy source pins remain valid at original commit SHAs.
Archive snapshots use exact Git tree identities. Explicit historical maintenance
never replaces original accepted evidence with new or failed runs.

## Step0084 — maintenance and ownership

Change 0107 / #366. Production comparison remains pinned at
brainboxemb/lib.py.solidcraft.forge@538faa7e999b5b40c111d1a7c105bbceb15c7ce5.
No new modeling behavior, API changes or compatibility extensions; retain
all S82/S83 supported behavior, limitations and native performance holds.
Review the maintenance workflow and historical evidence resolution, then
reconcile actual consumer results and migrate bounded source-test ownership.

## Step0085 — ordinary imported constants

Change 0108 / #176; maintainer approved 2026-12-04. Preserve ordinary
Python authoring without a new public helper or import hook. Production
pin `538faa7e999b5b40c111d1a7c105bbceb15c7ce5` uses ordinary numeric
literals and role-based lowering; DEV retains its explicit unit checking
and automatic suffix behavior for selected source. The existing neutral
operand resolver now uses a known length/angle and the unitless quotient
context to assign a canonical role to an adjacent plain numeric literal.
Length-context division remains scaling. Multiplication may infer a single
otherwise ambiguous literal-divisor quotient as a ratio when the other
operand supplies the dimension. Explicit conflicting units and ambiguous
products remain rejected. No new IR/backend dependency or public export.
Ordinary imported constants use canonical mm/degrees, not name-derived
noncanonical conversions. Exact production parity of every new symbolic
function combination is not claimed. Qualified in PR #373 and permanent run
47340636279, with 392 primary native tests and three saved edits of an imported
constant pattern; extended run 47341182057 passed. Immutable S85 snapshot
c3458f1360f5f3eaba64eef70535c8489f975e6c matches the accepted source tree.

## Step0086 — composed cut feature patterns

Change 0114 / #372, maintainer approved 2026-12-04. Production pin
`538faa7e999b5b40c111d1a7c105bbceb15c7ce5` exposes multiple feature pattern
sources and its SolidCraft adapter emits an ordered native feature list.
DEV preserves the existing single authored applied-cutter source and
observed native IDs, rather than adding production's public list syntax.
For an exact selected rectangular cut of an unnamed translated union of
cylinder and cone leaves, subtract the leaves in authored order and repeat
their observed features in one native pattern. Native multi-feature saved
edits proved in 47346190505; public initial proof 47347485069. No IR changes.
Unpatterned Booleans retain their existing lowering. Mixed, named, copied
or otherwise unsupported composite tools, circular/path group patterns
and consumption of terminal body-pattern results remain outside the
qualified contract. #371 specialized hole API is not needed for this
consumer pattern; actual catalog migration remains independent.
Change 0109 / #379 is included as approved archive checkout maintenance;
no modification to S85's accepted tree or tag.

S86 accepted at 60f1be9f with permanent run 47349397571, extended run
47349850489 and exact snapshot 277493a2a3767f40f18258e15760533a69da616c.
Archive checkout plus targeted ancestry took about 3 seconds versus S85's
216.5 seconds full fetch. The independent consumer #372 remains open.

## Step0087 — shell-relative face references

Change 0119 / #327, approved continuation 2026-12-04. Production pin
`538faa7e999b5b40c111d1a7c105bbceb15c7ce5` exposes Anchor.INNER_BOTTOM for
plastic feature positioning and ordinary cardinal / explicit sketch planes.
DEV preserves its own Face versus Reference distinction and adds shell
source-relative Faces.INNER_*, OUTER_* and RIM_* plus explicit face pairs
in Edges.between. No native names in public IR; no new IR shape type.
Existing six cardinal selection semantics remain unchanged; enum iteration
now includes new values, so cardinal-only callers must use the six original
members. The native rim preserves the original exact face identity;
the inner face carries shell-generated history. Subsequent exact native
split discriminators are recognized, but multiple surviving faces fail
as ambiguous, including the O counter after engraving. No largest-area
heuristic. Reuse existing attached sketches and native edge selection.
Copy/mirror/rotation and ambiguous source planes remain unsupported;
MitCAD does not acquire shell-relative support. The isolated tray test
does not qualify actual Pi STEP parity or the S88 plastic family.


## Step0088 — native plastic features

Change 0122 / #326, approved continuation 2026-12-04. Production pin
`538faa7e999b5b40c111d1a7c105bbceb15c7ce5` supplies the four constructor
contracts and native plastic command mappings. DEV preserves their
dimensions and optional vectors but uses its own explicit
`body + feature.at(x, y, z)` receiver contract, not production
`attach(parent=Anchor.INNER_BOTTOM)` or generic feature Shapes.
PlasticIR retains the receiver and typed feature intent; the SolidCraft
adapter owns native command names and point picks. No new engine lifecycle,
feature manager, cutter body or fallback Boolean. Only literal owner-frame
XYZ placement is currently exposed; native support association after
a saved shell edit is a separate strict probe, not an accepted API claim.
No MitCAD parity, pattern support or optional additional native dimensions
are inferred. Actual Pi model migration belongs to the CAD catalog.
Focused run 47364935285 passed all four production-sized geometry and saved
dimension edit cases (79 selected native, 1095 unit, 57 integration).
Full qualification and immutable archive remain pending.

The S88 native literal four-boss probe passed in 47366348919, including
saved shell-thickness and boss-height edits. The bounded follow-up uses
Boss.on with exact shell inner-bottom lineage and observed unique point
membership in owner XY. This is not a general face-local frame API; the
native Point3 command retains its observed support association. Full public
face-relative qualification remains pending.

Public Boss.on focused proof 47368542602 at 182f0108 passed (1099 unit,
57 integration, 81 selected native): all four production features plus
both absolute and exact face-bound four-boss tray cases. The native floor
height follows 2→3→2 wall edits and boss height 4→5→4, preserving blind
bore floors and analytic volume. The existing generic Face ambiguity
contract remains unchanged; a point can select one exact coplanar descendant.
Stage separately qualified test infrastructure #388/#389/#390 and design
#381 before full exact-head qualification; exclude their build.yml files.

## Step0089 — corner radius report disposition

Change 0129 / #369. No production parity delta or library implementation
change. Native 47374598481 reproduced the same orientation failure without
mirror, in a direct whole cross and by raw native replay. The affected
constraints are tangencies. Small h-a-ro-ri = -0.8765625 mm; all three
valid positive-gap paths passed in 47375326392. The original OpenSCAD
profile uses the same insufficient independent clamps. Its prior Small
guide-wall disappearance fix concerns a different morphological opening.
Maintainer approved rejecting the report as a Forge bug. Keep focused
positive and explicit negative regressions, and hand off model correction
and Small reference/fit acceptance to CAD #408. No automatic radius clamp,
no geometry approximation, no solver guard bypass. Full S89 qualification
and archival still pending.

## Step0090 — native configurations, drives and feature suppression

Change 0134 / #399, maintainer approved three use cases 2026-12-04.
Production baseline 538faa7e999b5b40c111d1a7c105bbceb15c7ce5, existing
`configure(active, columns, rows, drives)` final-model contract and
`feature(name, suppressed=False)` scope. DEV already has a bounded
`feature(name)` context for one cut/native revolve join; this differs
from the separate modifier `operation_name` used for edge provenance.
Reuse the existing cut identity, not a second naming system. Preserve
production public row and independent drive semantics; typed model-level
IR owns intent, native name/ID binding stays in the adapter. Probe combined
rule and row activation on 0.54.1; do not assume rule switches alone apply
geometry or that linked occurrences own separate history. No new public
rule vocabulary, joint drive, configuration-axis Cartesian expansion or
implicit feature suppression of multiple commands. Other backend parity,
raw expression string unit normalization and independent linked-instance
suppression need explicit evidence; see change plan. No production code
changed in design preparation.

Native combined table/drive/suppression probe 47380002845 passed. First public
slice preserves exact Parameter and completed Feature identities on a final
Shape. Production expression strings are retained for native validation;
finite numeric cells use declared parameter units. Component references and
standalone suppression follow independently; no new naming scheme.

First public configured-body proof 47382020552 green. Component extension
keeps the existing semantic child path and native definition identity;
independent authored definitions may share semantic names without collision,
linked occurrences cannot be independently suppressed. No copied public
feature-name registry or global backend names in IR.

Actual clamp ring tests use the production native trigonometric replay and
public Path2D three-point arcs with exact direction vectors at binary states.
No symbolic sin/cos extension is silently introduced; general continuous
angle evaluation is not claimed. The independent physical clamp model remains
in the CAD catalog.

S90 focused 47385445041 green at b311b7d7 (1108 unit, 68 integration,
82 native, 184 tooling). Both direct and public binary clamp ring and
linked-occurrence proof passed. Combine fixed test-track #400 with only
qualification ownership reconciliation; full acceptance pending.

Full combined 47386966832 passed. Final evidence-link refinement binds
public configure and component feature reference examples to actual observed
native execution and geometry, rather than leaving their support status
unverified. Requalify exact head before merging.

## Step0092 — positioned and rotated sketches

Change 0143, #291 and #297. Production baseline
538faa7e999b5b40c111d1a7c105bbceb15c7ce5, Sketch(origin=, rotation=).
Restore that existing explicit frame contract using DEV's right-handed
standard bases and owner-local coordinates. Length expressions remain
symbolic; rotations are fixed finite degrees as in production. Preserve
legacy offset-only IR and all existing face/datum behavior. No public
reusable plane/mirror contract, symbolic rotation, rotated revolve, loft,
path pattern or other-backend support claimed. Native qualification pending.

S92 cheap run 47396817680 passed static/unit/integration/docs; first
two runs exposed native inventory and allowed neutral-import omissions,
both repaired without bypassing a gate. The 0.54.1 solid.mirror schema
already supports explicit plane origin and normal; a direct native
asymmetric box proof is included to avoid speculative solver research.

Focused native run 47397224004 at 39baade6 green: 1122 unit, 68 source
integration, 98 selected native. Native explicit rotated sketch origin
follows saved elevation and depth changes; independent asymmetric box
mirror across x=y exchanges exact XY bounds after reopening. Existing
standard offset and sketch frame conventions remain unchanged. The
new public reusable Plane.rotate/mirror contract remains #297, not
implemented as a hidden extension to production parity. Integrate
qualified independent test packages #407/#408/#410/#415 for the next
full acceptance boundary, preserving their source blobs and original
native inventory plus S92's two new cases. Final exact gate pending.

## Step0093 — Component presentation

Change 0146 / #314. Approved fluent defaults after build; no interception of decorated constructor fields. Production pin 538faa7e999b5b40c111d1a7c105bbceb15c7ce5 already has body presentation; keep that API and native commands unchanged. New Material construction function returns the existing immutable neutral MaterialIR. Component defaults apply to direct single-body roots only; nested definitions remain independent, linked copies share the definition. Exact body and inherited copy annotations win per category; material before explicit RGB. Seal IR before references escape. No per-occurrence material, pattern multi-body defaults or material library in this slice. Qualification pending.

## Step0094 — Boolean-generated edge references (candidate)

Change 0167 / #294. Pinned production Forge 538faa7e retains existing
body fillet/chamfer and semantic selections; S94 extends DEV's existing
S75 between/operation vocabulary with ordered named operand cardinals.
Do not infer compatibility for broader production topology or add aliases.
Keep ordinary Boolean operators, old edge selection kinds, and existing
lowering unchanged when this selector is absent. Exact operand face names
are observed only in the SolidCraft adapter, not exposed in authored IR.

Temporary scope: uninterrupted native combine-join history from an
independent named receiver and tools, including rigid copied/mirrored
operands. Direct-lowered primitive/face-extrusion joins, cut/intersection,
split lineage and intervening modifier histories are intentionally not
qualified. #302 and #349 remain independent; #317's S75 evidence survives.
No general topology manager. Reuse #429 native feasibility, require new
public integration and saved edit evidence before accepting this step.
Candidate qualification and test-track #442 delivery remain pending.

## Step0095 — production parity reconciliation and detached multi-profile cut

Change 0187 / #440, affirmative maintainer continuation after the bounded
repair proposal. S95 retains the parity-audit purpose and includes the
first internal remediation from the [consumer blocker register](docs/notes/planning/consumer-blockers.md).
No change to the following milestone order or public authoring syntax.

Production pin 538faa7e999b5b40c111d1a7c105bbceb15c7ce5 supports the
retained native targeted extrusion cut. DEV S94 had preserved a detached
SketchIR but realized disconnected regions as temporary new solids,
conflicting with its single-new-body guard. For an unnamed, unshifted
finite standard-plane detached sketch with multiple authored entities
and no sketch patterns, used directly as a cut tool without copy or
presentation/feature intent, bind its existing ExtrudeCommand to the
observed receiver. Preserve native selected profiles and symbolic plane
and distance fields. The existing applied-feature single-body guard
remains unchanged; standalone multiple bodies, named/copied/shifted
tools, general profile topology and join/intersection widening remain
outside this repair. No frontend or IR change, no extra native RPCs.

Focused S94 run 47506880571 at a1cb71a3 passed all five layers:
1190 unit, 68 integration and 76 selected native, including nine new
cheap plan cases and one new exact two-cavity save/reopen/height-depth
edit proof. Full S95 candidate carries test-track #454's exact staged
non-build payload (head 1a7f72ef; full run 47504513568, 1207 unit and
431 native) with only additive registrations and new extrusion
verification mappings. Full combined exact-head acceptance remains
required; the catalog four-bay housing proof stays independent.
#435, #436, #349, #210 and #450 are not solved by this change.
