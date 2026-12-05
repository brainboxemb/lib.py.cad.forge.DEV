# Change 0125 — Isolate Hole copy identity and Shell wire binding proofs

Status: test-only candidate within approved T10/T06 review, #374.
Based on actual merged S87; no modeling behavior or public API change.

## Scope and design impact

REQ-004/008/014: existing Hole composition test compares final applied
identities after operations that independently renew them. It does not
isolate copy. Add an owned frontend unit test for single and composed
copies before transforms or application, comparing neutral intent and
exact authored identities. Preserve existing composition assertions.

Existing backend Shell test binds actual names but asserts only thickness.
Add independent exact wire command, target and opening identities, inward
direction and no tangent-chain assertion; separately reject wrong/duplicate
face bindings and missing target. No new native session or expensive tests.

## Ordered work and checkpoints

1. Inspect current source and existing assertions; preserve current nodes.
2. Add focused frontend/backend unit proof; no verification markers until
   the corresponding independent VER sources are integrated.
3. Qualify static and unit; mutation-sensitive copy identity and exact wire
   values. Stage for compatible modeling milestone; no S87 snapshot change.
4. Later T06 can link reviewed proofs to functional/backend specifications.
