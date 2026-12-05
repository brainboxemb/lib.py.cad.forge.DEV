# Change 0209 — Native verification matrix and Modeling Guide

Refs #374/#479. Independent of leaf family migration #501; both routes
already exist and use normalized revision-bound modeling data.

- Move only current main/dev/candidate matrix and guide presentation into
  Hugo content adapter and reusable partials. Retain the old renderer
  for historical, shared PR and standalone reference callers.
- Use one Hugo family relation partial for chapter and matrix selection.
  Keep all family links, including shared verification obligations, in
  their original authored order. No copied contract data.
- Preserve the matrix route and heading anchor, qualification provenance,
  every verification ID, logical test counts and exact observed case
  outcome counts. Distinguish missing mapping, unmapped, uncollected,
  diagnostic and accepted evidence. Never convert declarations to passes.
- Guide cards are selected only from authored guide metadata with an
  existing canonical API example. Retain exact task titles, route targets,
  order, overview and current/candidate search behavior. Do not invent
  tutorials or change the reader landing links.
- Independently audit rendered matrix rows, family links and guide card
  identities from the normalized payload. Current-only source preview
  and full accepted evidence preview exercise the same audit.
- No CAD, historical source/evidence, API or modeling changes. Do not
  remove detailed family Markdown in this slice. Accept after exact
  primary, module and both Hugo previews pass; only then policy squash.
