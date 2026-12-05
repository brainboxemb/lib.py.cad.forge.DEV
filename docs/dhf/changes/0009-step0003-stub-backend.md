# Change 0009 — Step0003 selectable stub backend

Status: maintainer approved continuation on 2026-11-30. Issue #17.
Baseline: qualified dev 0c1d3f95f51c54d9b64a006b61ecc05cec8344ce.

## Scope

Create an independent step0003 snapshot from step0002, keeping earlier
CAD sources unchanged. The public model remains one Box(60,40,10).
Retain Forge(), configure_backend(backend), open/close and optional
context management. Select SolidCraftBackend or StubBackend without
changing the user model.

## Contract

StubBackend implements the existing Backend ABC in-process. No SolidCraft
import, subprocess, kernel, native commands or external dependency.
It accepts one BoxIR, records its neutral intent, and returns deterministic
simulated execution/body identities scoped to the current session.
Opening a new session resets state and trace; repeated open/close are
idempotent. Explicit unsupported IR and capability errors use ForgeError.
Measurement, native save and screenshot are unsupported in the stub;
never return invented CAD measurements or screenshots. Record attempted
operations and their errors. Return independent copies of trace data.

Keep the CLI thin: --backend stub or solidcraft selects the implementation;
no backend still returns IR. Do not add a registry, geometry DSL or
orchestrator. Keep the SolidCraft translator and active session unchanged.

## Evidence and qualification

Unit tests prove lifecycle, identity sequencing, recorded neutral model,
unsupported operations and substitution through Forge. A clean installed
CLI runs the unchanged model with stub and verifies simulated results,
with no native runtime. A library integration verifies the recorded
session and writes separately labeled simulated evidence. The real
SolidCraft test retains independent measured geometry, native preview,
session trace and runtime version.

Generate separate stub execution and real backend observation indicators
in concept documentation. Only matching actual evidence may be labeled
observed. Pages links evidence from each example, without running CAD.
Use existing CI layers; do not introduce a second runner. Shared PR
preview claims the candidate while under qualification. No changes to
main library or production Forge. S4 remains multiple independent objects.
