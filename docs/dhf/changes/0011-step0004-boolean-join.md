# Change 0011 — Step0004 Boolean Join intent

Status: maintainer approved revised direction 2026-11-30; issue #23.
Baseline: qualified dev 2e2df1a. Supersedes the independent-object proposal
in the first revision of this document. Production Forge defines + as
Boolean join, - as cut, & as intersect, and | as a join alias.

## Scope and sequence

- S4: + operator creates one typed Boolean intent with ordered left and
  right operands; | is the equivalent join alias. Frontend and IR only.
- S5: execute Join on the stub and real SolidCraft backend, retaining
  separate simulated and measured evidence.
- S6: Cut (-) and Intersect (&), frontend, IR and both backends together.
- Independent objects (REQ-009), transforms, assemblies and edge
  rounding remain separate later proofs; do not redefine + as grouping.
  PythonSCAD union/difference/intersection are semantic references, not
  a mandate to add new public function aliases or fillet options.

## Public example

~~~python
from forge import Box

model = Box(60, 40, 10) + Box(20, 10, 15)
~~~

Maintainer correction: a Shape is itself a valid script result; no public
Model wrapper is required. Forge.load_model accepts a Shape and normalizes
its to_ir() result directly into the existing internal ModelIR envelope.
This preserves the backend contract and does not introduce another class.
Change 0012 supersedes the earlier compatibility decision: remove public
Model entirely in S1–S4. The
second box protrudes beyond the first in Z so that S5 has a meaningful union
verification (expected volume 25000 mm³, one closed solid).
Shape implements + and |; BooleanShape owns the two shapes and converts
them polymorphically to one immutable BooleanIR(operation="join", left,
right). Preserve nested operands and order; no backend references, no
flattening, no geometry calculation, no implicit union of independent objects.
No speculative cut/intersect implementation in S4. Changes 0013 and
0014 extend S4 with relative translation and correct the Box origin.

## Acceptance

New independent step0004 snapshot; the approved S1–S3 correction is tracked
separately in change 0012. Unit tests
prove ordered/nested intent, alias, invalid operands and no mutation.
Both the direct Box and direct BooleanShape script results must load
without Model construction, and the removed Model import is rejected. Generated examples must show
the direct shape syntax.
Clean installed script integration proves the same example without a CAD
runtime and records examples/join/ir.json. The two existing adapters
reject Join before issuing any geometry commands; retain S3 single-box
backend regression. Generate operator/concept documentation from source,
link the real example and IR and mark Join as not executed on a backend.
Use root build.yml for focused static/unit/integration/docs and remove
it before full acceptance. Review S4 before extending S5.
