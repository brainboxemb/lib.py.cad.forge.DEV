# Change 0104 — associative cardinal datum support (Step0082)

Approved continuation by maintainer 2026-12-04: prioritize consumer blocker
#349 (CAD #380), temporarily disable the suspect Tube native family and
ellipse Shell regression, then reserve Step0083 for documentation/review.
Do not resurrect the superseded Center Coupler Forge prototype.

## Contract and design impact

Keep Reference (semantic authored datum) separate from Face (unique observed
topology selector). A reference retains its immutable authored owner; later
protrusions on the receiver must not change a historical datum. The current
body's cardinal datum must describe that body's own support, not silently
reuse its first operand. Explicit ambiguous Face diagnostics are unchanged.

First implement the consumer-critical cap route: standard XY/XZ/YZ extrusions,
positive/negative/symmetric/interval extent, symbolic offset/thickness and
relative translation. The two cap normals are the corresponding world cardinal
directions of an unrotated standard sketch. Tangents follow the existing
cardinal convention. Build a neutral scalar origin and rigid basis; lower
the origin as native expressions in a component sketch plane. Validate actual
native frame, join/cut the current receiver, and never reconstruct an old body
or select an arbitrary current face. Historical reference owners must belong
to the exact untransformed left material history for direct finite join/cut.
Existing primitive and unique Face paths remain intact.

This first slice does NOT implement arbitrary contour side extrema, rotated
owners, or general composite current-body support. Keep #349 open until all
its requested cases and consumer qualification pass. Do not silently use a
bounding box measured at initial values as a symbolic datum. Separate unit
and native integration proof, including native save/edit/restore.

## Bounded follow-through for package F

Use the existing authored cardinal basis. For a finite unpatterned extrusion
of one rectangle, rounded rectangle or circle, a side support is the exact
projected profile extremum; its tangential coordinates remain the projection
of the original sketch origin, matching the cap convention. Retain the
profile position and dimension expressions. Do not infer the extrema of
arbitrary contours, selected regions or patterned profiles from initial
coordinates. For a literal rigid rotation of a supported extrusion datum,
rotate its complete frame about the existing authored body pivot; preserve
scalar origins and reject symbolic angular orientation until native associative
basis expressions are proven. For an extrusion-derived union of operands with exact matching support normals,
use the symbolic maximum of both projected material extrema, keeping the left
authored tangent coordinates. A finite guide on an authored extrusion datum
may supply a cap even when its contour is patterned. A join with a Box uses
its exact authored support. General cut/intersection extrema still require
proof; do not inherit an extremum from the left operand. No new public syntax.

## Temporary test hold

The maintainer explicitly authorizes switching off the native Tube family
and the slow true-offset ellipse Shell test. Preserve them in the excluded
inventory with a performance-hold explanation, not a deletion or a pass.
Source API, unit and other Shell coverage stay active. Native documentation
evidence for held cases must not be inherited or fabricated; report not
verified for S82 if no native result is produced. Diagnose RPC/kernel timings
and re-enable only after the performance cause is understood. Preserve S81.

## Ordering

S82 consumer blocker and temporary test hold first; S83 documentation/test
review next, after S82 acceptance. Keep consumer #380 independent and provide
an exact accepted revision only when qualified. No production Forge changes.

## Implementation plan and checkpoints

Use the existing branch build.yml (static, unit, integration); final ci.yml
qualification is separate. Work packages are dependencies, not mandatory
CI pauses. Continue independent work while GitHub checks run.

| Package | Work | Evidence / completion criterion | Status |
| --- | --- | --- | --- |
| A | Inspect #349 and CAD #380; establish S82 scope | Approved contract and consumer scenarios identified | Design recorded |
| B | Create successor and temporary performance hold | Exact excluded inventory; source tests retained; honest documentation evidence | Implemented, not qualified |
| C | Neutral standard-plane cap derivation | Signed/interval/translated symbolic extent and unsupported-side unit tests | Focused run 47314200053 passed |
| D | Backend datum lowering and historical receiver binding | Direct IR translation tests; no arbitrary face selection or recreated history | Focused run 47314200053 passed |
| E | Native public integration | Actual cap frames, finite joins/cuts, save/edit/restore, measured volume | XZ passed 47314200053; XY/YZ candidate added |
| F | Remaining #349 requirements | Exact side, rotation and current-union support; no fabricated material extrema | Bounded candidate; native qualification pending; general cuts/contours open |
| G | Final qualification and publication | Current-head full required gates, explicit performance exclusions, permanent accepted evidence | Pending |
| H | Consumer handoff | Exact accepted revision and remaining blockers; consumer qualification required before closing #349 | Pending |

While source checks for C/D run, implement their independent test contracts,
review E/F against the consumer and check documentation evidence handling.
Do not treat a green draft as acceptance or wait for it before writing tests.
S83 documentation improvement remains a separate successor after S82.
