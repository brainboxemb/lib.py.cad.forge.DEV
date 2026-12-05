# Change 0025 — Geometry value-type reference

Status: APPROVED by maintainer 2026-11-30; issue #53. Documentation only.

Axis and Vector are public backend-neutral values, not Shapes or modeling
operations. Add a Geometry category and individual type pages to the same
source-derived API inventory, reference and cheatsheet. Extract enum members,
annotated value fields, constructor and public methods from Python; use
the existing concept YAML for explanatory usage. Link operation parameter
types to their pages. Do not invent backend support for value objects.
Machine-readable modeling discovery exposes an optional geometry_types
collection; older evidence without it remains readable. Keep old snapshots
unchanged and keep S7 implementation and runtime behavior frozen.
Future Anchor documentation can use this category once its API is approved.

REQ-005/018/021/025: validate the inventory against auxiliary exports and
exercise real generated references, pages and links. No new CAD API,
runtime path, or S8 implementation is authorized.
