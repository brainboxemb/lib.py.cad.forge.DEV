# Change 0007 — Top-level Forge naming

Status: maintainer approved in chat on 2026-11-30. Issue #13. Qualify before
using step0001 as the starting point for step0002.

Rename src/forge/engine.py to src/forge/forge.py and ForgeEngine to Forge.
Forge is the top-level system, not just a backend execution engine.
Programmatic entry point: from forge.forge import Forge.
Do not eagerly import Forge in the modeling package __init__.py; frontend
imports must remain independent of model loading and backend startup.
No obsolete alias is necessary in this experimental snapshot.

The public model.py, python -m forge CLI, ModelIR contract, serialized IR,
diagnostic codes and dependency directions remain unchanged. Preserve
concept ID execution.load-model while changing its public symbol.
Update source-only documentation extraction, architecture tests, README
and active architecture/design impact. Historical change documents retain
their historical names. No new orchestration class or backend in S1.
REQ-001/018/021/024/026 retain their acceptance criteria.

Run all S1 gates; publish fresh dev/main evidence and independently refresh
Pages before extending the next snapshot. Review source and generated API
reference for the new name.
