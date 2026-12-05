# Change 0114 — Step0086 composed cut patterns

Maintainer approved continuation 2026-12-04; #372, related #371.
Integrate verified Change 0109 / #379 before final acceptance; S85 remains frozen.

## Design and ordered work

1. Prove native rectangular pattern of two direct cut features with exact
   cylinder/frustum geometry and saved count/pitch/depth edits. Do not assume
   kernel support for Combine or dynamic body-pattern consumption.
2. If proven, reuse the existing public applied-cutter identity and primitive
   lowering, retaining exact ordered native feature identities for the selected
   cut union. Only distribute a cut over a union when the supported leaves and
   placements permit exact lowering. Preserve unrelated Boolean semantics,
   named/copy/presentation ownership and existing rejection boundaries.
3. Add focused source tests for command order, exact selection, unsupported
   cases and one public native saved-edit case. Keep existing APIs and neutral
   IR where possible. Production reference pin
   538faa7e999b5b40c111d1a7c105bbceb15c7ce5; inspect multi-feature pattern
   behavior, not a new special Hole constructor.
4. Qualify full exact head on dev target, then publish and archive new S86
   with the optimized checkout. Verify immutable tags and measure actual archive.
   Consumer migration is independent; keep existing revolve-cut fallback.

Native evidence must prove one closed body, exact volume, conical and flat
floor geometry and symbolic count changes (80/60/100/80 consumer equivalent).
No separate public feature API, Python loop of repeated instances or
approximation. If direct primitive patterns are rejected by the backend,
record the exact response and investigate native supported alternatives before
changing public semantics. No broad claim for mixed Boolean tools.

## Native feasibility checkpoint

Run [47346190505](https://github.com/brainboxemb/lib.py.cad.forge.DEV/actions/runs/47346190505)
passed 76 selected native cases, including the direct cylinder/frustum
multi-feature rectangular pattern probe and reopening/count/pitch/depth edits.
SolidCraft 0.54.1 supports this exact native strategy. Production reference
`cadlib/src/scpf/backends/solidcraft/features.py` already emits an ordered
list of native feature names and explicitly maps solid.cylinder and solid.cone
to their feature names. DEV will instead reuse its observed feature identities.
Retain existing neutral applied-cut identity; extend only the private native
pattern command from one feature to an ordered tuple.

Restrict initial composition to a selected rectangular cut of an unnamed
union of cylinder/cone leaves with relative placements, including symbolic
moves. Distribute subtraction only for this exact pattern target. No global
Boolean rewrite, no named/copied/presented tool ownership changes, no change to
terminal body patterns. Reject unsupported group kinds before executing CAD.
Replace the probe with a public regression of the same persisted geometry
after implementation, rather than count it as a second permanent native model.

Earlier focused runs 47345723500 and 47345878376 failed respectively at
formatting and inherited collection inventory (S85 imported constants case
missing from model-collections.yml). Corrected both without disabling guards.

## Public implementation checkpoint

Focused run [47347485069](https://github.com/brainboxemb/lib.py.cad.forge.DEV/actions/runs/47347485069)
passed public composed cutter placement, saved symbolic count/pitch/depth,
exact cylinder/cone/floor geometry and observed feature group identity.
All 76 selected native cases, 1087 unit, 57 source integration passed.
Extend the same retained native case to the consumer's four sequential grids,
80/60/100/80 size-derived counts, signed directions and independent floor
measurements before final acceptance. The simplified plate isolates the public
contract; it is not the actual Center Coupler STEP comparison.

Four-grid public regression passed focused run [47348242810](https://github.com/brainboxemb/lib.py.cad.forge.DEV/actions/runs/47348242810): 76 native cases (36.2 s backend), 1087 unit tests, 57 source integration tests. One closed plate, four ordered two-feature native patterns, 16/8/24/16 holes after save/reopen and 80/60/100/80 edits, exact measured geometry. No special public Hole API or repeated Python instances. Actual catalog consumer verification remains separate.

Coordinated Change 0115 / #384: incorporate active-root collection completeness guard and additional collection membership for imported constants; keep the S86 branch-local build request and new composed-pattern collection. Both new regressions also belong to pattern and parameter selections.
