# Change 0015 — Public modeling API and cheatsheet

Status: maintainer approved 2026-11-30; issue #30. Based on qualified
PR #25 candidate 3564f711; keep the documentation work in a separate
stacked PR, targeting issue/23 until the geometry correction integrates.

## Contract ownership

Each snapshot owns api/modeling/<category>/<operation>.yml and category
metadata (_category.yml). Nested categories are supported. A category
declares title, description and order; operation ID equals its dotted
relative path. An operation declares name, call form (constructor,
method or binary operators), public syntax derived from parameters,
description, typed parameters with units/defaults/constraints, return
behavior, and one or more complete inline Python examples. Explicit
defaults are distinguished from absent defaults. Each example includes
expected neutral inspection data for independent executable proof.
Larger models can remain separate executable examples. No runtime
YAML dependencies, no new CAD API, no empty future categories.

Implementation bindings in api-bindings.yml map contract IDs to Python
symbols and evidence concepts. The contract contains no internal symbol
paths. Validate binding completeness against exported modeling constructors
and inherited shape methods/operators, signatures, parameter kinds and
defaults using source-only Griffe. For abstract public Shape returns,
check that concrete implementation return types derive from Shape.
Exclude inspection method to_ir and implementation classes from modeling
docs, but retain them in developer documentation.

## Outputs and qualification

Generate modeling.json, modeling.md, cheatsheet.md from the same
validated contract; retain internal api.json/reference.md/concepts.md.
Render modeling docs as primary API Reference on each step and lane.
Separate Developer Reference. Category headings and operation anchors
are shared with the cheatsheet. Link backend support to matching observed
or simulated evidence; explicitly mark unverified/unsupported. Do not
list future operations. Source references link to the implementation.
The integration gate executes inline examples unchanged using the
isolated installed package, compares expected IR and stores evidence.
No new backend runtime work; existing regression still required.
Tests cover contract mismatches, missing bindings, example proof,
generated content, category ordering, links and navigation.

Candidate pages use generated structured modeling data, escaped as
needed, with candidate provenance; no raw untrusted Hugo shortcode/HTML
execution. Existing historical artifacts lacking modeling.json remain
readable under Developer Reference until requalified. Publishing the
new navigation requires the Pages generator on main, via normal review.
