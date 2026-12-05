# External architecture evidence — decisions adopted in the OO design

Status: design review addendum, not implementation. Reuse the earlier accepted research note [external CAD architecture review](../external-cad-architecture-review.md), issue #418 and merged PR #419. That note is research, not a second roadmap. The original DSD did not explicitly trace its decisions to all seven research findings; this addendum supplies that trace and a focused new build123d source inspection.

## Pinned evidence and scope

- Earlier Forge baseline S90 f94e2a531704a71dac18cbbc427729560ec00a01; current layout review S97 9956a0bac933980c0505c434eaac86f4c48a7cd4.
- PythonSCAD 3f7ad65378b438f467b319f091fd9d1e2d07029e: source evidence and limitations are in #419's research note. Its Python primitives, transforms and CSG construct authored nodes; evaluation and cache policy live separately in GeometryEvaluator. No new PythonSCAD execution or full source rereview here.
- build123d v0.13.0 [38effd343e1508964673faf59300a5cc68fbedc1](https://github.com/gumyr/build123d/tree/38effd343e1508964673faf59300a5cc68fbedc1), tag resolved to exact commit in this review. Selective source reading, not a complete audit or executed B-rep comparison. This is new source-level evidence beyond #419, which treated build123d as follow-up reading.

| Source evidence | Observation | Forge design consequence |
| --- | --- | --- |
| PythonSCAD py_primitives.cc / py_csg.cc / py_transform.cc and GeometryEvaluator.cc, pinned in #419 | Authored graph separate from evaluated geometry; evaluator dispatches different geometry paths | Adopt A: immutable neutral relationships; B: adapter-owned lowering. Do not create a second IR or evaluate model geometry in authoring |
| PythonSCAD GeometryCache, pinned in #419 | Geometry cache with identity strings and bounded cost | Defer caching. Native mutable/consumed handles and owner-local history are not cacheable geometry values |
| [build123d Shape operators and shallow copy, L1097–1169](https://github.com/gumyr/build123d/blob/38effd343e1508964673faf59300a5cc68fbedc1/src/build123d/topology/shape_core.py#L1097-L1169) | Shared Shape operators validate dimension and delegate to fuse/intersect; shallow copies can share underlying topology | Adopt common operand behavior and explicit definition/occurrence distinction. Do not confuse material union with assembly placement or force receiver-dependent Hole/Boss to inherit independent Shape |
| [build123d Location, L1739 onward](https://github.com/gumyr/build123d/blob/38effd343e1508964673faf59300a5cc68fbedc1/src/build123d/geometry.py#L1739), [relative/absolute placement, L1800–1911](https://github.com/gumyr/build123d/blob/38effd343e1508964673faf59300a5cc68fbedc1/src/build123d/topology/shape_core.py#L1800-L1911) | Location is a dedicated geometric concept; absolute vs relative and mutating vs copied operations differ explicitly | Adopt D1: one neutral frame-composition policy; keep existing immutable Forge move/copy semantics. Do not copy OCCT mutation or introduce OCP in neutral IR |
| [build123d GridLocations, L1220–1290](https://github.com/gumyr/build123d/blob/38effd343e1508964673faf59300a5cc68fbedc1/src/build123d/build_common.py#L1220-L1290) | Rectangular placement distribution owns pitch/count/alignment independent of shape family | Adopt generic pattern distribution/source semantics; keep native associative feature patterns. Do not copy its explicit location expansion as the native Forge execution algorithm |
| [build123d ShapeList.filter_by, L3465 onward](https://github.com/gumyr/build123d/blob/38effd343e1508964673faf59300a5cc68fbedc1/src/build123d/topology/shape_core.py#L3465) | Selection is based on actual observed geometry, normals, tangents and tolerances | Adopt D1/C distinction: observed selection vs authored datum; preserve uniqueness and explicit ambiguity failures. Do not accept the first approximate match |
| [build123d ShapeHistory, L1–110](https://github.com/gumyr/build123d/blob/38effd343e1508964673faf59300a5cc68fbedc1/src/build123d/topology/history.py#L1-L110) | Kernel reports unchanged/modified/generated/removed sub-shapes; histories can be chained | Adopt explicit separation of authored operation ancestry and adapter-observed topology provenance. Preserve distinction between surviving, generated, split, removed and unobserved faces/edges. Native SolidCraft may not report the same evidence; absence of evidence is not proof of unchanged topology |
| build123d package topology/, geometry.py, objects_*, operations_* (pinned tree) | Separates topology, objects, geometry and operations; does not eliminate every type check | Adopt cohesive ownership and explicit boundaries in L/B, not literal copying of its directory names or an isinstance-count target |

## Disposition of original research findings

| #418 finding | Decision | Where it is delivered / evidence |
| --- | --- | --- |
| A01 IR versus native policy | Adopt | A and L: neutral selection validity is separate from native capability. Move native revolve-join eligibility out of neutral IR as described below |
| A02 topology and frames | Adopt bounded principles | A/D1/C: authored identity, frame and observed topology separate; test transformed, generated, missing and ambiguous faces; preserve existing native lineage rather than implement a new topology engine |
| A03 dependency and repeated work | Adopt only existing dependency view | A/B/C: exact dependency indices, copy scheduling, occurrence ownership and liveness. Measure plan and native commands; no second graph or cache |
| A04 safe lowering optimizations | Adopt bounded guardrails | A2 native patterns; B preserves direct operations and command counts. Defer unrelated transform fusion and other optimizations until separately demonstrated |
| A05 module responsibilities | Adopt | L/B/C and DSD file ownership; no move for appearance alone |
| A06 independent geometry reference harness | Defer infrastructure | Existing analytic expected values, saved STEP and native timeline tests suffice for this refactoring. Optional independent build123d/OCP comparison later on a shared subset; coordinate test track #374; no mandatory new engine or CI lane |
| A07 caching | Defer | Measure command/query count, memory or cold/warm timing before designing a cache; never cache live CAD IDs across sessions |

### Specific design correction: native revolve eligibility

Current S97 BooleanIR.is_native_revolve_join() is a native lowering restriction in a neutral class. Existing legacy pattern source indices and named-feature rules also use the bounded revolve-join form. Do not simply move that method and import the adapter from IR. During A1, preserve the old inspection/authoring compatibility predicate as a neutral *authored form* predicate: Boolean join, revolve operand, unshifted and unnamed. Name it for those structural facts (e.g. is_direct_revolve_join), not for native support. Update neutral legacy history/naming callers to the structural predicate. During A2/B, native eligibility and exact feature realization are decided solely by SolidCraft lowering; other adapters may reject with their own capability diagnostic. Existing legacy source_step ordering, error phases and named feature examples must remain unchanged. Do not extend structural acceptance to unqualified native results. This explicitly supersedes any wording in A–E that suggests a native-support predicate belongs in neutral IR.

### Specific design correction: topology is not operation history

A receiver-history node tells which authored operation applied to a receiver, not what happened to each face. A/D1 must retain existing observed shell/named-edge mapping and fail closed on missing/split/ambiguous evidence. C retains native feature/face binding and owner scope. Do not design a universal persistent TopologyHistory class solely from build123d's example: first prove the adapter can report the necessary observations and that two consumers require the same representation. Reuse the existing observed reference interfaces. No additional queries for unchanged non-demanded operations.

### Scope limits

The source evidence supports the responsibility design, not actual Forge native feasibility. No copied upstream source, no new dependency, no runtime benchmark, no OCP installation, no PythonSCAD/build123d adapter, no joint solver. PythonSCAD GPL and build123d Apache-2.0 obligations remain as in #419; study and independently implement ideas, no code reuse proposed. The Forge licensing question remains separate. These decisions do not close #418 or alter approved S98–S101 ordering. The existing external review remains authoritative evidence for its historical baseline; this addendum documents what we adopt and defer.
