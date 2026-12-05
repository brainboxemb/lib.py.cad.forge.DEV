# Implementation plan — small changes, focused tests and qualified checkpoints

**Status:** proposed execution specification, not authorization or implementation.  
**Current reviewed baseline:** S97 integrated at `9956a0bac933980c0505c434eaac86f4c48a7cd4`. The actual implementation base must be the current accepted/qualified dev at assignment. Read [package layout](00-package-structure.md), A–E DSD and [external evidence decisions](05-external-evidence.md).

## 1. Objective and non-goals

Deliver fewer repeated responsibilities and a demonstrated new generic modeling capability, not a directory reshuffle. Keep each small edit independently reviewable; group coherent edits into accepted milestones. No complete native test suite per micro-change, no full historical corpus per ordinary development iteration, no consumer catalog/Pages/extended requirement added to Forge merge. The repository's full ready and permanent qualification remains mandatory **at the acceptance boundary**, not at every intermediate commit. This does not change CI enforcement or the approved step order.

A successful structural move alone is not the final result. Each milestone must prove actual behavior ownership, an independently testable contract, and either a preserved existing behavior or approved new native capability. Prefer deleting duplicated logic over adding wrappers; record actual removed/replaced responsibilities and concrete extension footprint. No blanket LOC/isinstance thresholds.

## 2. First reconcile S97, freeze one baseline

The S96-to-S97 source diff was inspected: 10 production files changed, including frontend/authoring.py, frontend/components/component.py, ir/component.py, new ir/assembly_placement.py, model_compiler.py, model_parser.py, backend/solidcraft/backend.py and commands/component.py, plus exports. A–E originally used S96. The independent S97 review and R1–R6 dispositions now explicitly specify the relevant corrected contracts; refresh these files on the actual current baseline before assigning affected work. Do not treat design review as executable qualification.

Preflight deliverables, no native run:
- Record accepted base SHA, snapshot evidence, currently open PRs and active test-track paths. Read AGENTS.md and approved modeling roadmap. Resolve the real location of requirements, verification metadata, API bindings and tests at that SHA.
- Reconcile A1 owner registration with S97 authoring/assembly behavior; C native body/feature validation with S97 local-name and static assembly logic; D1 frames with accepted placement; E3 use the concrete S97 design in 03-geometry, or close obsolete work with evidence. Architect fixes conflicts, not junior.
- Capture baseline IR fixtures and selected typed native plan outputs for the impacted families from existing tests/examples. Use approved accepted snapshot/independent fixtures; do not generate expected results from candidate implementation. Capture existing native trace/query/command counts from accepted evidence where comparable. Record missing comparables, do not claim a performance baseline without them.
- Use current test/qualification tooling. Inspect existing model-collections.yml and qualification.yml; verify selection actually contains the intended new cases. New tests keep unique IDs and existing tests keep logical and collected identity. Update path dependency maps when files move. #374 owns test infrastructure; no new runner or parallel workstream.
- Native feasibility gate F0: before broad A implementation, on a separate temporary diagnostic or approved exploratory branch, prove SolidCraft's existing schema with one native Boss + rectangular pattern, one direct cylinder join + pattern and one attached extrude join + pattern. Use native adapter/runtime boundary (typed commands or small independent request fixtures); verify one retained body, expected stations/volume and saved edit/reopen. This is not a new Forge API or permanent workaround. Run only these cases. Record raw responses and limitations. If one fails, architect decides supported native approach before A2 is assigned; no consumer loop, fake geometry or blanket frontend special case.

## 2a. Review R6 — prerequisites and separation of changes

The independent S97 review requests completion of the documentation/DHF track and Python source/Stepdown cleanup first. Agree: these are prerequisites to assigning the architecture milestones, not new permanent Forge CI dependencies. Confirm their accepted paths and baseline with their owners; do not edit or merge their branches. Keep pure formatting/path relocation commits separate from semantic edits, with parity checks. L0 may remain a pure move work unit in M1 but A0 identity/eligibility/atomicity design and F0 native feasibility must be resolved before semantic implementation. No full test after every move or local commit. A separate Step Report is required per accepted milestone, following the authoritative DHF location/schema; see 04-verification.md V3a. S97 reconciliation now includes the R1–R5 contract changes; refresh any later baseline before assignment.

Before allocation, apply the provisional DHF owner mapping in README's baseline/documentation-track checkpoint to the actual accepted tree. The new documentation candidate explicitly puts unapproved research/proposals under notes, not the current formal architecture. At approval, incorporate accepted rules into existing DHF architecture/specification/verification owners; retain the review disposition and original proposal as traceable history. Do not allocate a formal step merely to relocate these draft documents. Main renderer publication is independent and does not satisfy this source coordination prerequisite.

