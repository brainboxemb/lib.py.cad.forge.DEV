# Detailed software design — implementation handoff

**Status:** proposed design freeze for maintainer approval; documentation only.
**Baseline:** A–E detailed behavior design: DEV 970050d9bc83789338ad2458719c7d80055ef9f5. S97 #474 subsequently merged as 9956a0bac933980c0505c434eaac86f4c48a7cd4; L package review is pinned to that newer source. A–E must still be reconciled to the accepted current baseline before implementation.

Read the [audit](../oo-modeling-architecture-audit-20261205.md) for evidence and the [architecture design](../oo-modeling-architecture-design-20261205.md) for rationale. This DSD fixes the previously illustrative interfaces, file owners, behavior and migration order for review. Where the DSD is more specific, it supersedes illustrative examples in those documents, subject to approval. Nothing in this document authorizes code changes before normal change-first approval. English engineering text per repository policy.

## Implementation packages

Read [external architecture evidence and decisions](05-external-evidence.md) and [implementation plan with focused test checkpoints](06-implementation-plan.md) before assigning any work. The latter is normative for sequencing and test scope: micro-changes use cheap targeted tests; native feedback is grouped, and full required qualification is reserved for coherent ready/permanent milestone boundaries. It does not relax existing CI gates. Its proposed M1–M4 grouping supersedes illustrative sequencing in L/A–E, subject to approval.

| Order | Specification | Work | Prerequisite |
| --- | --- | --- | --- |
| 0 | [L — package layout and backend boundary](00-package-structure.md) | Explicit backend/core, domain mapping and staged moves | Design approval; L0 before A, L1 alongside later extraction |
| 1 | [A — operands, history and patterns](01-operations.md) | A0/A1/A2, #475 | Accepted S97 and design approval |
| 2 | [B/C — backend planner and result contracts](02-backend.md) | Behavior-preserving extraction | A accepted; S97 identity mapping retained |
| 3 | [D/E — reference, unit and family ownership](03-geometry.md) | D1/D2 and bounded E1/E2/E3 | A accepted; B/C before changes to shared native code |
| 4 | [Verification and delivery](04-verification.md) | Acceptance instructions for each package | Applies throughout |

D2 can proceed independently after A with no backend edits. E3 now has a concrete S97-based design in 03-geometry; reconcile actual current source and obtain approval before assignment. No new step numbers or parallel overlapping work. Each package can be independently qualified; do not make an all-or-nothing rewrite.

## Architect-to-developer rules

The developer may choose variable names, straightforward implementation details and reuse equivalent local helpers, but may not change public semantics, ownership boundaries, identity rules, failure policy, qualification gates, or invent additional abstractions. If the native engine cannot meet a mandatory case, stop that capability, preserve evidence and ask the architecture owner for a revised decision. Do not repair it with a consumer-specific exception. Do not mark an unproved combination as supported. Design review is not native feasibility proof.

Before coding, the architect reviews the diff from the pinned baseline to the accepted current dev (including S97); update exact module/test references if changed, resolve overlap with active documentation/test track, and write the required numbered change/design-impact entry. The junior engineer then follows the ordered tasks in the specification. Every task has an output and a test. Keep public/high-level definitions first; private helpers later. No new public exports unless explicitly approved. No work on production Forge, consumer exp, stable main, archived snapshots, or independent Pages.

## Dependency and package boundary

The [L package](00-package-structure.md) defines the final target locations and overrides illustrative file placements in A–E during staged extraction. In particular backend/core owns the generic backend contracts/services; CAD-specific plan, commands and response validation remain inside each adapter. Public API YAML IDs and existing public import paths are stable.

