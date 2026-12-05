# Change 0006 — Step0002: first real backend

Status: implementation approved in maintainer chat on 2026-11-30 after
S1 naming correction. Issue #12. Qualification pending.

## Goal

Execute the existing single-box user model on a real SolidCraft runtime
without changing the public modeling script or coupling the engine to Box.
Retain step0001 unchanged and independently executable.

~~~python
from forge import Box, Model

model = Model(Box(60, 40, 10))
~~~

Expected geometry in millimeters: one solid, bounds X [-30,30],
Y [-20,20], Z [0,10], volume 24000 mm³. These are independent acceptance
expectations, not values copied from the backend output.

## Responsibilities and public contract

Copy the accepted S1 source as the starting point of step0002, with its own
distribution metadata and isolated tests. Do not import from step0001.

~~~text
step0002/
  pyproject.toml
  runtime.yml
  src/forge/
    forge.py
    frontend/
    ir/
    backend/
      solidcraft/
        ...
  examples/model.py
  tests/static/
  tests/unit/
  tests/integration/
  tests/backend/
~~~

The Forge.load_model(path) -> ModelIR contract is unchanged. Add
a separate execution entry point that accepts a ModelIR and a backend
object, and returns a typed execution result. The backend is injected;
loading remains usable without backend installation. A single concrete
backend object owns SolidCraft communication, translation, lifecycle and
backend-specific handles. A small backend interface is justified by
substitution in controlled tests and by the future second backend. Do
not add a registry, compiler hierarchy, orchestration manager or a generic
command language. Introduce a separate orchestrator only if it owns
substantial coordination that cannot be kept clearly in the engine.

ModelIR and ShapeIR carry intent; no backend IDs, file paths or SolidCraft
command names in frontend or IR. Dispatch on concrete geometry belongs
inside the SolidCraft backend, never in the generic engine or CLI.
Unsupported IR produces a structured backend diagnostic, not a silent skip.
Backend results are separate from input intent. CLI selection is explicit
(proposed --backend solidcraft); existing backend-free invocation still
returns inspection IR.

## Runtime and communication

The owning docker.cad.solidcraft main currently pins RUNTIME_VERSION=0.3.8
and SOLIDCRAFT_VERSION=0.50.0 in versions.env. This is a source observation,
not proof that an immutable v0.3.8 image is available. The runtime owner's
plan still describes v0.3.7 as the latest published release. Resolve the
actual released image and digest before implementation; do not silently
use edge, latest, or assume a newer release is qualified.

Use the role image ghcr.io/brainboxemb/cad-solidcraft:<verified immutable
tag>, configured in step0002/runtime.yml, not hardcoded in ci.yml.
Record exact image digest, CLI version and command capabilities.
The runtime's own smoke script demonstrates solidcraft-cli commands,
solid.box, run --results --json-out --save and snapshot. Investigate the
supported live/interactive API first. Prefer a stateful session if it has a
stable supported contract; otherwise use the documented result-bearing CLI
with explicit persisted model/session state. Do not claim a live session
from a file-only compilation. Do not invent commands or geometry fields:
inspect the actual runtime registry and responses for the chosen version.

The backend must receive actual results, inspect their success and use the
returned identity or saved design for a subsequent actual geometry query.
A generated command list alone is not acceptance. Use the supported
geometry query mechanism to verify actual solid count, bounds and volume.
If the chosen runtime cannot expose a required measurement, record the
gap before changing the verification contract. Backend-specific transport
format is not the public Forge model representation.

## Diagnostics and evidence

Reuse ForgeError conventions. Define stable backend diagnostics for
runtime unavailable, unsupported operation, command failure and invalid
response; include execution/operation correlation and underlying cause.
Keep source location where known, never fabricate it.

Capture actual evidence under build/step0002/examples/single_box/:
- ir.json (existing frontend contract)
- execution.json (correlation ID, IR shape index, actual requests/results)
- verification.json (expected, observed, tolerance, pass/fail per check)
- native design and preview if produced by the runtime
- version/setup and command logs with provenance in the manifest

Generate a concept/backend execution overview linked to API symbol,
IR operation and observed request/result. No inferred success from a
render alone. Pages displays these artifacts without running CAD, labels
expected vs measured values, links native artifacts directly, and renders
actual preview only if present.

## Qualification

Extend the shared runner with explicit backend setup/health and backend
test checks; keep backend-free checks independent of runtime availability.
One GitHub runner per workflow, use the existing role image only for the
runtime-dependent stage. No additional GitHub runner for backend or Pages.
The all-step regression includes step0001 and step0002 in isolated
environments. Continue-on-error preserves frontend evidence when runtime
setup fails; failed or blocked required checks cannot publish green builds.

Unit: fake transport/result tests cover command translation and explicit
failure paths. Integration: real unchanged model.py in a backend-free
environment. Backend: real runtime, one solid, actual geometry checks,
trace and native result. Test missing runtime and unsupported IR without
adding a fake public Sphere implementation. Verify that step0001 remains
green in all-step mode. Review actual source and evidence before S3.

REQ-006/007/008/025 are the new phase targets; retain REQ-001–005,
018/021–024/026. S3 remains two independent objects without backend.

