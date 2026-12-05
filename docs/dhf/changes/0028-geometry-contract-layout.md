# Change 0028 — Geometry contract source layout

Maintainer clarification to #53: geometric value types must be visible in the same source tree as modeling operations, not only generated documentation.

Move Axis, Vector and Anchor metadata from api-concepts.yml to api/modeling/geometry/{axis,vector,anchor}.yml with _category.yml. Apply to S7 and S8 documentation only and the S9 candidate (including Reference). Keep Python source as the authority for signatures, fields and enum members. The contract loader distinguishes value types from operations; check path/ID, uniqueness and auxiliary exports. Do not duplicate metadata or invent native execution for value types. Preserve operation example validation. Main Pages rendering must support geometry_types while retaining its tested-source/model-result rendering. No stable CAD source promotion, no change to historical runtime code.