~~~text
frontend/operations.py  -> ir/operations/history.py -> ir/operations/origin.py
frontend Shape / Hole / Plastic -> their existing immutable IR types
frontend queries -> neutral history / existing authoring scope
IR shape and operation modules -> shared geometry/scalars, never frontend/backend
backend/solidcraft/translators/* -> neutral IR, typed native commands
backend/solidcraft/results.py -> native response values, shared diagnostics
backend/solidcraft/backend.py -> planner, results, existing BodyExecution/session
~~~

New files are justified only for the cohesive responsibilities in the individual specifications. Type-check-only references or local imports may be used for existing IR cycles, not to evade layer policy. The existing top-level Forge lifecycle, connectors, backend public interface, public component/occurrence contracts, and parameter syntax remain unchanged.

## Review disposition — 2026-12-05

Source: [Independent architecture design review against accepted S97](https://github.com/brainboxemb/lib.py.cad.forge.DEV/pull/477#issuecomment-7440032922), reviewed revision 9f2a509b, S97 9956a0bac. The reviewer cites permanent run 47533050875 and archived snapshot ed524849; this response is source/design review, not independent rerun of qualification. All six findings accepted; no item rejected. The following record is part of the DSD, not just a PR conversation. "Addressed" means design text corrected, not code implemented or reviewer sign-off.

| ID | Review feedback | Architect assessment | Action in design | Remaining gate |
| --- | --- | --- | --- | --- |
| R1 | History continuity is not feature eligibility; exact identity and legacy selectors | Agree; previous broad wording could permit unsupported seeds | 01-operations A1.4a explicit every-family eligibility/continuity/native matrix, ambiguity and legacy compatibility | F0 and qualified new native cases |
| R2 | Multi-step application can mutate roots/feature capture before failure | Agree; real risk confirmed in Shape constructor, register and capture_feature | 01-operations A1.2a exact preflight, prepared capture, single commit/rollback and operator compatibility matrix; caught-error tests | Implementation proof |
| R3 | S97 duplicates rigid pose computation; relative placement provenance must agree with resolved action | Agree; _Pose and Pose duplicate action rules | 03-geometry D1a single existing Pose owner, symbolic composition, direct IR consistency and nested/linked/edit cases | Verify baseline and saved edits |
| R4 | S97 owner-local native name fallback needs observed evidence before recording | Agree; pure response validator cannot query native membership | 02-backend C2a exact standalone/component/rename policies, separate owner evidence and local commit, no extra queries | Scripted and native regressions |
| R5 | Residual Component/Occurrence/root conversion duplication | Agree narrowly; existing helpers already cover much behavior | 03-geometry E3 concrete shared ordered-root helper, thin wrappers preserved, no universal base | Approval and current-baseline refresh |
| R6 | Step Report separate, source gates first, incremental tests, coordinate DHF/Stepdown | Agree; late source failures waste native runs; no cosmetic target | 04-verification V3a and 06-plan §2a, explicit prerequisites and report | Documentation owner confirms canonical paths; design approval |

Review response status: six of six comments addressed in design, awaiting reviewer acceptance. F0 feasibility, baseline refresh, DHF/Stepdown coordination and normal approval remain open. No implementation authorized.

## Baseline and documentation-track checkpoint

Rechecked 2026-12-05 after review disposition 8dd85718: live dev ref still points to accepted S97 integration `9956a0bac933980c0505c434eaac86f4c48a7cd4`; no newer production source delta was available on dev. #475 is still open; no implementation claim. Main renderer delivery #476 is merged on main only. #458 and #469 remain separate, unmerged dev documentation candidates. Do not equate website publication or a candidate qualification with accepted Forge DEV source.

The documentation candidate #469 at `debd5f0d30695294b6ee2df48ba0130dedade067` is useful design input: its docs/dhf/README.md explicitly distinguishes controlled engineering records from research/proposals in docs/notes and requires one authoritative source per subject. Keep this PR a proposal, not a second accepted architecture. At the coordinated documentation integration, move the proposal bundle once to the approved notes/proposal location (candidate suggestion: docs/notes/proposals/oo-modeling/; confirm exact location with documentation owner). After approval, transfer only normative accepted decisions to the existing DHF owners through the relevant numbered Change, and retain the proposal/review record as history. Do not duplicate the public API or maintain two authoritative architecture documents.

| Existing source/role | Inspected candidate owner after DHF integration |
| --- | --- |
| docs/architecture.md | docs/dhf/architecture/README.md |
| docs/test-architecture.md | docs/dhf/architecture/testing.md |
| Traceability and verification authoring | docs/dhf/architecture/traceability.md; docs/dhf/verification/authoring.md |
| docs/design-impact.md | docs/dhf/risks/design-impact.md |
| Numbered Changes | docs/dhf/changes/ |
| docs/plan.md | docs/notes/plan.md |
| External CAD research | docs/notes/research/external-cad-architecture-review.md |
| Public API | api/ (unchanged) |
| Separate Step Report | Canonical location/schema not yet established in the inspected candidate; coordinate, do not invent a parallel record |

This is a provisional path mapping, not a file relocation or approval. Keep existing links until actual integration and then update relative links, review disposition references and verification owner references in the same coordinated change. No changes to the documentation owner's branch or archived snapshots.

## Readiness gates

- **Design ready:** signatures, algorithms, compatibility and tests agreed; no implementation.
- **Implementation ready:** design approval plus baseline reconciliation and approved change document. A2 native feasibility is a required engineering gate, not a missing public API design.
- **Qualified:** exact current-head required CI, native evidence, merge policy, permanent accepted snapshot. Documentation itself does not qualify software.

If any open architectural decision listed in the individual specifications affects the current package, the architect resolves it before handing over that package. No blanket permission to implement all of A–E at once.
