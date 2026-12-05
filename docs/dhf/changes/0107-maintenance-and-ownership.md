# Change 0107 — maintenance and ownership review (Step0084)

Approved by maintainer 2026-12-04; #366. Baseline S83: 18dd59b2926ea4f991f5db3cc06c491788217101,
snapshot/step0083 (4b3082df61044fca78b0135e86066cfeaff8fa42).
No modeling API change; no promotion of stable CAD source.

| Package | Scope | Acceptance |
| --- | --- | --- |
| A / P0 | Reconcile S83 acceptance; verify historical and current published evidence | Exact snapshot and build provenance; no stale S83 status |
| B / P0 | Default-branch maintenance entry point and renderer compatibility | Registered dispatch, pinned historical verification and qualified source paths; main CAD unchanged |
| C / P0 | Preserve historical contract corpus and fix obsolete build request | Explicit historical operation, no daily historical rebuild, no silent reduction |
| D / P1 | Read actual consumer evidence and reconcile tracking | Distinguish resolved use case from remaining generic limitations; no external repo writes |
| E / P2 | Audit docs and test ownership, migrate bounded source tests | Same assertions and coverage; review inventory records ownership; improve authoring/maintenance instructions |
| F | Qualify and accept S84 | Exact unchanged modeling source, required gates, accepted archive and evidence |

The maintenance entrypoint is allowed a reviewed infrastructure-only main PR
without promoting dev modeling code. Historical requalification remains
separate evidence, not a rewrite of accepted history. Keep current source
and historical tooling dependencies pinned. A live maintenance smoke test
must verify the actual remote archive; qualify a representative historical
step before claiming that route works. Preserve all native holds and scope.
Broader modeling requirements, assistant API knowledge and unresolved consumer
feature contracts remain separately scoped.

## Consumer evidence reviewed

CAD #380 merged into exp at 963bcb5a, pinned to accepted S82 source.
Focused native gate 47322436190 and catalog regression 47322885957
(11 owners, 13 variants, 90 saved edits) passed. Independent patterned
Medium STEP comparison 47324050799: 0.011754595750344207 mm maximum
deviation against 0.05 mm tolerance, volume difference below 1e-9 mm³.
Small/Large have independent volume and bounds checks, not full surface
comparisons. The exact Center Coupler blocker in #349 is resolved; generic
contour-side, cut/intersection support and symbolic angular bases remain
open. Native configuration tables remain deferred. No consumer pin is
changed in this maintenance PR.

## Test review slice

Move translation intent and round sizing to frontend ownership, split
standard plane frames into shared geometry and frontend path intent,
and move function-root authoring to source integration. Preserve all
original assertions and parameterization; adjust only the relative fixture
path and import ownership. Native inventories are untouched.

CAD exp subsequently upgraded to S83 root layout at 6c56caf3c7797807ff57bc5807419622509701fd;
its permanent CI 47327918934 passed. The Rust runtime still pins S77
b54cb6c0 with legacy paths on dev; that valid existing pin is not a failure.
Upgrade of its embedded source manifest belongs to the runtime owner.
Remote and runtime have independent active PRs; no writes to either repo.

S84 review also migrates anchors, contour transformations, named reference
collections and the simulated copy chain, and updates the authoring guide
from the older S68 header to current bounded S82 contracts. No modeling
implementation or executable API contract is altered.
