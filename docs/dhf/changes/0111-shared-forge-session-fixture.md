# Change 0111 — T04 shared Forge session lifecycle pilot

Status: bounded fixture/migration slice under maintainer-approved program #374. Baseline dev `84b660a9d8fe6f9395efd8960895653f5ddeac47` (accepted S85 plus governance/acceptance documentation). Reserve 0110 for concurrent modeling; coordinate numbering if it changes. No modeling step/API/IR/source/runtime/qualification scope change.

## Design impact

REQ-004/023/024. Keep the existing session-scoped runtime_batch and function-scoped native_case/native_workspace. A backend-only test must still use native_backend/native_session and never construct Forge. Full Forge integration needs a shared context-manager fixture that owns Forge creation, adapter configuration, open/close, and per-phase trace. Reopening must use a fresh Forge and backend on the same saved document/workspace. No shared CAD document/session state between cases. No generic wrapper class, no new runtime abstraction.

## Ordered work and acceptance

1. Introduce forge_session in tests/conftest.py as a factory context manager accepting the existing output/command and optional trace filename. Use Forge's normal context manager, not a second manual lifecycle. Always capture trace after the context exits, including failed test bodies. Preserve existing adapter fixtures.
2. Prove normal lifecycle, fresh reopen and exception cleanup using the actual Forge engine with a controlled fake adapter (no native runtime). Test only observable lifecycle and trace; no product behavior changes.
3. Migrate existing historical-cap Forge integration module only: replace repeated setup/reopen blocks with the new factory, retain original test names, parameters, model inputs, queries, saves, expected assertions and native scope. Add per-phase traces without replacing geometry evidence. Check the concurrent modeling PR does not edit this module.
4. Qualify static, source integration and existing primary native gate on the independent candidate. Compare exact native node IDs and unchanged geometry assertions. Full exact-head qualification of a compatible combined modeling step remains required before acceptance; do not merge onto already archived S85 or overwrite the modeling branch's build.yml.

## Boundaries

Do not migrate all legacy tests here, change runtime batching, broaden primary native scope, or add duplicate native behavior tests. A direct native_forge convenience fixture and reusable evidence/query helpers can follow when a concrete consumer needs them. Preserve explicit Arrange/Act/Assert and independent numerical expectations. Report lifecycle overhead and native timings diagnostically, not as a hard speed requirement.
