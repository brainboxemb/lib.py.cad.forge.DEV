# Change 0018 — Test the backend through a stub connector

Status: maintainer approved 2026-11-30; issue #36; PR #35.
Supersedes S5 StubBackend in change 0016; S1–S4 stay unchanged.

## Boundary and use

Forge selects SolidCraftBackend. Backend translates IR, binds observed
result identities, executes and interprets native responses. SolidCraftSession
owns JSON-RPC negotiation, request IDs, serialization, validation and
trace. Only the final line-oriented connector is substituted.

    Forge -> SolidCraftBackend -> SolidCraftSession -> Connector
                                                      |-- SolidCraftConnector
                                                      |-- StubConnector

The connector opens/closes, sends a serialized request line and receives
a serialized response line. SolidCraftConnector owns subprocess, stdio,
reader thread, timeout and captured stderr. StubConnector owns a finite
script of independent expected request/response exchanges and rejects
unexpected or unused exchanges. Neither connector knows IR or CAD semantics.
No test-only branches in translation or result parsing.

    forge.configure_backend(SolidCraftBackend(connector=StubConnector(exchanges)))

Default backend construction uses SolidCraftConnector; CLI selects the
same backend with --backend solidcraft and optionally --connector-fixture
<JSON file>. Remove S5 --backend stub and the StubBackend package.
ExecutionResult identifies backend solidcraft and adds simulated (default
false). Tests with scripted responses are always labeled simulated, never
measured native geometry. Stub does not fabricate geometry or native files.

## Evidence and acceptance

Exercise the same backend/session using independent scripted JSON-RPC
fixtures for box, move, union and chained/translated union. Verify exact
requests, IDs, response handling, observed body target, lifecycle, tool
errors, malformed replies, unexpected requests and unused exchanges.
Keep real runtime tests and geometry evidence separate. Update generated
API support validation to distinguish historical StubBackend evidence
from S5 scripted connector evidence; no simulated native qualification.
No geometry or public modeling changes. REQ-027 now proves connector
substitution in S5; original S3 proof remains historical.