## 3. Two levels of sequencing

The tables below distinguish **work units** (small reviewable edits within a candidate) from **acceptance milestones** (coherent, change-first, complete qualification once). IDs are local planning labels, not Forge step numbers. Proposed grouping requires maintainer approval; do not automatically interrupt S98–S101. One modeling milestone active at a time; no stacked unpublished accepted steps. Rebase/reconcile on any accepted intervening change before proceeding.

| Milestone | Work units | Functional proof / why group |
| --- | --- | --- |
| M1 Generic applied operations and patterns | L0, A0, A1a–A1d, A2a–A2c | Shared backend boundary plus one common operation identity/history, native additive Shape and Boss patterns, prior cut/Hole behavior retained. L0 is pure move with focused proof, not a separate release |
| M2 Backend operation ownership | B1–B4, C1–C3, L1a/b where safe | Native planning/result contracts own behavior; preserved exact plans, native effects and identities, not just files moved |
| M3 Geometry and parameter ownership | D1a/b, D2a/b, L1c | Shared authored frames, owner-declared scalar units, unchanged observed topology; new scalar-bearing test type without collector edits |
| M4 Remaining family / component cleanup (conditional) | E1, E2, E3, L1d | Only residual proven duplication; close already solved cases with evidence, no speculative rewrite |

If a milestone becomes too large or native feasibility blocks it, review a smaller meaningful acceptance boundary. Do not merge a half-migrated generic operation contract that invalidates old public cases. Do not split into a formal step for every directory move. Each work unit is an ordered commit or logical diff on the milestone branch; local red/green iteration does not trigger full qualification.

## 4. Work-unit implementation cards and targeted verification

All test paths are current S97 paths or **proposed** new modules in the verification DSD. Reconcile against current test-track moves. Use native collections from the actual S97 model-collections.yml; these are requested feedback scopes, not guarantees of minimal selection. A blank native cell means no CAD runtime in that work unit.

