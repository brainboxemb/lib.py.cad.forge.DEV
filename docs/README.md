# Documentation map

Start here after the root AGENTS.md and README.md. Read only the
authoritative documents and live work records relevant to your task.

- [DHF](dhf/README.md): controlled engineering documentation.
- [Notes](notes/README.md): planning, handoff, research and proposals.
- [Public API](../api/): canonical public signatures, usage and API
  contracts; intentionally a separate root directory.
- [Executable examples](../examples/), [tests](../tests/) and
  [Pages source](../site/): executable implementation/evidence inputs
  and presentation, not duplicate sources of the formal contracts.

| Task | Start with |
| --- | --- |
| Understand the software architecture | [Architecture](dhf/architecture/README.md) |
| Understand what Forge must do | [Requirements](dhf/requirements/README.md) and relevant [specifications](dhf/specifications/) |
| Author or review a test | [Test architecture](dhf/architecture/testing.md), [traceability](dhf/architecture/traceability.md), and [verification authoring](dhf/verification/authoring.md) |
| Review constraints and deferred risks | [Design impact](dhf/risks/design-impact.md) |
| Change API or implementation | Relevant root API contract and DHF requirements/specifications, then [formal changes](dhf/changes/) |
| Work on the documentation site | [Documentation architecture](dhf/architecture/documentation.md) and [site instructions](../site/README.md) |
| Resume the current workstream | [Plan](notes/plan.md), live issues/PRs; use [handoff](notes/handoff.md) only if needed |
| Research older decisions | [Formal change records](dhf/changes/) and [history](dhf/history/) |

A proposal, draft change or historical record does not authorize implementation.
The current accepted product requirements, API, architecture and specifications
must agree; escalate a contradiction rather than silently choose one.
