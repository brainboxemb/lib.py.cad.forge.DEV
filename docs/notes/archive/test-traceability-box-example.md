# Box — combined specification (design preview)

**Status:** illustrative layout, not generated or qualified evidence.
API content below was transcribed for this one design mock-up from
`api/modeling/primitives3d/box.yml` on dev (blob
`eff90752267627b0a34bfef07b8e6f7ed596c160`). The implemented renderer
must include it automatically; this mock-up is not an authoritative API
definition or a second maintained contract.

## Functional specification

A rectangular solid with editable dimensions and a selectable local datum.

| ID | Normative behavior (proposed) |
| --- | --- |
| SPEC-BOX-GEOMETRY | One closed rectangular solid. Length along local X, width along local Y, height along local Z; default origin at center. |
| SPEC-BOX-DIMENSIONS | Dimensions are finite and strictly positive. |
| SPEC-BOX-ANCHOR | The selected bounds datum remains invariant when editable symbolic dimensions change. |

## API definition (automatically included in final page)

Canonical API ID: `primitives3d.box`.

~~~python
Box(length, width, height, *, anchor=Anchor.CENTER, name=None)
~~~

| Parameter | Type | Unit | Default | Description |
| --- | --- | --- | --- | --- |
| length | Scalar | mm | Required | Dimension along X; finite and positive. |
| width | Scalar | mm | Required | Dimension along Y; finite and positive. |
| height | Scalar | mm | Required | Dimension along Z; finite and positive. |
| anchor | Anchor or str | — | Anchor.CENTER | Bounds datum placed at the local origin. |
| name | str or None | — | None | Optional authored body name. |

Returns a new Shape; no backend is executed during construction.

~~~python
from forge import Box

model = Box(60, 40, 10)
~~~

The final page includes the current API description, usage and links to the
standalone API Reference and complete examples, rendered from the same
normalized data.

## Backend specification

### SolidCraft

| ID | Realizes | Native behavior (proposed) |
| --- | --- | --- |
| BKS-SC-BOX-PLACEMENT | SPEC-BOX-GEOMETRY, SPEC-BOX-ANCHOR | Map the Forge bounds datum to native corner-based placement; retain dependencies in coordinate expressions. |

### Mitcad

No backend specification or verification evidence established by this pilot.
This is not a statement of supported or unsupported geometry.

## Verification

| Verification ID | Target | Owner | Acceptance criteria | Evidence state |
| --- | --- | --- | --- | --- |
| VER-BOX-NATIVE-GEOMETRY | SPEC-BOX-GEOMETRY | SolidCraft adapter integration | One closed body; volume L × W × H; centered bounds | Candidate link, not mapped |
| VER-BOX-API-DIMENSIONS | API + SPEC-BOX-DIMENSIONS | Frontend unit | INVALID_DIMENSION for invalid values on each dimension | Mixed frontend/IR test needs ownership review |
| VER-SC-BOX-ANCHOR-EDIT | BKS-SC-BOX-PLACEMENT | SolidCraft adapter integration | Datum invariant after saved edits; correct native expression dependencies | Not mapped |

### Example test detail (expandable in final page)

- Proposed logical ID: `TEST-SC-BOX-GEOMETRY`
- Target: `VER-BOX-NATIVE-GEOMETRY`
- Existing candidate implementation: `tests/integration/backend/solidcraft/test_adapter_box.py::test_adapter_box_geometry`
- Given: neutral BoxIR(60, 40, 10).
- Expected: one closed body; 24000 mm³; minimum (-30, -20, -5); maximum (30, 20, 5).
- Result: not joined to an exact source-revision run.

The final page adds source links, exact collected cases and available
revision-bound JUnit results. Unmapped/not-run evidence is explicit; a
historical green CI badge does not prove a new semantic declaration.

## Intended navigation

`Specifications / Primitives 3D / Box`, in the same version/lane as the
existing API. The page above is the primary reading view; the independent
API reference, verification catalog and matrix remain available.
