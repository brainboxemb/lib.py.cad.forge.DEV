# Trusted Pages publication — integration boundary

Status: implementation plan under the approved specification/Pages direction
(#374, #381). Do not merge a stable-lane change without normal review.
Observed 2026-12-04: the trusted Pages deployment workflow checks out main,
not dev. Main has the pre-specification renderer, byte-identical to S87's
pre-pilot renderer. Merely integrating #388 into dev or claiming the shared
PR preview slot will therefore NOT display the new specifications.

## Scope

Follow the infrastructure-only precedent #368 (main remains stable S1).
Prepare a separate read-only renderer backport to main after exact pilot
qualification; copy only the reviewed Pages generator, normalized modeling
renderer and independent synthetic renderer tests. Do not copy CAD source,
API YAML, test marker/runner code, candidate-preview artifact workflow,
step.txt, release policy, branch protections or dev build configuration.

## Ordered checkpoints

1. Confirm main renderer files match the pre-pilot base, and identify the
   exact qualified dev candidate source and artifact. No stale overwrites.
2. Build an infrastructure-only main PR with pure renderer tests for
   missing/historical data, exact source and stale verification evidence,
   combined API/functional/backend/verification content and navigation.
3. Qualify against main's existing stable S1 gates and existing historical
   Pages render. Do not require a CAD runtime for the renderer.
4. Integrate the test-track package into a compatible new modeling milestone
   through dev, qualify and publish accepted source-bound evidence normally.
5. After review and stable-renderer acceptance, existing main Pages deployment
   can render dev and historical specification data. Inspect the live
   `/dev/specifications/` and version-specific routes and links. Shared PR
   output remains governed by its exclusive claim; do not claim it merely
   to work around an old trusted renderer.

No claim of a live page is valid until deployment and route inspection.
