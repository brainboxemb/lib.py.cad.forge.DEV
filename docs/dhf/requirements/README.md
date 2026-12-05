# Requirements and phases

Status: accepted baseline, issue #1. IDs are stable; phased allocation is not a promise that later features will be implemented. Each row has an observable acceptance criterion. Design consequences are tracked in [design-impact.md](../risks/design-impact.md).

| ID | Requirement | First proof | Acceptance criterion |
| --- | --- | --- | --- |
| REQ-001 | Public Python CAD API works without backend | S1 | Load a single-box Python model file returning a Shape directly using the engine in an environment without CAD runtime; the modeling API also works without importing engine or backend modules. |
| REQ-002 | Backend-neutral IR | S1 | Assert typed representation of centered box dimensions; no engine/backend imports. |
| REQ-003 | Inspectable IR | S1 | Produce deterministic JSON evidence of the example; serialization is not required for execution. |
| REQ-004 | Layered verification | S1 | Static, unit and script integration gates run independently. |
| REQ-005 | Generated API reference | S1 | Generate Markdown reference with public signature, types and docstring from source. |
| REQ-006 | Active backend communication | S2 | Execute real box operation and receive usable backend result or explicit failure; preserve request/result trace. |
| REQ-007 | Independent backend setup | S2 | Document pinned runtime, installation, health check and separate runtime test invocation. |
| REQ-008 | API-to-execution traceability | S2 | Link example API call, IR operation and observed backend action/result through an execution ID. |
| REQ-009 | Multiple independent objects | Later | Two boxes remain distinct in IR; no implicit union; frontend-only integration runs without CAD runtime. |
| REQ-010 | Transformations | S4/S5+ | Verify relative translation intent and actual geometry; Box defaults to centered XYZ. |
| REQ-011 | Boolean operations | S4–S6 | Verify union/difference semantics and resulting geometry. |
| REQ-012 | Geometric queries and references | Later | Query actual backend topology and resolve a reference or report ambiguity. |
| REQ-013 | Parametric modeling | Later | Change a parameter and verify dependent geometry. |
| REQ-014 | Feature history | Later | Preserve ordered model intent and distinguish feature identity from backend handles. |
| REQ-015 | Multiple backends | Later | Same supported public example executes on two backends; capability gaps explicit. |
| REQ-016 | Assemblies | Later | Distinguish reusable definitions, occurrences and placement. |
| REQ-017 | Configurations | Later | Verify selected configuration changes behavior with explicit defaults. |
| REQ-018 | Machine-readable API discovery | S1 | Export version/step-specific public API inventory, concept and source references without runtime. |
| REQ-019 | MCP integration | Later | MCP consumer obtains compatible discovery data and executes supported operations through public boundaries. |
| REQ-020 | Modeling skills | Later | Maintained skills link to current API and validated examples; unresolved symbols fail validation. |
| REQ-021 | Executable examples | S1 | Documentation includes the same example source exercised in integration tests. |
| REQ-022 | Independent snapshots | S1 | Install and test one pinned snapshot without importing another; from S83, keep only the active package in the development checkout. |
| REQ-023 | Efficient, centralized CI | S0/S1 | One shared active-only test entrypoint with validated layer selection; historical maintenance separate; build evidence separated from source. |
| REQ-024 | Readable object-oriented source and architecture | S0/S1 | Shared style rules configured and dependency boundaries checked; step review explains new owners. |
| REQ-025 | Concept overview and backend support | S1/S2 | Generate concept overview from API inventory; distinguish untested, unsupported and observed execution. |
| REQ-026 | Structured actionable diagnostics | S1 | Stable codes, source context when known, and actual unsupported Sphere rejection evidence. |
| REQ-027 | Selectable test connector | S3/S5 | Historical S3 uses StubBackend. S5 substitutes only the final connector while executing real backend translation and protocol/result handling; simulated evidence is labeled. |
| REQ-028 | Shared PR evidence | S2 closeout | One exclusive PR claim; publish candidate results including failure to build/pr and /pr/ without changing permanent lanes. |

## Phase gates

- S0 / step0000: bootstrap and prove only the necessary tooling alongside S1.
- S1 / step0001: load a Python model file containing one box, no backend. Review the entire source, IR, tests and API extraction before progressing.
- S2 / step0002: same public example, first real backend; SolidCraft is the proposed first target, subject to runtime setup review.
- S3 / step0003: selectable StubBackend; retain the real backend and prove stub operation independently. Change 0012 corrects the script contract in S1–S4 to return a Shape directly, without a public Model wrapper.
- S4 / step0004: Boolean Join (+ and |) and relative move, frontend and typed IR.
- S5 / step0005: execute relative move and Join through SolidCraftBackend with both native and scripted connectors.
- S6 / step0006: Boolean Cut (-) and Intersect (&) end to end.
- Later: order independent objects, transforms, queries, parameters, assemblies, configurations, additional backends and MCP by concrete use cases.

No later requirement authorizes speculative implementation in earlier steps. A new phase needs its own accepted change and review evidence.
