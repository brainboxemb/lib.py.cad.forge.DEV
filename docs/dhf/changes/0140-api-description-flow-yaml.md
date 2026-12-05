# Change 0140 — API parameter description integrity

T08/T10, #374. Accepted S89 4409c8983e6b1bad37a023ee259f9c058f02033a.
Actual S89 and S90 candidate modeling.json contain five malformed flow
YAML description fields: unquoted commas create extra null mapping keys.
The rendered API loses the trailing words. Source correction only; no
change to signature, types, defaults, examples, IR or CAD semantics.

## Scope and checkpoints

1. Quote the existing descriptions in sketch.linear-pattern (alignment),
   sketch.sketch (plane) and features.shape-{circular,linear,rectangular}-pattern
   (alignment). Keep the original text, not an invented new API behavior.
2. In the existing active-root contract regression, assert that parameter
   metadata keys are strings and identifiers. Check both direct parameters
   and overload declarations. This catches accidental flow mapping prose
   keys, does not impose a new metadata whitelist or CI layer. Restrict
   this assertion to active root qualification; all-snapshot historical
   maintenance remains unchanged. Do not edit historical YAML.
3. Static/docs/source-only qualification using existing API binding and
   examples; inspect generated API JSON/reference for full descriptions and
   verify normalized signatures/types/defaults/examples remain unchanged.
4. Stage for a compatible modeling milestone; no direct merge onto
   frozen S89 or changes to in-flight S90. Full final acceptance unchanged.

The independent test-track delivery #407 remains separate; coordinate
these five canonical API documentation corrections with modeling owner.
