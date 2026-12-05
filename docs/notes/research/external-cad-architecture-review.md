# External CAD architecture review and improvement roadmap

Date: 2026-12-04. Tracking: [#418](https://github.com/brainboxemb/lib.py.cad.forge.DEV/issues/418).
Status: initial source review and non-blocking research proposal; not an approved implementation design.

## Scope and conclusion

Retain the accepted frontend → typed IR → execution/backend separation. PythonSCAD independently demonstrates the usefulness of representing authored geometry before evaluation. Forge has additional obligations: native editable parameters, feature history, scoped topology references, component definitions and occurrences, configurations and future sheet-metal semantics. A geometrically equivalent result does not establish equivalence of editable CAD intent.

The review does not change S92–S101, the independent test program (#374), production Forge, or the parked solver investigation (#403). No milestone or implementation is authorized by this note.

## Reproducible source evidence

Forge baseline: [f94e2a531704a71dac18cbbc427729560ec00a01](https://github.com/brainboxemb/lib.py.cad.forge.DEV/tree/f94e2a531704a71dac18cbbc427729560ec00a01), Step0090. PythonSCAD baseline: [3f7ad65378b438f467b319f091fd9d1e2d07029e](https://github.com/pythonscad/pythonscad/tree/3f7ad65378b438f467b319f091fd9d1e2d07029e), master at review time. Line ranges below refer to these revisions, not future heads.

| Evidence | Observation |
| --- | --- |
| [PythonSCAD primitives, L91 onward](https://github.com/pythonscad/pythonscad/blob/3f7ad65378b438f467b319f091fd9d1e2d07029e/src/python/py_primitives.cc#L91) | Python cube constructs a CubeNode, not a fully evaluated solid. |
| [PythonSCAD CSG, L35 onward](https://github.com/pythonscad/pythonscad/blob/3f7ad65378b438f467b319f091fd9d1e2d07029e/src/python/py_csg.cc#L35) | CSG nodes retain child references and handle special empty/full cases. |
| [PythonSCAD transforms, L434 onward](https://github.com/pythonscad/pythonscad/blob/3f7ad65378b438f467b319f091fd9d1e2d07029e/src/python/py_transform.cc#L434) | Translation constructs a transform node. |
| [GeometryEvaluator, L1781 onward](https://github.com/pythonscad/pythonscad/blob/3f7ad65378b438f467b319f091fd9d1e2d07029e/src/geometry/GeometryEvaluator.cc#L1781) | Evaluation dispatches geometry operations to configured geometry paths, including Manifold and CGAL. |
| [GeometryEvaluator, L2104 onward](https://github.com/pythonscad/pythonscad/blob/3f7ad65378b438f467b319f091fd9d1e2d07029e/src/geometry/GeometryEvaluator.cc#L2104) and [GeometryCache](https://github.com/pythonscad/pythonscad/blob/3f7ad65378b438f467b319f091fd9d1e2d07029e/src/geometry/GeometryCache.cc) | Geometry caching uses tree identity strings and a bounded cost model. |
| [Forge ModelIR](https://github.com/brainboxemb/lib.py.cad.forge.DEV/blob/f94e2a531704a71dac18cbbc427729560ec00a01/src/forge/ir/model.py) | Immutable ordered roots, owner validation, parameter resolution and configuration. |
| [Forge BooleanIR, L530 onward](https://github.com/brainboxemb/lib.py.cad.forge.DEV/blob/f94e2a531704a71dac18cbbc427729560ec00a01/src/forge/ir/shape.py#L530) | Ordered target/tool intent; native revolve recognition in neutral IR warrants boundary review. |
| [Forge ShapeTranslator, L83 onward](https://github.com/brainboxemb/lib.py.cad.forge.DEV/blob/f94e2a531704a71dac18cbbc427729560ec00a01/src/forge/backend/solidcraft/translators/shape.py#L83) | PlannedCommand binds observed native results by dependency index; this is already a useful execution graph. |
| [Forge copy planning, L992 onward](https://github.com/brainboxemb/lib.py.cad.forge.DEV/blob/f94e2a531704a71dac18cbbc427729560ec00a01/src/forge/backend/solidcraft/translators/shape.py#L992) | Explicit copy dependencies use authored object identity; composed-cut lowering is already conservatively restricted. |
| [Forge native combine](https://github.com/brainboxemb/lib.py.cad.forge.DEV/blob/f94e2a531704a71dac18cbbc427729560ec00a01/src/forge/backend/solidcraft/commands/combine.py) | Native tool bodies are consumed, unlike immutable cached geometry values. |
| [Forge named edges, L253 onward](https://github.com/brainboxemb/lib.py.cad.forge.DEV/blob/f94e2a531704a71dac18cbbc427729560ec00a01/src/forge/backend/solidcraft/named_edges.py#L253) | Rebinding uses observed lineage and transformed geometric evidence. |
| [Forge Mitcad plan](https://github.com/brainboxemb/lib.py.cad.forge.DEV/blob/f94e2a531704a71dac18cbbc427729560ec00a01/src/forge/backend/mitcad/plan.py) | Bounded second-adapter contract: bottom-anchored Box, literal vertical fillet, simple centered through-all TOP Hole; explicit rejection outside qualified cases. |

PythonSCAD builds a CSG node graph through a native Python binding and evaluates it through OpenSCAD-derived geometry machinery. Forge instead retains typed authored intent and lowers it to backend-specific native commands, with observed handles in execution state. build123d/OCP is a complementary reference for exact B-rep operations, topology, placement and joints, rather than a replacement for a native editable timeline. Its [repository](https://github.com/gumyr/build123d) and [documentation](https://build123d.readthedocs.io/en/stable/) are follow-up sources, not a pinned source-level comparative audit in this review.

## Findings and proposed work packages

Priorities are relative within this research backlog, not urgency or changes to the accepted modeling sequence.

| ID | Priority | Proposal / review trigger | Expected evidence |
| --- | --- | --- | --- |
| A01 | P1 | Audit backend-specific policy in neutral IR, starting with native revolve join and feature validation. Review when related operations change. | Inventory semantics vs lowering, explicit design impact, existing public behavior preserved. |
| A02 | P1 | Compare topology and frames with build123d/OCP around S92/S94/S97; coordinate #317, #294, #302, #349 and #412. | Pinned sources, transformed/generated edge and face cases, ambiguity handling and saved parameter-edit checks. |
| A03 | P2 | Measure duplicated work and dependency needs on repeated couplers/patterns/assemblies. Derive a dependency view from existing IR only if useful. | Command count, planning/native time, memory, ownership and consumption analysis. |
| A04 | P2 | Review conservative operation lowering: adjacent moves, composed cuts, native patterns, sketch-first patterns and temporary-body lifetime. | Before/after geometry, native feature history, editability and named-reference regression evidence. |
| A05 | P2 | Review modular responsibilities when touching large modules. | Cohesive extraction with no public changes, cheap and native regression checks as appropriate. |
| A06 | P3 | Assess bounded independent geometry reference harness, build123d first and optional PythonSCAD mesh subset. | Pinned versions, shared subset, capability gaps, reproducible tolerance/units policy and independent expected results. |
| A07 | P3 | Benchmark cache candidates before adding infrastructure. | Repeated and cold runs, hit/miss counts, invalidation tests, memory budget, measured benefit. |

## Guardrails and design impact

- IR remains independent of execution and backend handles (REQ-002/003). Native lowering policy must not become a general semantic restriction merely because one adapter cannot implement a case.
- A dependency graph may be an analysis/planning view of existing IR; no new public graph syntax or speculative generic manager. Preserve distinct authored identities, occurrences, names, references and parameter expressions even when numeric geometry coincides.
- Separate reusable plan data, immutable exported/evaluated geometry and mutable session-owned native results. A cache key may require backend/runtime version, model semantics, units, parameter values or expressions, configuration, local frames and resolution settings. Never reuse consumed native IDs or cross-session handles. First measure existing native regeneration behavior; do not duplicate it.
- Reordering or combining features can affect native editability, topology, failure behavior, provenance, suppression and configuration. Geometry-only equality is insufficient. Optimize only demonstrated safe cases.
- Large modules observed at baseline: backend/solidcraft/backend.py 1,727 lines; ir/shape.py 1,598; backend/solidcraft/translators/shape.py 1,267; named_edges.py 440. These are review signals, not size limits. Extract responsibilities only for actual maintenance needs.
- Independent verification must distinguish exact B-rep comparisons from mesh approximations, record export tessellation/tolerances, and compare volume, bounds, connectivity and shape deviation as applicable. It cannot certify native editable history. Coordinate verification infrastructure with #374, avoid mandatory new expensive CI without approval.
- The second backend is only partially qualified (REQ-015); do not claim broad parity or add full adapters merely to validate abstraction. Capability rejection should remain explicit.
- PythonSCAD reviewed source headers are GPL-2.0-or-later with a CGAL linking exception. Study ideas and independently implement; do not copy GPL implementation into Forge. build123d repository declares Apache-2.0; any reuse requires license/notice review. Forge MIT preference remains subject to open licensing issue #359; do not claim an already settled source license.

## Next review and completion criteria

At relevant topology/assembly milestones or concrete consumer/performance triggers, revisit the applicable package. Record verified evidence, decision (adopt/defer/reject), dependencies and acceptance tests in individual scoped issues/change proposals. Follow AGENTS.md and obtain approval before architectural implementation. Keep the active modeling sequence and frozen snapshots unchanged. Research completion means each package has a justified disposition, not that every proposed optimization ships.

Limitations: initial selective source inspection only. No complete source audit, execution benchmark, independent geometric comparison or measured cache benefit. No new build123d or PythonSCAD adapter has been implemented. No urgent defect is established by this review.
