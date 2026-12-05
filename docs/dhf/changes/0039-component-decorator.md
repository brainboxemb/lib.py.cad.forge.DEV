# Change 0039 — S16 Component decorator

Status: approved by maintainer, 2026-12-01. Issue #90.
Prerequisite: qualified and integrated S15 (#84).

## Public contract

Keep the production Forge spelling `@component` on a class with a
`build()` method. The decorated class name becomes a callable factory
returning the same completed `Component` value that S15 already provides.

~~~python
from forge import Box, Cylinder, component

@component
class Bracket:
    def build(self):
        Box(60, 40, 10)
        Cylinder(d=10, h=20).move(x=45)

Bracket()
~~~

This is equivalent in model intent to `with Component("Bracket"):` with
the same two solid statements. Merely declaring the class creates no
geometry. Each factory invocation executes its build once. The class
name supplies the component name. For ordinary Python input arguments,
use a normal Python constructor; do not infer native parameters from
class fields. Build may author roots and return None, or return its
single authored final Shape (production-style explicit return).
Reject unrelated return values, returned foreign shapes, and ambiguous
multiple roots with an explicit single-shape return. Multiple independent
roots are authored by returning None. Empty/nested/failed scopes use
the existing S15 diagnostics and do not register a failed component.

## Architecture

Implement a small frontend decorator/factory using the existing
Component context. Do not duplicate root collection, component IR,
native execution, ownership checks or logging. Preserve a clear
callable signature and useful metadata; no class reflection engine,
parameter injection, generated dataclasses or definition cache.
The IR and native protocol for the equivalent context and decorator
examples must be identical. No changes to frozen S1–S15 snapshots.

Each call authors a fresh component definition in S16. Shared
definition/occurrence copy semantics are deliberately deferred to S17;
do not infer equivalence from matching names or numerical dimensions.
Native placement and grounding remain S18/S19; nesting remains S20.

## Production comparison

Pinned production Forge revision:
538faa7e999b5b40c111d1a7c105bbceb15c7ce5, scpf/frontend/model_factories.py.
Production `@component` accepts a model class with build(), requires
one Shape result for reusable definitions, and has parameter binding,
class-field reflection, include= publication and ModelInstance reuse.
S16 preserves spelling and single-Shape build form; implicit multiple
solid roots are an experimental extension. Plain Python constructors
rather than the old reflection machinery are an intentional limited
contract for this step, not full production compatibility. Parameters,
include= and ModelInstance/Assembly parity are deferred.

## Acceptance

- Unit: declaration alone, invocation, independent multi-body roots,
  ordinary constructor inputs, explicit single Shape return, invalid
  return, empty scope and exception restoration.
- IR: exact same expected tree as the hand-written S15 context.
- Connector: same independently authored requests and observed identities
  for equivalent context and decorator.
- Native: actual component ownership, body count, dimensions/volume,
  initial identity placement, saved design and preview.
- Public API documentation and design-log comparison; existing S15
  behavior remains tested in the independent S16 snapshot.
- All active-step gates pass. No speculative native changes.
