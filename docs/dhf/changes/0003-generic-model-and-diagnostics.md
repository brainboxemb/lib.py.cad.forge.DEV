# Change 0003 — Generic model loading and diagnostics

Status: implementation authorized in maintainer chat on 2026-11-30; qualification pending. Issue #5. Correct the
unaccepted step0001 architecture on dev; do not extend backend scope.

## Problem

The existing ForgeEngine imports Box and BoxIR, returns BoxIR, checks the
concrete Box type, and the CLI hard-codes a box discriminator. The first
example must not define the engine's supported type contract. Missing API
symbols and Python script errors currently surface as unstructured exceptions.

## OO model contract

Proposed explicit user model:

~~~python
from forge import Box, Model

model = Model(Box(60, 40, 10))
~~~

ForgeEngine.load_model(path: Path) -> ModelIR executes the trusted file
and requires a Model result. Model owns its geometry object(s), converts
them polymorphically into ModelIR. Use a small abstract Shape contract with
to_ir() -> ShapeIR and a neutral ShapeIR contract with explicit serialization
responsibility; Box and BoxIR implement their respective contracts. ModelIR
owns an immutable tuple of ShapeIR values. No engine import or type switch
for concrete primitives. Serialization delegates to each IR object's own
method, rather than a hard-coded discriminator in the CLI. Keep conversion
and geometry validation in the owning objects. Only one shape is qualified
in this step; two-object acceptance remains step0003. The exact model
constructor syntax and contract names are proposed, not frozen.

Proposed structure additions: frontend/model.py, frontend/shape.py,
ir/model.py, ir/shape.py and diagnostics.py. Use abstract base classes only
for real common behavior/substitution; no Shape factory, manager or global
registry. A test-only alternate shape/IR can demonstrate polymorphism without
implementing a second public primitive.

Example successful IR:

~~~json
{
  "type": "model",
  "objects": [
    {"type": "box", "length": 60.0, "width": 40.0, "height": 10.0}
  ]
}
~~~

## Diagnostics

Add a small typed ForgeError exception carrying a machine-readable diagnostic
(code, message, phase, optional source location and details). Stable codes
are independent of Python exception message text. Preserve original
exceptions through chaining. Use a central public exception contract; report
errors at the layer that knows their meaning. The engine translates known
Python loading/execution failures at the trusted script boundary. Do not
catch BaseException, swallow failures, or map arbitrary internal bugs to
unsupported CAD features.

| Proposed code | Trigger |
| --- | --- |
| MODEL_FILE_NOT_FOUND | Missing input model file |
| MODEL_FILE_READ_ERROR | Other input file read failure |
| MODEL_SYNTAX_ERROR | Invalid Python syntax |
| API_SYMBOL_UNAVAILABLE | Explicit import of unavailable public Forge symbol |
| MODEL_MISSING | No exported model result |
| MODEL_INVALID_TYPE | Exported model does not satisfy the model contract |
| INVALID_DIMENSION | Invalid CAD dimension, owned by geometry validation |
| MODEL_EXECUTION_ERROR | Other Python execution exception in the user script |

Classify an unavailable public API only with reliable evidence (e.g. ImportError
name/attributes and the explicit Forge import context); do not claim that an
arbitrary NameError or dependency import failure is an unsupported CAD API.
A symbol not exposed by the current step is unavailable, not necessarily
unsupported by all future backends.

Expose location as path, one-based line and optional column when actually
available. Prefer the user script frame over internal implementation frames.
No guessed locations. Message must identify the offending symbol or value and
the next useful correction. Preserve structured details and original exception
type. Avoid leaking secrets or full environment in machine-readable output.

CLI: success JSON on stdout and exit 0; errors on stderr and nonzero exit.
Default human diagnostic includes code and location. Proposed --error-format
json exposes the same diagnostic; optional --debug enables Python traceback.
MCP later consumes the exception/diagnostic directly without parsing stderr.
No MCP server or transport schema is implemented in this step.

## Negative use case: intentionally unavailable Sphere

Add examples/unsupported_sphere/model.py:

~~~python
from forge import Model, Sphere

model = Model(Sphere(10))
~~~

Sphere is deliberately NOT implemented in step0001. The expected result is
API_SYMBOL_UNAVAILABLE, phase model_load, location at the import line
when available, symbol Sphere, nonzero exit, no successful IR.
The diagnostic should say Sphere is not available in the current Forge API.
Do not add a dummy Sphere class merely to create this error.

Illustrative JSON (path relative to repository for this illustration):

~~~json
{
  "code": "API_SYMBOL_UNAVAILABLE",
  "message": "Sphere is not available in the current Forge API.",
  "phase": "model_load",
  "location": {"path": "examples/unsupported_sphere/model.py", "line": 1},
  "details": {"symbol": "Sphere"}
}
~~~

Store observed diagnostic.json and exit status under
build/step0001/examples/unsupported_sphere/. Do not fabricate a diagnostic
from test expectations; capture actual CLI output. Expected rejection is a
passing negative test, not a successful model build.

## Acceptance and impact

- Positive real model.py CLI and programmatic engine return ModelIR.
- Engine and CLI contain no concrete Box or BoxIR imports or checks.
- Test alternate shape substitution without adding a public Sphere API.
- Negative Sphere script fails with actionable structured diagnostic; human
  mode and JSON mode consistent, no traceback unless debug requested.
- Test missing file/model, wrong type, invalid dimension, syntax and arbitrary
  Python execution errors; distinguish non-Forge import failures.
- Update source-generated public API/concept documentation and architecture
  overview; describe diagnostic codes for later MCP use.
- Run full static/unit/integration/docs gates and publish real evidence on
  build/dev using the existing single-runner workflow.
- Review step0001 before starting step0002.

REQ-001/002/003/021: generic model root and actual script loader.
REQ-024: explicit OO contracts and dependency directions.
REQ-018/019/020: diagnostics and public discovery prepare MCP without
implementing it. Proposed new REQ-026: actionable structured diagnostics
with stable codes and source context; first proof in S1.
REQ-009: multiple-object qualification stays in S3.
