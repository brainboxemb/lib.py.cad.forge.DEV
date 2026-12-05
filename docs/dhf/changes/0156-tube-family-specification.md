# Change 0156 — Tube family specification and held evidence

Independent T06 mapping under #374 on accepted S92. Existing Tube,
RectTube and OvalTube API contracts remain canonical. No implementation
or native scope changes.

## Ordered checkpoints

1. Record public hollow-section semantics, dimensional limits, anchor
   placement and SolidCraft realization from the current factory code.
2. Map three existing frontend tests (10 cases) and add one cheap neutral
   RectTube intent test for its exact box, shell, dimensions and datum.
3. Explicitly leave public native example and saved-edit obligations
   unmapped. tests/integration/retired/README.md records the maintainer's
   performance hold. Existing neutral rectangular/round shell tests
   prove generic shell volume/edit behavior, not all public factory
   anchors, axes or true ellipse behavior. Do not equate historical
   execution or current collection with a passed test.
4. Qualify static, unit and docs contracts. Verify eleven mapped cases,
   four TEST IDs and two unmapped VERs. No native launch needed for this
   specification slice. Integrate with full primary gate in the next
   compatible modeling step; preserve retirement and frozen snapshots.

Follow-up: diagnose held native tests and agree a reactivation boundary
separately. Do not remove their assertions, quietly change selection,
or claim this specification requalifies the complete Tube family.
