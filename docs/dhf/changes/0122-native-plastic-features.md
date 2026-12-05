# Change 0122 — Step0088 native plastic features

Approved continuation 2026-12-04; #326. S87 accepted at abb0397c,
snapshot/step0087 e31effb4; permanent 47359175427 passed.
One implementation step for Boss, Lip, Rest and SnapFit.

## Scope and ordered plan

Production baseline brainboxemb/lib.py.solidcraft.forge@
538faa7e999b5b40c111d1a7c105bbceb15c7ce5, frontend/features.py,
ir/features.py, backends/solidcraft/features.py and models/native-{boss,
lip,rest,snap-fit}. Preserve constructor parameters, placed feature intent
and native join to one exact receiver via `body + feature.at(x,y,z)`.
Reuse DEV's target-dependent Hole pattern and existing typed scalar
resolution; no independent tool body, approximated Booleans or generic
feature registry. Introduce only the neutral plastic receiver operation
and private SolidCraft command lowering needed by the four features.

1. Port four production constructors and dimension validation as typed
   target-dependent operations. Native dimensions use existing expression
   renderer; position uses numeric Point3 as documented in 0.54.1.
   Reject symbolic absolute placement rather than silently freezing it.
2. Retain body identity and native feature history; expose source-only
   tests and API descriptions with the existing documentation machinery.
3. Reuse production geometry expectations: Boss annular volume, Rest
   rectangular volume, SnapFit 6544 mm3 baseline, Lip 15552 mm3 baseline.
   Qualify saved dimension edits in a batched native module. Probe actual
   Pi-shaped four bosses on a shelled floor for retained support identity
   after shell wall edit; a numeric native Point3 is not proof of association.
4. If native association is demonstrated, add exact receiver-relative
   `.on(face, x=..., y=...)` using the existing face machinery (same
   conceptual placement as Hole). Otherwise record the exact limitation
   and consumer blocker, with no silent approximation. Lip uses a pick
   on the rim, not the opening center. No pattern-source extension without
   evidence; preserve existing pattern and Boolean contracts.
5. Full exact-head qualification, permanent dev evidence, immutable
   snapshot/step0088. Actual catalog consumer STEP comparison is independent.

No modification of production Forge, CAD catalog or accepted S87 snapshot.
Native optional draft/ribs/groove/thickness options beyond the pinned
production API are deferred, not claimed as parity.

## Focused evidence and support probe

Run 47364935285 on 3c18ee2e passed all four native plastic parity cases,
79 selected native tests, 1095 unit and 57 integration. The independent
four-boss rounded-tray test uses the actual initial floor coordinates
and verifies annular top and blind bore floor by rays, plus analytic
shell/annulus volume, after save/reopen, wall and boss-height edits and
restoration. It deliberately tests literal native support association
before any new face-placement contract is implemented.

Focused run 47366348919 (3c51d168) passed the literal four-boss shell
support probe: exact annular tops and blind floors, analytic volume and
four native wall/height edits including restoration. All 80 selected native
nodes passed. Implement bounded Boss.on on the exact inner-bottom Face,
with literal owner XY (not arbitrary native sketch-frame offsets). Resolve
shell lineage and actual unique ray hit before passing native Point3; this
allows a point to identify one coplanar descendant without changing the
existing ambiguous standalone Face selector. No extra sketch or fallback.
Other plastic features, arbitrary faces, and symbolic XY remain unqualified.

Public face-relative focused qualification 47368542602 at 182f0108 passed:
1099 unit, 57 integration, 81 selected native (338 deselected), and the
new exact API example. Both the literal and face-relative four-boss tray
cases preserved exact ray heights, volume and native wall/height edits.
Before final acceptance, incorporate the independently qualified and
staged test infrastructure blobs from #388 af53e08e, #389 88d555cd,
#390 bf07e4ec (excluding branch-local build.yml). They do not overlap
S88's files. Include #381 design documentation; combined full qualification
must cover this exact candidate tree. No changes to the earlier archive.
