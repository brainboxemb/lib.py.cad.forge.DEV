# Change 0002 — Step 0000 / step 0001: one backend-free box

Status: implementation authorized by maintainer in chat on 2026-11-30. Issue #3. Qualification and final review remain open.

## Goal and scope

Deliver the smallest independently installable Forge CAD library with a single Box, its typed IR, executable example, layered tests, API/concept documentation and evidence. S0 supplies only tooling needed by S1. No orchestrator, engine, backend, generic Shape base class, model registry, runtime dependency, MCP service, or speculative feature system.

## Public example and semantics

~~~python
from forge import Box

model = Box(60, 40, 10)
~~~

Proposed contract: dimensions in mm along X, Y, Z; XY centered at origin and Z starts at 0. The expected bounds are X [-30, 30], Y [-20, 20], Z [0, 10]. The origin convention is a proposal, not inherited from a backend. Accept int/float finite strictly positive values, excluding bool; normalize to float. Invalid types raise TypeError and invalid numerical values raise ValueError. A box represents intent only, with no side effects on creation. No geometry generation or volume claim in S1.

Use an explicit public `Box.to_ir() -> BoxIR` inspection method; expose `BoxIR` in the documented `forge.ir` module, not an accidental public frontend export. Box owns creation of intent, with the dimensions stored once in an immutable typed BoxIR. The IR owns dimension invariants so direct construction cannot bypass them; avoid duplicate validation. A frozen dataclass is sufficient for BoxIR. Use ordinary public constructor and direct methods rather than a factory or wrapper stack. No automatic context/global model collection. S3 will decide explicit multi-object representation; do not pre-build a Model class now.

Evidence JSON (not a protocol or a public persistence promise):

~~~json
{"type": "box", "length": 60.0, "width": 40.0, "height": 10.0}
~~~

Coordinate convention is documented by the operation contract rather than repeated per node until a use case needs different alignment. The example is the actual script executed by the integration test. Evidence code consumes the returned IR using a small explicit serialization path; the frontend never writes files implicitly.

## Proposed source layout

~~~text
step0000/
  README.md
step0001/
  README.md
  cadlib/
    pyproject.toml
    src/forge/
      __init__.py
      frontend.py
      ir.py
  examples/
    single_box.py
  tests/
    static/
    unit/
    integration/
tools/
  pyproject.toml
  src/forge_dev_tools/
    ...
.github/workflows/
  ci.yml
ci.yml
build.yml (optional branch-local override)
~~~

Keep simple modules rather than packages with one-line reexports. Public import is `from forge import Box` with explicit `__all__`. Distribution name `forge-dev-step0001` is separate from production Forge; Python 3.12 is the initial tested baseline, matching the library template. The library has no third-party runtime dependency. Every step has its own installable distribution and isolated test process; root tooling does not provide CAD behavior. S0's README explains the shared tooling; no empty library snapshot.

## Coding standards and local gates

Apply meta.cad.solidcraft's Google style and high-level-first rules, including tests and support code. Pin actual development/tool versions after resolving and testing them. Proposed root tools: Ruff formatter and lint (including Google docstrings on public library API), Mypy for library/tool type annotations, Pytest and pytest-cov, Griffe, YAML parser for configuration. Keep development tools out of the library dependency list.

L0: formatting/lint, type checks, targeted AST tests for forbidden dependency directions and public-before-private definitions with genuine definition-time exceptions. L1: Box construction/IR values, invalid type/value cases including NaN/infinity, immutability and direct IR validation. L2: execute examples/single_box.py via a separate installed-package process or equivalent clean subprocess, assert exact independently specified IR, validate generated documentation and evidence. Prove import/run in a fresh library-only environment with no CAD dependencies. Test tooling and override validation with cheap tests. Do not duplicate every assertion at each layer. No L3/L4 tests or backend runtime in S1.

## Generated documentation

Use Griffe as first extraction implementation: static load of the explicit source root with allow_inspection=False and Google parser; verify alias resolution for public Box and direct BoxIR symbol. References: https://mkdocstrings.github.io/griffe/guide/users/loading/ and https://mkdocstrings.github.io/griffe/guide/users/navigating/. Ruff Google docstring convention: https://docs.astral.sh/ruff/settings/.