| Unit | Concrete change and exit criterion | Cheap feedback (targeted pytest + applicable imports/types) | Native feedback at checkpoint |
| --- | --- | --- | --- |
| L0 | Move six generic backend owners into core; stable public imports/identical class objects. Add explicit layer rules; no semantic edits | tests/static/test_architecture.py; test_backend.py, test_shared_backend_execution.py, test_shared_backend_references.py, test_mitcad_adapter.py, backend/test_session_notifications.py, test_embedded_connector.py | None for move |
| A0 | Freeze source/application/receiver identity and legacy selectors; existing fixtures unchanged; adopt structural revolve predicate design | test_direct_pattern_sources.py, frontend/test_hole_pattern_source.py, test_shape_patterns.py | None |
| A1a | Operand contract and non-root ownership; preserve registration and invalid operator/face behavior; add OO-A-01/02/05 | new frontend/test_applied_operands.py; test_component.py, test_assembly.py, test_imported_component_root.py | None |
| A1b | Common Lineage/receiver walk; old history views delegate; exact branches/copy boundaries; OO-A-03/04/06 | new ir/test_receiver_history.py; test_direct_pattern_sources.py, test_mirror.py | None |
| A1c | All four pattern selectors use common resolver; legacy source_step stable, operation_ref only for new forms; OO-A-07/11 | previous two new test files, test_direct_pattern_sources.py, frontend/test_hole_pattern_source.py, test_shape_patterns.py | None |
| A1d | Migrate named features, configuration, contour/shell provenance to shared relationships; remove duplicate walks; OO-A-08 | frontend/test_configuration.py, frontend/test_named_references.py, test_composite_reference.py, backend/test_shell_binding.py, backend/test_join_edge_binding.py | At A1 completion only, optional if history semantic risk: patterns, configurations, edge-lineage, shell |
| A2a | Existing planner records exact selected native feature spans; named/direct share one path; no extra temporary body | new backend/test_applied_pattern_plans.py; backend/test_translation.py, backend/test_join_demand_runtime.py; existing composed-cut and hole-pattern plan assertions | patterns, composed-cut-pattern (once at checkpoint) |
| A2b | Implement qualified direct additive primitive and attached extrusion pattern lowering based on F0 | new plan cases, native command tests; old plans unchanged where applicable | OO-N-01/02, patterns |
| A2c | Native Boss source lowering and saved edits; common source contract, no family frontend list; OO-N-03 | frontend/IR source tests; backend/test_plastic_binding.py and applied plans | plastic, patterns, shell; new N01–03 module |
| B1 | Extract planner values and local context; exact command indices and metadata preserved | new backend/test_operation_lowering.py, backend/test_translation.py | None |
| B2 | Pattern and modifier lowering cohesive owners; delete original dispatch branches only after parity | pattern-plan, plastic/shell/hole/edge/configuration binding tests | patterns, plastic, shell (group with B3/4) |
| B3 | Boolean/transform lowering, direct/composite behavior preserved; native revolve capability local | translation, copy/mirror, join binding, native taper and detached multi-profile tests | primitives, composed-cut-pattern, revolve, tapered-extrude |
| B4/L1a/b | Move body/feature/transform owners to final paths during extraction; keep class identity/API bindings | static, API bindings, all affected plan/IR fixture tests | No extra native run for move alone |
| C1 | Pure native response normalization and result contracts; exact old rejection matrix plus OO-C-01/02 | new backend/test_native_result_contracts.py; backend/test_commands.py, test_shared_backend_execution.py | None |
| C2 | Migrate create/update/combine/copy/pattern effects, S97 owner-local names, no partial local commit | result contract cases, backend/test_translation.py, scripted backend and Mitcad units | core, primitives, patterns, s97-assemblies |
| C3 | Rename/remove/mirror dependency exception and demanded native feature checks; OO-C-03 | same + test_mirror.py, backend/test_session_notifications.py, backend/test_join_demand_runtime.py | s97-assemblies, s96-modeling; consolidate with preceding C checkpoint |
| D1a | Extract existing authored frame/support math; owner delegation; preserve scalar expressions | new ir/test_authored_support.py, test_composite_reference.py, test_parameter_transforms.py | None |
| D1b | Shared orientation selection, preserve native support/ambiguity; no generic backend geometry walk | shared backend references, backend/test_historical_cap.py, backend/test_shell_binding.py, backend/test_join_edge_binding.py | datum-through-all, signed-extrusion, composite-reference, edge-lineage, shell |
| D2a | Add owner field roles; generic collector, exact parameter order/units | new ir/test_field_unit_roles.py; test_parameter_units.py, test_parameters.py, test_parameter_geometry.py | None |
| D2b | Prove editability and role conflict behavior; remove former class-specific walker | previous + test_parameter_transforms.py, test_parameter_sketch_move.py, backend/test_native_taper_translation.py | parameters, tapered-extrude, patterns; share M3 checkpoint where useful |
| E1/L1c | Path normalization and sketch ownership, preserve segment batching, IR and names | test_path.py, frontend/test_local_path_directions.py, test_sketch_patterns.py, backend/test_translation.py | sketch, sketch-transformations, patterns |
| E2 | Plastic and Hole spec ownership, exhaustive unsupported mapping | frontend/test_plastic.py, frontend/test_hole_copy.py, backend/test_plastic_binding.py, backend/test_commands.py | plastic, holes, hole-composition |
| E3/L1d | Only approved S97 residual component/root cleanup; no speculative common base | test_assembly.py, test_component*.py, test_nested_components.py, test_imported_component_root.py, test_root_parameter_binding.py | s97-assemblies, presentation, parameters, configurations |

Short names in this table are under tests/unit unless explicitly located elsewhere. Glob is only a human shorthand; use collected exact module paths or pytest node IDs, no new automatic selectors. Existing tests may already cover some listed new assertions; add only unique behavior. Where B/C table names family groups, use the actual affected unit tests; do not claim a nonexistent new test module until implemented. The detailed verification cases and numeric oracles remain in 04-verification.md.

### Suggested native checkpoints (not one run per row)

- F0 before A: three isolated feasibility models; no full suite.
- M1: after source gates and A2 implementation, one focused native run for new N01–03 + patterns/plastic/shell/holes and impacted named/configuration/provenance collections. If A1 changes behavior before A2, a single earlier representative native checkpoint is allowed. Run full primary at readiness, not after A1a/b/c individually.
- M2: one focused planner checkpoint after B4 (only if plans changed or evidence needed); one after complete C response migration. Collect command and query count parity. If complete B/C is ready and focused subset would nearly equal the full suite, skip duplicate focused run and use the full ready gate directly.
- M3: one focused frame/parameter checkpoint after D1/D2, or two if independent implementation lanes are approved. Full ready gate at acceptance.
- M4: focus only the families actually changed. No milestone if no residual change is justified.

The exact selection is recorded in runner artifacts. If requested scopes plus core/primary-smoke and inferred dependencies approach the entire primary inventory, there is no value in paying for both a focused and a full native run back-to-back. Choose the appropriate approved gate. A failed focused native run is rerun only for the corrected relevant scope until green. A failed ready run goes back to draft/focused diagnosis; final exact head requires complete acceptance.

## 5. Existing test infrastructure — no new framework

