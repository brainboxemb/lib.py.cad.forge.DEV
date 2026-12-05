# Change 0130 — Edge modifier test ownership and fixtures

Status: bounded T04/T09 migration under the approved #374 program.
Base: merged S88 0b9c1877f2238d093aa5161864de3a7c914bed23. S89 #395
owns Change 0129 and the radius/mirror modeling work. Do not edit that branch
or merge onto frozen S88.

## Scope and design impact

REQ-004/008/023/024. Fillet and Chamfer native tests exercise the full Forge
chain, not just neutral adapter IR. Move the two existing modules from
native_legacy to integration/forge, with reviewed Given/When/Then contracts.
Reuse native_case/native_query, the shared Forge session lifecycle and
snapshot_examples. Preserve module basenames, test functions/parameters,
independent numerical expectations, assertions, saved models and wire
evidence filenames. Remove only the two legacy entries from qualification.yml;
primary membership and model collection membership remain unchanged.

## Checkpoints

1. Inspect both modules, fixtures and actual primary inventory. Confirm no
   current modeling or T06 edits to their bodies. Do not move unrelated
   edge-lineage or sketch tests.
2. Migrate the two modules and their fixtures. Compare normalized test
   bodies/assertions with S88, mapping paths explicitly; do not treat a
   different node path as a deleted test.
3. Run focused static and native edges qualification. Validate collection
   and JUnit identity mapping, per-phase traces and actual independent
   geometry results. Full primary qualification before integration.
4. Stage for a compatible modeling milestone. Reconcile only the two legacy
   removals with S89's updated qualification.yml, never replace that file
   blindly. No change to public APIs, production source, gate or runtime.

No extra native cases or CAD sessions are planned. More trace capture on
failure is intentional; the existing shared lifecycle is the sole owner.
