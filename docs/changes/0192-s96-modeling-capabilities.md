# Change 0192 — S96 consumer-driven modeling capability package

Status: maintainer-approved work package, implementation candidate.
Maintainer direction 2026-12-05: implement #435, #436, #349, #210 and both
#450 capabilities in one numbered Step0096; consumer acceptance belongs
to the independent catalog track and is not a Forge step gate.
Baseline S95 1597f3dd5772375eb880a06a366954407173b295, snapshot
e1bbe82b149fbd12642b14310c8f9b467c1f70e1. Production reference
538faa7e999b5b40c111d1a7c105bbceb15c7ce5, SolidCraft 0.54.1.

## Scope, dependencies and checkpoints

- #450 finite native taper: keyword-only taper_deg on Sketch.extrude and
  Shape2D.extrude, default 0 (omit native field for literal zero).
  Positive expands away from the starting plane, negative contracts;
  preserve angular expressions including a symbolic initial zero.
  First scope finite single-direction single rectangle/circle regions,
  including exact face-applied joins needed for TaperedBox. Reject
  unqualified patterns, profile selection, text, through-all, symmetric
  and interval combinations explicitly for nonzero/symbolic taper.
  Preserve existing straight command and IR fixtures. Do not equate
  scale with taper. Existing CADMath.atan gives a symbolic angle.
- #450 dedicated TaperedBox(length,width,height,*,from_z,inset,anchor,name):
  reuse straight lower box and native face-applied tapered extrusion,
  no generic Shape.taper, no Loft. Positive dimensions, strictly interior
  transition and positive inset smaller than half either side. Use
  existing anchor conventions and keep editable height/inset dependencies.
  Prove exact native history, top face area, bounds and independent volume.
  Production _taper_commands establishes native sequence; DEV is not
  required to retain the old fluent Shape method.
- #435 preserve owner-local authored labels and exact native IDs; repair
  only physical native feature collisions, not the public names or
  semantic operation binding. Preserve existing unique names. Verify
  duplicate local sketches/operations in independent components and copies.
- #436 retain exact observed mirrored survivor across source removal;
  no general relaxation of creation/change/removal guards. Prove native
  identity and geometry and reject unrelated changed body.
- #349 extend associative cardinal datum support for bounded composite
  histories, not an arbitrary geometric face heuristic. Preserve distinction
  between named datum and explicit Face, reject ambiguous/unqualified cases.
- #210 separate typed constant from editable translation, preserve units
  and native parameter dependencies. SolidCraft occurrence.move relative
  matrix supports LengthExpr (parent axes); to_matrix numeric only.
  Qualify bounded first absolute placement, then any additional composition
  supported by actual evidence; no numeric snapshot of editable offsets.

Order: cheap frontend/IR/backend tests, then minimal native proofs, then
the full combined S96 qualification. The work items are independent
implementation checkpoints in one candidate, not separate steps.
No consumer source changes or consumer-specific test gate. Retain all
existing test identities and strict backend guards. Changes to the
public API beyond this agreed package or broad new architecture require
review. Knowledge #339 / DHF / Pages remain independent.
