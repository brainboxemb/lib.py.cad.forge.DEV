# Forge DEV plan

This is the authoritative current development plan on dev. For an explicitly
selected experimental track, consult that track's plan and handoff instead.
Main is a stable release snapshot, not an independently maintained live plan.
Inspect live GitHub issues, PRs and accepted evidence before acting.

## Current execution order (maintainer decision 2026-12-04)

| Step | Scope | State / dependency |
| --- | --- | --- |
| S81 | Test architecture adoption | Accepted #358, bc806835, permanent run 47307422674 green; source/native test ownership partly migrated |
| S82 | Cardinal datums, high-priority consumer blocker #349 / CAD #380; temporary native Tube and ellipse Shell performance hold | Accepted #361, 1d27a610, permanent run 47321038582 passed; #349 remains open |
| S83 | Single active source and immutable historical archive; repository/CI/Pages migration only | Accepted #365, 18dd59b2; permanent 47326767922 and extended 47327109825 passed; snapshot/step0083 verified |
| S84 | P0–P2 maintenance, consumer reconciliation, documentation and test ownership | Merged #367, 3cc6140d; permanent primary 47331913397 (publish passed), extended 47332414085 passed. #366 tracks live archive/Pages/maintenance closeout; stable infrastructure only #368 |
| S85 | Imported Python model libraries and fixed dimensional constants (#176) | Accepted #373, f3fcb496; full PR 47340063142, permanent 47340636279, extended 47341182057 passed; snapshot/step0085 verified |
| S86 | Composed geometry and Boolean patterns (#372; #371 dependent) | Accepted #383, 60f1be9f; permanent 47349397571 and extended 47349850489 passed; snapshot/step0086 verified; consumer #372 acceptance independent |
| S87 | Shell inner/outer face references (#327) | Accepted #385, abb0397c; permanent 47359175427 and extended 47359892609 passed; snapshot/step0087 verified |
| S88 | Native plastic geometry features: Boss, Lip, Rest, SnapFit (#326) | Accepted #387, 0b9c1877; full 47369161467 and permanent 47369960371 passed; snapshot/step0088 verified |
| S89 | Investigate corner radius and native mirror report (#369) | Accepted #395, 4409c898; full 47377460401 and permanent 47378905829 passed; snapshot/step0089 verified; CAD #408 owns correction |
| S90 | Native configuration tables, independent parameter drives, feature suppression (#399) | Accepted #401, 7be749cb; full 47388131348, permanent 47389010005 and extended 47389622166 passed; snapshot/step0090 verified |
| S91 | Valid asymmetric Edge native mirror/fillet saved round trip (#403) | Parked #403 / closed unmerged diagnostic PR #409; no accepted S91 snapshot, not a consumer blocker |
| S92 | Positioned and rotated sketch frames (#291, #297) | Accepted #416 + archive repair #422, 6430d952; full 47400418399 and permanent 47400891665 passed; snapshot/step0092 exact tree verified. Public reusable plane/mirror contract remains #297 for review. |
| S93 | Component material and appearance (#314) | Accepted #434 at `3f3ba428`; permanent qualification 47446822978; immutable `snapshot/step0093` |
| S94 | Generated face and edge references (#317, #294, #302, #349) | Accepted #443 at `20199281`, including test consolidation #442; permanent qualification 47452535471; immutable `snapshot/step0094`. Bounded named-operand join edge selection; actual MFT consumer and remaining face/datum cases stay separate. |
| S95 | Production API parity audit (#423); first bounded detached multi-profile cut repair (#440) | Accepted #457 at `1597f3dd`, permanent qualification/archive 47510112745, immutable `snapshot/step0095`. See [S95 parity inventory](design/production-parity-inventory-s95.md). Actual four-bay consumer and broader gaps remain open. |
| S96 | Consumer-driven modeling capability package (#435, #436, #349, #210, #450) | One numbered step: component-local names, mirror/remove identity, composite cardinal datums, associative occurrence placement, native tapered Extrude and dedicated TaperedBox. Incremental Forge qualification; consumer adoption independent. |
| S97 | Assembly ownership, semantic attachments and native joints (#412) | Restore production parity incrementally; existing Component/Occurrence is the foundation |
| S98 | Sheet-metal rules, sheet base and contour flange (#413) | Proposed next parity slice; open sketch chains and native sheet history |
| S99 | Sheet-metal fold, edge flange, hem, path flange and perforation (#413) | Proposed subdivision, native saved edits and semantic selection |
| S100 | Sheet-metal flat pattern / formed state and export verification (#413) | Proposed scope; qualify native manufacturing evidence |
| S101 | Stabilization and release qualification | Recheck production parity after Assembly and sheet metal; stable public contract |
| Later | Remaining requirements | See open issues |

CI Change 0103 continues with shared support dependency selection (#360,
accepted d5736c18). Ordinary Markdown-only edits do not need software
qualification. Keep build.yml branch-local, final qualification in ci.yml,
and work through independent packages during CI. Consumer #380 merged on exp with qualified S/M/L edits; exp subsequently
qualified the S83 root layout (47327918934). #349 remains open for generic
datum coverage, not the Center Coupler blocker. #344 is superseded, not a future step.

## Non-blocking investigations and remaining production parity

Maintainer direction 2026-12-04: do not let an unresolved investigation
block unrelated modeling if a verified consumer workaround exists. Park
#403 with exact diagnostic evidence in [Change 0141](changes/0141-asymmetric-edge-mirror.md).
No S91 implementation was accepted; S92 was based on snapshot/step0090.
Archive policy explicitly recognizes parked S91 (Change 0147 / #421);
S92 is now archived without a fabricated S91 tag. Leave #403 open for a future solver update
or a concrete consumer blocker. Do not silently relax native checks or change
consumer geometry. Preserve numbering, not an invented accepted snapshot.

S92 closeout: #416 modeling merged cde3dd9 with full 47398011579 and
permanent software/evidence passed; archive initially rejected the parked
gap. #422 corrected only archive policy and tests. Accepted repaired source
6430d952e3912258f5fd3f598ea6f858137ab837, permanent 47400891665, evidence
350f31225b95708f43b4a7b3b905b11ea1a85664, archive
5f39012dae5a2a3b0c40363d2e37064dd5903906. Verified exact source tree and
S90 archive/source parent links; no S91 snapshot. 223 tooling, 1136 unit,
68 integration, 421 native passed. Independent catalog/Extended/Pages
remain separate. S93 and S94 are accepted and archived. S94 permanent evidence
is `8d2c2286088666e0aae9e5f70ebec8af024960ec`, source
`20199281e7d68dc9833647116fd748861955ae89`, snapshot
`bdf6d1c224e1d0eb5263f12c14cf2d28ff24a973` (identical qualified source tree).
Full PR qualification: 1181 unit, 68 integration and 425 native passes;
442 native collected, 17 omitted including 14 retired. The consolidated
132 TEST identities and 307 concrete verification links are preserved.
S95 accepted and archived: #457 source
`1597f3dd5772375eb880a06a366954407173b295`, permanent evidence
`3bdad53da2197306c249fa8c14e140738ff33bec`, snapshot
`e1bbe82b149fbd12642b14310c8f9b467c1f70e1` with exact source tree.
Permanent qualification 47510112745 passed 1216 unit, 68 integration,
432 primary native (449 collected, 17 omitted) and 228 tooling tests.
The #454 test payload is merged; all 431 previously selected native IDs
and 203 TEST rows retained. Accepted evidence has 206 TEST identities,
479 passing concrete case links, clean source and primary native scope.
The [S95 parity inventory](design/production-parity-inventory-s95.md)
reconciles the S92 audit and the [live consumer blocker register](design/consumer-blockers.md).
#440 is qualified at Forge level for its bounded detached-cut contract;
actual four-bay consumer acceptance remains open. #210, #435, #436 and #349
are confirmed upstream blockers; #450 native taper remains a requested
parity extension. #294 remains open for actual MFT consumer qualification;
#302 retains its separate scope. Maintainer direction 2026-12-05:
group the six modeling work items in S96, not six numbered snapshots.
S97–S101 ordering unchanged. Knowledge #339 / design PR #459 is a
parallel workstream, subject to its own review, not a CAD delivery gate.

DEV S90 already supports nested Component/@component, linked occurrences,
explicit placement/move/rotate, child feature references and configuration.
Production Assembly/@assembly, semantic attach, assembly-owned anchors and
native joint relationships remain distinct gaps (#412). Restore them without
rebuilding the existing component architecture. Treat drawing/exploded/BOM
parity as separate scope. Sheet-metal modeling (#413) is a separate capability
from material/appearance (#314); native sheet rules, base, bends and continuation
features, formed/flat state and manufacturing evidence must be explicitly
qualified. The S98–S101 split is a planning proposal, not approval of new public
syntax; adjust the decomposition after reviewing the pinned production API.

## External CAD architecture research (non-blocking)

Maintainer request 2026-12-04: [#418](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/418) tracks the [PythonSCAD/build123d architecture review and improvement proposal](design/external-cad-architecture-review.md). Retain the current modeling sequence; revisit IR/backend boundaries, topology/provenance, dependency analysis, safe operation planning, modularity and measured reuse/caching at relevant milestones or concrete consumer/performance triggers. This research is not an approved implementation step or a delivery gate. Coordinate any independent geometry verification with #374 and obtain approval for separately scoped architectural changes.

## S96 implementation scope and ownership

One numbered S96 step with six internal checkpoints:
- #435 component-local sketch and feature names.
- #436 dependent mirror/remove body identity.
- #349 composite cardinal datums.
- #210 typed constants and associative occurrence translations.
- #450 generic native tapered Extrude.
- #450 dedicated TaperedBox using the shared tapered extrusion capability.

Use change-first records, explicit contracts, cheap tests, minimal native
reproductions, applicable saved-edit checks, and combined full qualification
and permanent S96 snapshot. Approval of this work package does not freeze
every detailed new API signature.

Forge owns library correctness, representative regressions, native geometry,
identity and parameter verification, and versioned delivery. Consumers own
actual model migration, reference comparison, model-specific saved edits,
fit/design acceptance, and their own CI and PR merges. Forge uses consumer
reports as input and hands off qualified versions and scope; actual consumer
validation is not a Forge step acceptance gate. Close resolved Forge scope
on Forge qualification; leave broader unimplemented scope open and track
consumer adoption separately.

Knowledge #339 / design PR #459 continues independently of numbered CAD
development. Coordinate eventual integration at an appropriate boundary.
#302 and #297 remain separately tracked; no new step allocated here.

## Parallel test infrastructure (independent of modeling step order)

Maintainer-approved 2026-12-04: [#374](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/374) tracks T01–T10 in a separate continuing chat. See [the program](design/test-infrastructure-program.md) for ownership, integration boundaries, the measured baseline and incremental enforcement. Modeling continues on the existing step roadmap; the test track does not allocate modeling step numbers or require wholesale legacy migration. Both deliver to dev using short-lived PRs and existing qualification rules.

## Backlog and open requirements

Keep actual open issues authoritative for details. S83 is the approved repository restructuring, not a new modeling feature.
S84 addresses the bounded documentation/readability and test-ownership review.
The maintainer prioritized S85–S88 on 2026-12-04. Qualification and concrete consumer regressions belong to each step, not a separate maintenance milestone.

Current consumer reconciliation (2026-12-04): CAD #385 also merged after
full catalog regression 47331711559. Exact-arc control remains editable;
reported radius/mirror issue #369 (invalid CAD input, not a library gap) and imported fixed-dimension constants
#176 are distinct from the accepted Center Coupler baseline. CAD #386 exposes the public-only boundary and composed cutter pattern gap #372. #176 is resolved in Forge S85 for ordinary canonical fixed numbers; actual CAD consumer migration remains independent. #372 is closed after actual Center Coupler qualification; #327 is accepted in S87. S88 native plastics accepted. S89 investigation proved the original Small radii violate tangent order; valid radii pass native fillets and mirrors. CAD #408 owns the model correction. No Forge API change; Edge and Corner remain independent but must check their own radius domains. Wall Hook #253 requires a current-revision actual consumer rerun
before a new implementation, since the original numbered-edge parser case
is covered in Forge. Specific new public contracts remain subject to design approval.

| Area | Open tracking |
| --- | --- |
| CAD consumer parity and associative placement | #349, #210, #249, #302; #180 consumer baseline accepted |
| Edge / feature parity and generated topology | #261, #184, #294, #327, #326, #372, #371 |
| Sketch transformations and profile selection | #103, #303, #304, #297, #291 |
| Parameter and component dependencies | #145, #122, #288, #314; #176 accepted in S85 |
| Assembly and joint parity | #412 |
| Native sheet-metal parity | #413 |
| Parked non-blocking native solver investigation | #403; preserved evidence, revisit only on trigger |
| Runtime and test architecture | #374, #201, #347, #246 |
| Forge-owned knowledge / authoring | #339 |
| Licensing | #359 |

The [former main roadmap](plan-history-20261204.md) retains all prior
reservations and detailed qualification history. Those reservations are
historical; use the current execution order above and current issues.