Extract public signatures, types, docstrings, source paths and symbol identifiers. Build a minimal Forge-owned API inventory (do not expose the entire Griffe data model as an MCP contract). Group Box under Primitives / stable concept key primitives.box; use a small explicit static concept mapping adjacent to API/docs ownership only if source module grouping is insufficient. IR inspection types are marked separately from modeling operations. Generate Markdown reference and concept overview from inventory, include source example and link to actual IR evidence. Mark backend execution as not tested / not present in this step. No runtime decorator, second documentation website or MCP implementation. Check the generated references match exports and resolve to existing examples.

## Central CI and selection

Reviewed template.cad.library docs/manual.md, docs/design.md and cadlib/pyproject.toml: its library owner is a single cadlib root and its build override uses library/modules/models/api_probes; it cannot be assumed to support independent step snapshots. Reuse its ownership principles and proven Python packaging. Do not copy the full CAD runtime/model pipeline. Use one repository-local lightweight step runner and one shared workflow for all step owners; if a reusable CI change is necessary, prove it first in the appropriate template/CI owner through a separate approved change. Do not modify those repositories in this change.

Proposed root ci.yml owns allowed steps, required test layers and default selection. Optional root build.yml is a validated work-branch override, e.g.:

~~~yaml
schema: 1
branch: issue/3
steps: [step0001]
layers: [static, unit, integration, docs]
~~~

Unknown/duplicate steps or layers, empty selection and branch mismatches fail explicitly. Docs here denotes generation/validation; not a new verification layer. Local and PR exploratory runs can select subsets, but required PR acceptance still proves all applicable S1 gates; partial evidence cannot qualify a merge. Stable main/dev publication uses the configured default qualification, never a branch override. No duplicated workflows per step. Defer heavier runtime selections until S2. Use minimal CI, not a bespoke general scheduler. Documentation-only changes should use lightweight validation where safe.

Source branches main/dev/issue; normal issue PR to dev, stable promotion to main. The approved bootstrap PR #2 used a normal squash before any automated merge policy existed. Do not adopt direct merges as a general bypass if a policy is later installed. Build output goes to build/dev and build/main only from successful permanent-branch runs; PRs produce downloadable artifacts without writes to permanent evidence. Use explicit source SHA, branch and manifest, guard against stale source and concurrent publications, restrict write permissions to publishing job, avoid recursive workflow triggers, and preserve unaffected snapshot evidence. If safe publication needs template changes, report the gap rather than claim publication works. No Pages at S1.

## Evidence contract

~~~text
build/step0001/
  manifest.json
  tests/
    unit.xml
    integration.xml
    coverage.xml
  examples/single_box/
    ir.json
  docs/
    api.json
    reference.md
    concepts.md
~~~

Manifest records step, exact source commit when available, selected gates, outcomes, dependency versions and relative artifact paths. Failed/skipped work is distinct from verified. Unit IR evidence only for meaningful cases, not each test. No fabricated backend commands, CAD model, preview or geometry verification. Generated files are not tracked on source branches.

## Requirements and design impact

REQ-001–005: pure public modeling/IR and script-based evidence. REQ-018/021/025: public discovery, executable example and generated concept/reference views. REQ-022–024: isolated snapshot, shared lean tooling, explicit import and readability rules. REQ-006–008 and later execution features are deferred. The neutral IR and immutable values leave later runtime state separate; S2 may need operation correlation identifiers and an explicit engine entrypoint, S3 may need a model root. None is added speculatively. S1 does not guarantee future API or IR compatibility.

## Acceptance checklist

- [x] Review and accept this change before coding.
- [ ] Readable complete source with actual module/class/line overview and dependency diagram.
- [ ] Fresh install and executable single-box example with no backend.
- [ ] All required static/unit/integration/documentation gates green locally and in PR CI.
- [ ] Inspect generated API JSON, Markdown reference/concepts, IR and test results; trace to exact source.
- [ ] Shared workflow and validated override demonstrated; safe permanent build publication verified on the relevant lane or explicitly blocked and separately tracked.
- [ ] Review source and evidence with maintainer before starting S2.