Open decisions: exact immutable runtime release and digest, supported
transport and query contract, execution result shape, CLI syntax and
numeric tolerances. No backend code or runtime dependency is authorized
until this change is accepted.

## Concrete implementation decision

The S1 naming correction is integrated and qualified on dev. Use the existing
qualified runtime v0.3.8 / SolidCraft 0.50.0 as initial baseline: the runtime
owner main now declares v0.3.9 / 0.52.0 but v0.3.9 is not yet a resolvable tag.
v0.3.8 resolves to f17443bd0e38745ec4f0b5106439270749b00469; the production
Forge reference capture identifies this image and CLI version. Actual image
pull, digest and CLI version remain required evidence.

Upstream v0.50.0 docs/mcp.md documents persistent headless stdio JSON-RPC:
initialize, tools/call, execute, measure(summary=true), save and screenshot.
Use the native SolidCraft process directly as a stateful backend transport,
not a Forge MCP server or extra proxy. The registered solid.box supports
corner placement; use [-length/2,-width/2,0]. Query actual measured geometry
after creation in the same process, using the returned created body identity.
Keep the wire protocol inside backend/solidcraft/. The public model script
is unchanged. Verify with a real runtime before acceptance.

## Frontend package structure

The maintainer requests a dedicated frontend/shapes package before adding
more geometry. Model remains in frontend/model.py because it owns a model
collection, not geometry. The abstract Shape contract and concrete Box
implementation move to frontend/shapes/shape.py and box.py. Future geometry
classes belong in this package; do not add placeholders. Public imports
from forge remain unchanged. Preserve step0001 as a frozen snapshot.
No IR restructuring is included in this change.

## Explicit IR-to-command translation

The maintainer clarified that backend geometry mapping must be identifiable
as its own responsibility. Implement backend/solidcraft/translation.py as a
pure mapping from ModelIR to native command dictionaries. It owns supported
IR types and their native command parameters. SolidCraftBackend consumes
the translated command sequence and actual responses; it must not import
BoxIR or hard-code solid.box. SolidCraftSession owns transport and process
lifecycle only. Test translation directly without a runtime, including
unsupported IR and the coordinate convention. Keep actual execution
evidence and record the translated commands alongside the session trace.
No generic command DSL, registry, compiler hierarchy or frontend change.

## Object-oriented library and native commands

The maintainer requests an identifiable OO chain: Box (public frontend),
BoxIR (neutral intent), BoxCommand (native operation). Supersedes the
dictionary-valued translation design above. Keep all functionality in the
importable forge library. Example scripts and the CLI consume its API;
they do not implement modeling, translation or backend behavior.

Use immutable backend-specific command objects in
backend/solidcraft/commands/. The Command contract defines to_dict(),
used polymorphically by the execution coordinator. BoxCommand owns typed
native parameters and the solid.box payload. SolidCraftTranslator owns the
model scope and selection/conversion of supported IR types. It provides
model and individual shape translation through its public methods.
SolidCraftBackend composes the translator and session; neither it nor
the session knows concrete shape or command classes. No standalone
translation script, generic command DSL, registry or extra factory.
The JSON representation is created at the native communication boundary.

Record concrete command types and the corresponding native payload in
execution evidence. Tests prove Box -> BoxIR -> BoxCommand, independent
payload serialization, unsupported IR diagnostics and actual transmitted
commands. The real runtime test still verifies measured geometry. Preserve
step0001 and the public user model. Qualify on dev without promoting main.

## Library lifecycle and independent operations (approved)

The maintainer approved the correction in PR #15. Forge(backend=...) owns
open/close and context management. Forge() remains backend-free.
execute(model) returns actual created identities and execution ID. It
does not measure, save, screenshot, create output directories or write
evidence. The session remains active until explicitly closed.
measure(), save(path), and screenshot(path, view, width, height, grid, axes)
are independent Forge methods. Screenshot defaults belong to Forge.
The backend returns PNG bytes; Forge writes only the requested file.
The SolidCraft workspace is a filesystem permission boundary, not a
mandatory evidence destination. Transport retains request/response history
in memory. The qualification client writes evidence and checks geometry.
No artifact paths are required in ExecutionResult. A failed screenshot
cannot change an already returned execution result. Preserve the typed
Box/BoxIR/BoxCommand chain. No additional orchestrator or configuration
framework for this slice.

## S2 closeout evidence

The qualification client persists session.json as the complete parsed
request/reply transcript and session.md as the readable representation
(image payload abbreviated only in Markdown). execution.json references
session.json and records command types and the execution correlation ID.
Assert matching request/reply IDs and explicit operation order in the
real runtime test. Correct the three Ruff formatting failures from run
46389945876. Shared PR evidence publication is tracked in #16; the
maintainer-selected next phase is selectable StubBackend (#17), replacing
the previous S3 ordering. No S3 implementation in this change.

## Explicit backend configuration (approved)

The maintainer approved replacing constructor injection through
Forge(backend=...) with Forge() and configure_backend(backend).
Configuration does not start a runtime. Open/close and the optional context
manager remain separate lifecycle operations. An active backend cannot
be replaced: report BACKEND_ALREADY_OPEN and preserve the current session.
After close, another backend can be configured. Backend-free loading
remains unchanged. Update the CLI, examples, API inventory and tests.
Do not add a backend registry or start step0003 in this correction.