Follow Change 0103, the current selection.py, model-collections.yml, qualification.yml and #374/#201. Existing layers: static, unit, integration, docs, backend. Existing automatic draft default on an inherited/absent build request is static/unit/source-only docs, fail-fast, no CAD. Use that for grouped source checkpoint, not a native run for every push. Local or isolated development can run individual pytest node IDs and selected modules. Use existing tooling's installed environment and required fixtures; no new dependencies. Example cheap developer commands (from configured project env, existing test paths):

~~~sh
python -m pytest -q tests/unit/test_direct_pattern_sources.py tests/unit/frontend/test_hole_pattern_source.py
python -m pytest -q tests/static/test_architecture.py
python -m pytest -q tests/unit/test_shared_backend_execution.py tests/unit/backend/test_session_notifications.py
~~~

For a focused native draft use the existing branch-local build.yml, actual branch and active candidate step (placeholders below must be substituted, not committed literally):

~~~yaml
schema: 1
branch: <approved-milestone-branch>
steps: [<actual-candidate-step>]
layers: [static, unit, backend]
run_strategy: fail-fast
model_collections: [patterns, plastic, shell]
risk_reason: "Generic applied source checkpoint; affected native families plus existing automatic core/smoke selection; broad history change requires full acceptance."
~~~

Add the new native module to the reviewed primary and model collection inventories so focused scope includes it. Confirm runner's actual selected nodes (not merely requested list). Broad/unmapped/shared changes may require full regression; current automatic targeted feedback can give exploratory core/smoke/dependent coverage with reported unproven isolation. Do not disable risk escalation or edit dependencies just to shrink scope. Advisory impact query from Change 0127 maps evidence and source to related tests, but explicitly is **not** a selection proof. No new automated skip logic in this design.

### Feedback and acceptance levels

| Level | Trigger | Required scope |
| --- | --- | --- |
| F1 micro-change | edit/test/refactor | selected local unit/structural cases; affected lint/types; no CAD |
| F2 coherent source checkpoint | multiple related work units | existing automated draft static/unit/source docs, relevant source integration; API/IR/plan parity |
| F3 native capability checkpoint | actual lowering, topology, persistence or response contract affected | approved focused collections + exact new native case; independent geometry and saved edits only when relevant |
| F4 ready milestone | coherent package complete | existing full exact-head primary qualification, all required source/docs/evidence checks, no exploratory override |
| F5 accepted permanent | merge via policy | existing permanent qualification/archive evidence; no extra manually triggered duplicate full run |
| F6 consumer | accepted upstream needed | independent CAD consumer acceptance only where affected, e.g. Pi #452; not a Forge merge gate |

Do not run full historical snapshots for ordinary modeling changes. Use existing historical scope when shared tooling or unknown provenance requires it; do not weaken that policy. Extended/retired tests remain their defined scope. Do not reactivate retired Mitcad native probes merely to prove a folder move. Geometry-neutral changes need no new native geometry test per line; existing accepted final gate is still required. Test owner is the actual layer; no need to test the same assertion in every layer. Keep existing three-worker primary lane and current measured collection weights. No new expensive performance benchmark suite; use available runner manifests and trace counts. Report observed elapsed time and native call counts, not assumed time savings.

## 6. Review checklist per work unit and milestone

Work-unit note: intended design responsibility; exact files and public contracts touched; existing behavior retained/replaced; tests run with actual node counts; failures and resolution; unresolved capability/risk; next unit. If pure move, prove exact class identity/exports, imports, plan and IR parity; do not claim architectural behavior improved until old duplicated owner is removed.

Milestone acceptance checklist:
1. Approved change and implementation scope, base/head and DSD references; all work units reviewed and no deferred mandatory capability hidden.
2. Actual changed responsibility matrix: former central branch/walker and new owner, deleted duplicate path, new operation extension footprint. Review for unnecessary new files/wrappers and backend leakage. File moves without an owner improvement do not count as completion.
3. Existing API IDs/imports/serialization, ownership, native feature history and named topology unchanged except approved extensions.
4. Planned command/index parity, native geometry and saved edit evidence, actual command/query counts; no weakened tolerances, no silent fallback. Compare to compatible accepted baseline, explicitly identify incomparable evidence.
5. Exact ready and permanent qualified evidence, single approved squash/merge policy, archived snapshot. No automatic step numbers or roadmap changes. Continue next package from accepted baseline only.

## 7. Open gates and handoff responsibility

Architecture owner must approve milestone grouping, resolve S97 deltas (including E3), and confirm F0 feasibility results and capability limits. Developer may implement the small work units after assignment; not authorized to change the design if native capability differs. #475 is the generic first behavior package, #418 research disposition stays linked. Coordinate #374 rather than invent a second test selection mechanism. No code, tests, CI configuration, issue series or consumer model changed by this plan.