Open decisions: exact tool pins and implementation details after approval; first real backend protocol/setup reserved for S2. Proposed geometry origin, API inspection method and package/module names are reviewable decisions in this change.

## Maintainer correction — model file loading (2026-11-30)

S1 must accept a user-owned model.py. Introduce a separate installable Forge Engine package for loading only. It executes a trusted Python file, retrieves its explicitly named model (a Box), and returns typed IR in memory. The CLI prints inspection JSON; JSON is not the engine communication protocol. No backend, session, orchestrator or compiler is required. The library remains independently installable. Missing or unsupported model results fail explicitly. This is Python execution, not a sandbox or static parser. The integration test calls the engine CLI rather than implementing model loading in test code.

This supersedes earlier S1 statements excluding the engine: S1 adds only the loader; S2 adds active backend execution. REQ-001/003/021 include the engine entry point; REQ-006–008 remain S2. The public modeling API remains unchanged.

## Proposed layout revision — one Forge package (2026-11-30)

Status: accepted in maintainer chat on 2026-11-30; supersedes the earlier source
layout and separate engine distribution. The owner boundaries
remain, but do not require separate Python installations. Each step has one
pyproject.toml and one src/forge package. Forge is the overall system, not a
second package alongside its own frontend and IR.

~~~text
step0001/
  pyproject.toml
  src/forge/
    __init__.py
    __main__.py
    engine.py
    frontend/
      __init__.py
      box.py
    ir/
      __init__.py
      box.py
    backend/
      __init__.py
  examples/
    model.py
  tests/
    static/
    unit/
    integration/
~~~

The backend namespace is deliberately empty in S1. In S2, add
backend/solidcraft/ with its own implementation and setup documentation.
Future backend types each receive their own subpackage. Do not introduce a
backend registry, base class or runtime adapter before it has a concrete use.
Add orchestrator.py at package level when active execution needs coordination.

Public modeling import remains from forge import Box. The public CLI becomes
python -m forge path/to/model.py. ForgeEngine.load_model is the small model-file
entry point; it executes trusted Python and returns typed IR. The frontend
depends on IR, not on the loader, orchestrator or backend. IR has no internal
Forge dependencies. Backend-specific dependencies must remain optional and
are not imported by the frontend or top-level modeling API. Separate source
ownership is enforced by import-direction tests, not by distributing the
engine and modeling API as separate packages.

Impact: simplify step installation, CI source discovery, documentation
extraction, and integration tests. Replace separate library/engine install
test with a backend-free install and proof that importing the modeling API
does not load execution/backend modules. Retain the actual model.py CLI test.
Keep one standalone distribution per step. No behavior changes to Box or IR
are needed for this layout revision.

## Object-oriented implementation (2026-11-30)

The maintainer explicitly requests OO from the first step. Use a high-level ForgeEngine object in forge.engine, with load_model implemented directly as its method. No separate loader object or forwarding layer. The engine is stateless in S1; do not invent session state. Box owns its immutable BoxIR value by composition. Add inheritance only with a real shared contract, not simply because more shape types are expected. The backend namespace is reserved, but no backend class is implemented. In S2 backend objects will own active communication and state. Public API inventory includes the engine entry point separately from modeling primitives and IR inspection types. CLI: python -m forge examples/model.py. One installed distribution per step; importing Box must not load engine/backend modules.

## CI runner correction (2026-11-30)

The maintainer requests a single runner per workflow execution. Replace the sequential qualification/publication jobs with mutually exclusive PR and permanent jobs sharing one composite qualification action. Permanent publication runs as the final step of the same job, consuming build/ directly. PRs retain read-only permissions and downloadable evidence; permanent lanes have write permission and publish only green evidence. No second checkout, runner allocation or artifact download is needed. Superseded PR runs are cancelled. Build branches are created by the first successful permanent publication, not by a PR run.
