# Object-oriented modeling architecture audit

**Status:** read-only source audit and proposed design direction; not approved implementation or a qualified software milestone.  
**Date:** 2026-12-05. **Baseline:** dev `970050d9bc83789338ad2458719c7d80055ef9f5` (Step0096 lineage, immutable audit reference).  
**Trigger:** maintainer review of Raspberry Pi boss patterns (CAD #452, Forge #475), after repeated consumer-specific modeling restrictions.  
**Scope:** all production Python modules under `src/forge/`; no test-suite, docs-tooling, historical snapshot, consumer or external-engine audit. No code change or native execution in this review.

## Executive finding

The repository has a sound typed frontend/neutral IR/backend boundary and working object-oriented primitive translations. The recurring limitation is not a lack of Python classes. It is that composed operations are repeatedly recognized by concrete class and operation-kind lists in unrelated owners. The same knowledge about geometry, source history, naming, units, and result identities is maintained in several layers. This leads to a narrow supported combination being encoded as if it were the public model's fundamental rule. Adding one more type per consumer request is not a sustainable fix.

Accepted architecture already requires real behavior/invariants, composition first, substitutable contracts and no speculative abstractions. See [architecture](../architecture.md), AGENTS.md, and meta.cad.solidcraft engineering principles. Reuse this direction; do not move SolidCraft-specific semantics into neutral IR or create an additional engine/registry.

## Detailed follow-up design

See [proposed operation contracts and migration design](oo-modeling-architecture-design-20261205.md) for the concrete interfaces, identity model, before/after paths, responsibilities, compatibility decisions, acceptance matrix and staged migration for A1–A9. All examples in that document are proposals, not implemented API claims.

## Method and coverage

Enumerated the complete pinned Git tree and fetched every production Python module; counted literal `isinstance(` occurrences and source lines (text screening, not an AST-derived complexity score). Manually traced the high-risk modeling paths, validation and native planning/execution, with representative adjacent modules. All 185 source files were retrieved; the initial oversized tool batch was restarted as smaller batches. No source was skipped in this inventory.

| Area | Python modules | isinstance occurrences |
| --- | ---: | ---: |
| Public package / compiler / lifecycle | 10 | 50 |
| Frontend | 41 | 140 |
| Neutral IR | 40 | 297 |
| Backends (including Mitcad) | 80 | 380 |
| Shared | 14 | 32 |
| Total | 185 | 899 |

Four concentration points account for 312/899 occurrences (~35%):

| File | Approx. lines | isinstance occurrences |
| --- | ---: | ---: |
| frontend/primitives3d/shape.py | 815 | 31 |
| ir/shape.py | 1684 | 103 |
| backend/solidcraft/translators/shape.py | 1371 | 79 |
| backend/solidcraft/backend.py | 1923 | 99 |

Counts are a review signal only. Boundary input validation, native response validation, AST syntax classification, and a single backend dispatch over typed neutral IR can be appropriate. A low count is not evidence of good design; replacing each check with an abstract class, global registration or dynamic reflection is not an acceptance criterion. The findings below concern repeated knowledge, ownership and extension impact.

## Findings, severity and evidence

### A1 — P0: Applied geometry and target-dependent operations lack one substitutable contract

**Confirmed consumer-visible limitation, not speculative.** 
- [frontend/primitives3d/shape.py:102–159](../../src/forge/frontend/primitives3d/shape.py#L102-L159) branches independently for unapplied/applied PlasticFeature, Hole, PlacedHole and ordinary Shape. Hole applies a list of members and Plastic applies one operation. Pattern source validation at lines 773–808 repeats only Shape/PlacedHole dispatch.
- [ir/shape.py:332–361](../../src/forge/ir/shape.py#L332-L361) defines cut_history and pattern_history separately. The latter appends only selected revolve joins and traverses BooleanIR/HoleIR, not PlasticIR, despite PlasticIR already implementing SourceOperationIR.
- [ir/primitives3d/hole.py](../../src/forge/ir/primitives3d/hole.py) carries an authored-source identity; [ir/primitives3d/plastic.py:84–132](../../src/forge/ir/primitives3d/plastic.py#L84-L132) has receiver/face/spec but not that common authored source identity.
- [frontend/features/feature.py:57–112](../../src/forge/frontend/features/feature.py#L57-L112) resolves/names only cuts or a native revolve join; [ir/shape.py:150–190](../../src/forge/ir/shape.py#L150-L190) validates the same special cases a second time.
- [backend/solidcraft/translators/shape.py:352–409](../../src/forge/backend/solidcraft/translators/shape.py#L352-L409) already retains applied-result command indices and named features; preserve this evidence mapping but make it operation-oriented, not hole-specific.

**Impact:** a normal additive Shape or Boss cannot be selected uniformly as an already applied pattern source. Adding PlacedPlasticFeature to the signature alone is insufficient. New families need parallel code changes, and feature selection has unequal semantics.

**Direction:** one shared authored operation/source identity and receiver-history contract, covering the ordinary Shape + / - / & relation and target-dependent native features while preserving their different geometric semantics. The frontend creates intent; IR retains exact identity, ownership, operand relationships and ordering; the backend decides whether an operation can be emitted or repeated natively. One source may map to multiple native feature IDs where proven. No required named feature context, no fake solids, no Python loops. Concrete acceptance: native Boss 2x2 grid and generic additive/subtractive Shape sources, consistent linear/rectangular/circular/path API, stable identity, saved edits and explicit rejection for unsupported native combinations. Existing #475 owns this work.

### A2 — P0: Receiver lineage, authored provenance and feature selection are independently reimplemented

- [ir/shape.py:243–361](../../src/forge/ir/shape.py#L243-L361): operation_names, join_operands, cut_history and pattern_history independently enumerate history types. The lists disagree by design stage; operation_names follows PlasticIR/ShellIR/modifiers, pattern_history does not.
- [frontend/features/feature.py:57–73](../../src/forge/frontend/features/feature.py#L57-L73) independently walks HoleIR and BooleanIR.
- [ir/configuration.py:118–170](../../src/forge/ir/configuration.py#L118-L170) uses another traversal via Boolean.left or getattr(source), then separately restricts configuration columns to cuts.
- [frontend/provenance.py:18–47](../../src/forge/frontend/provenance.py#L18-L47) unwraps its own list, omitting PlasticIR and ShellIR. [backend/solidcraft/shell_faces.py](../../src/forge/backend/solidcraft/shell_faces.py) has its own shell-source history traversal and native lineage lookup.
- [ir/shape.py:908–928](../../src/forge/ir/shape.py#L908-L928) pattern source is a positional history index or name. [backend/solidcraft/translators/shape.py:464–533](../../src/forge/backend/solidcraft/translators/shape.py#L464-L533) maps it again to native command indices.

**Impact:** normal operations can appear to erase access to earlier authored features or contours. The current selectors are deliberately bounded, but each new operation has to teach several independent walks how to cross it. This is the structural cause of recurring consumer blockers. The audit does not claim every omitted combination fails at runtime or should preserve topology.

**Direction:** use the existing SourceOperationIR / AuthoredOriginIR foundation for a neutral, explicit receiver and dependency relationship. One traversal/identity vocabulary; each consumer asks its actual question (material history, contour ancestry, configuration eligibility, named edge provenance), rather than making identical history walks. Separate stable authored identities from observed native topology; do not assume that cuts, shell, mirror or Boolean joins preserve all faces. Preserve existing fail-closed checks on ambiguous provenance. Coordinate with #475, #349/#317/#294 as applicable and S97 #474 owner-local identity; no separate overlapping implementation.

### A3 — P1: Solid planning is a large central dispatcher instead of focused operation owners

- [backend/solidcraft/translators/shape.py:429–984](../../src/forge/backend/solidcraft/translators/shape.py#L429-L984) _realize_geometry is ~550 lines and dispatches patterns, transforms, mirror/copy/remove, plastic, hole, shell, edges, extrude/revolve/loft, and Booleans.
- Lines 986–1035 _apply has another long exclusion list of composite types to decide direct native primitive versus temporary tool/combine.
- Lines 797–844 contain special native pattern lowering for a union of cylinders/cones and direct revolve/loft rules. Such native constraints may be real; they belong in the adapter's operation-specific lowering, not duplicated in public type acceptance.
- Positive baseline: lines 140–151 and 1036–1047 use typed per-instance PrimitiveTranslator dispatch; [backend/solidcraft/translators/sketch.py:40–156](../../src/forge/backend/solidcraft/translators/sketch.py#L40-L156) already dispatches individual 2D entity translators without a central per-primitive conditional cascade.

**Direction:** extend the proven local dispatch / translator approach to actual operation families. Shared planner keeps dependency ordering, copy scheduling, identity and lifecycle; focused lowering owns native capabilities and typed commands. Prefer explicit injected/local mapping or other small closed dispatch, not a global plugin registry. Keep native batching, direct cuts/joins and symbolic quantities; a refactor must not regress command count or create transient bodies unnecessarily. Avoid pass-through class-per-function scaffolding.

### A4 — P1: Native command response semantics and execution lifecycle are mixed

- [backend/solidcraft/backend.py:654–1219](../../src/forge/backend/solidcraft/backend.py#L654-L1219) _execute_solids (~566 lines) prepares support and commands, binds observed topology, extracts native feature IDs, validates live body transitions, stores results, handles presentation and configuration.
- Lines 1030–1158 distinguish Rename/Copy/Mirror/Remove, Align, Hole, Plastic/Edge/Shell, Pattern, extrusion/revolve/loft and special dependent mirror rebuild. Native feature validation is repeated across branches. Some current strict checks are correct and must be retained.
- Lines 1431–1740 _create_sketch also owns many entity-specific native behaviors.
- [backend/solidcraft/commands/command.py](../../src/forge/backend/solidcraft/commands/command.py) already has polymorphic serialization and binding; [backend/execution.py](../../src/forge/backend/execution.py) provides an existing execution-state owner.

**Direction:** consolidate response validation into shared small result contracts (e.g. new body, preserve/update receiver, consume tool, pattern copies/feature result, rename, observed feature identity). Commands or focused executor strategies declare which contract applies; central coordinator handles session, ordering, atomic liveness and trace. No transport call moves into IR. Maintain exact native identity checks, failure poisoning, and the known bounded mirror-removal exception. Coordinate with S97 #474/#473, which already changes backend.py; do not implement against a stale head. First refactor should be behavior-neutral and preserve public API/command order.

### A5 — P1: Datum/reference behavior uses repeated concrete type and transform lists

- [ir/shape.py:461–566](../../src/forge/ir/shape.py#L461-L566) origin/center/orientation/primitive queries have parallel dispatch paths despite AuthoredOriginIR and PrimitiveGeometryIR.
- [ir/shape.py:998–1093](../../src/forge/ir/shape.py#L998-L1093) Reference frame selects Box/Cylinder/Sphere and other bounded cases; attachment effective geometry (1190–1219) again branches by primitive.
- [ir/shape.py:1461–1583](../../src/forge/ir/shape.py#L1461-L1583) _has_extrusion_datum and _extrusion_datum separately recognize transforms, joins, extrusion/loft/box geometry; supported capabilities and frame composition do not yet have one owner.
- Positive baseline: [ir/primitives3d/primitive.py](../../src/forge/ir/primitives3d/primitive.py) already implements shared symbolic anchor_offset via polymorphic half_extents; [ir/operations/origin.py](../../src/forge/ir/operations/origin.py) has common authored-origin delegation.

**Direction:** extend those existing contracts where justified: authored frame, analytical bounds/support, transformed frame and observed topology are separate. Reuse a single transform composition policy. Do not equate an analytical cardinal datum with a real surviving B-rep face. Qualify primitive -> transform -> supported composition -> face/datum scenarios, including symbolic dimensions, owner-local placement and native save/edit. Preserve explicit unsupported/ambiguous results.

### A6 — P1: Dimensional roles are inferred from class names and field names outside their owner

- [ir/parameter_units.py:143–179](../../src/forge/ir/parameter_units.py#L143-L179) recursively reflects over dataclass fields, then checks BodyRotateIR.angles, RectangularPatternIR/CircularPatternIR counts/angle, CurvedSlot2DIR.sweep, CountersinkIR/RevolveIR.angle, ExtrudeIR.taper_deg, BodyPatternIR.counts/angle. Default role is mm.
- New operations containing a count, angle or another non-length scalar must remember to modify this central walker. That is a credible wrong-unit regression risk (not a demonstrated wrong value today).
- Positive baseline: ScalarIR.evaluate()/to_dict() are polymorphic, and existing expression/parameter validation has real value.

**Direction:** declare dimensional role on the owning typed field/operation, and let one generic dependency walk collect it. Choose minimal explicit metadata or typed accessor after proving two families; avoid introducing a second unit system. Preserve same parameter identity, contextual ratio rules, degrees and native expression syntax. Add fast tests for new count/length/angle fields without changing the collector, shared scalar dependencies and unit conflict rejection; native saved edits only when behavior changes.

### A7 — P2: 2D path/contour and sketch pattern capability branching

- [frontend/primitives2d/path.py:39–105](../../src/forge/frontend/primitives2d/path.py#L39-L105) _normalize interprets LineTo/LineBy/ArcTo/ArcBy and reconstructs parallel endpoint, radii, kind and label arrays. The path elements themselves currently hold authored data.
- [backend/solidcraft/translators/primitives2d/contour.py:20–81](../../src/forge/backend/solidcraft/translators/primitives2d/contour.py#L20-L81) classifies segments again to batch native polyline runs and exact arcs. Batching is important, not a reason to execute a command per segment.
- [ir/sketch.py:147–181](../../src/forge/ir/sketch.py#L147-L181) sketch pattern suppression is explicitly tied to a Circle2DIR seed. [backend/solidcraft/translators/sketch.py:70–85](../../src/forge/backend/solidcraft/translators/sketch.py#L70-L85) and [backend/solidcraft/translators/extrude.py](../../src/forge/backend/solidcraft/translators/extrude.py) independently gate text. These are currently bounded capabilities; do not claim native general support without evidence.

**Direction:** small substitutable normalization contract on path elements when extending the segment family; shared profile/pattern capability semantics and native policy per backend. Retain optimized segment batching, stable names, profile selections and geometric validity. Lower priority; no speculative rewrite of working paths.

### A8 — P2: Family specification and extension boundaries for native Hole/plastic variants

- [ir/primitives3d/plastic.py](../../src/forge/ir/primitives3d/plastic.py) validates a fixed PlasticSpec union, derives serialized kind from class name and field reflection. [backend/solidcraft/translators/plastic.py:14–58](../../src/forge/backend/solidcraft/translators/plastic.py#L14-L58) selects Boss/Lip/Rest, then a catch-all branch assumes SnapFit. The closed IR currently protects it, but a new supported spec requires synchronized edits and can fall into the wrong lowering if validation grows.
- [ir/primitives3d/hole.py:155–237](../../src/forge/ir/primitives3d/hole.py#L155-L237) validates hole variants in the containing node; [backend/solidcraft/translators/shape.py:1327–1354](../../src/forge/backend/solidcraft/translators/shape.py#L1327-L1354) separately maps options.
- Some rules genuinely involve receiver plus option (diameter/depth relationship), and should remain explicit rather than hiding them in a generic manager.

**Direction:** spec owns neutral invariants and explicit semantic kind, backend owns exhaustive native mapping. Share receiver-dependent feature application via A1, not a separate public pattern method per family. No replacement of native Boss with modeled cylinders. New spec tests must prove fail-closed dispatch, no accidental SnapFit fallback.

### A9 — P2: Model roots and component ownership; coordinate rather than redesign

- [frontend/components/component.py](../../src/forge/frontend/components/component.py) and [ir/component.py](../../src/forge/ir/component.py) enumerate Shape/Component/Occurrence/Placement variants; [model_compiler.py:40–118](../../src/forge/model_compiler.py#L40-L118) separately selects recognized roots and placements.
- The model loader already avoids concrete primitive knowledge. The compiler's AST and model-root distinctions are legitimate; do not turn syntax nodes into speculative OO hierarchies. Risk is duplicate knowledge of what constitutes an owned model object, not existence of distinct component and occurrence concepts.
- S97 draft #474 already modifies component, compiler/parser and backend identity. Review the accepted S97 baseline before deciding whether any remaining shared owner/root contract warrants a refactor. #473 native physical name collision is already covered by that work; no duplicate implementation.

## What should remain unchanged

- Immutable backend-neutral typed IR, separate native command objects, existing 2D/3D primitive translator contracts, ScalarIR, PrimitiveGeometryIR and SourceOperationIR.
- Existing frontend constructors and modeling operators; no public requirement to learn backend IDs or feature wrappers. Do not pretend target-dependent Hole/Boss are independent solids.
- Backend-owned native behavior, strict result and ambiguity validation, component/occurrence distinction, real geometry and associative saved edits.
- AST parsing and protocol input validation can use explicit checks. Closed scalar operator switches and centralized backend dispatch are not inherently architectural defects.
- No blanket ban on isinstance, no inheritance for mere code sharing, no universal CAD mega-interface, global registry, speculative visitor framework or duplicate planning engine.

## Proposed implementation sequencing (review, not approved)

| Package | Scope | Acceptance boundary |
| --- | --- | --- |
| A / P0 | A1+A2 common authored operation identity/history and native source selection, via existing #475 | Existing source API preserved; direct additive/subtractive Shapes and Boss native pattern demonstrated; same identity across four pattern methods; invalid source rejected; saved edits; history/provenance regression tests |
| B / P1 | A3 focused backend operation lowering after A | Existing native command traces/IDs, geometry, symbolic edits and performance contracts preserved; representative new operation needs one owning lowering, not edits to unrelated planners |
| C / P1 | A4 common native execution/result contracts after S97 identity integration | Existing exact-body and feature validation retained; scripted failure matrix, dependent mirror and copy/rename; no additional native calls on unchanged cases |
| D / P1 | A5 datum/frame and A6 typed scalar roles, independent bounded work packages | Exact authored and observed reference semantics, transform composition, unit-role tests, saved parameter edits; no unsupported topology inference |
| E / P2 | A7/A8/A9 only when proven extension/maintenance pressure remains | Avoid speculative rewrite; reuse prior contracts; coordinate S97 ownership and existing issue backlog |

No step numbers reserved, no automatic reordering of the approved modeling plan, no new blocker for S97. One logical change-first design and implementation PR at a time; maintain ordinary squash/qualification/archive rules. Avoid multiplying architecture issues: this report is the umbrella and #475 is the concrete first work package. Subsequent implementation scope requires explicit review under AGENTS.md.

## Architectural acceptance criteria

1. Adding a normal operation should not require new hard-coded lists across Shape, feature selection, provenance, configuration and unrelated pattern methods. Demonstrate two independent operation types against shared identity/history contracts.
2. Frontend and IR remain free of backend imports/physical names; native capability is adapter-owned; unsupported combinations are explicit, not disguised by geometry emulation.
3. Preserve exact owner and operation identity, native response checks and deterministic serialized intent, including existing linked copies and patterns.
4. Retain existing coverage and qualify meaningful native geometry, saved regeneration and parameter edits; use cheap structural/unit tests first. No threshold on isinstance count or forced full-tree rewrite.
5. Existing geometry, native command cardinality, batching and build costs must not regress through refactoring. Compare command traces and representative consumer evidence at unchanged tolerances.
6. Review new public design against whole relevant operation family and existing APIs, not merely the immediate consumer. Document temporary capability limits and rationale, not permanent type-based special cases.

## Limitations and coordination

Source audit of pinned dev, not proof of every native combination. No execution, runtime profiling or comprehensive tests/CI architecture review was performed for this document. The counts are text-based and the manual review prioritizes repeated architecture hotspots; they are not a formal complete behavioral verification. #474 is an active S97 draft touching backend/identity/component/compiler code; report findings against the stated baseline, revalidate before implementation. #458/#469 documentation restructuring may move this report to the appropriate formal design location; do not duplicate it under competing roots. No code, API, snapshot, step, CI config, or other open PR was modified by this audit.
