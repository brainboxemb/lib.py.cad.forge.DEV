# Change 0131 — Prove composed Hole is not a native pattern source

Status: independent T06/T10 source-only proof under approved #374, based on
merged S88. Change 0126 (#391) defines VER-HOLE-UNSUPPORTED-PATTERN but leaves
it unmapped. Do not modify the fixed qualified #391 head or the modeling branch.

## Design impact

REQ-004/014: existing public hole-composition contract excludes composed
drilling intent from native feature-pattern sources. No behavior or API change.
Directly prove all four public pattern entrypoints reject the applied composite
with INVALID_FEATURE/model_definition, while an otherwise valid applied single
hole is accepted as exact source step 0. No native session is necessary.

## Checkpoints

1. Reproduce against the actual installed S88 package: linear, rectangular,
   circular and path all reject the composite and accept the single source.
2. Add four owned frontend unit cases with independent positive controls.
   Keep the existing 11 negative operations and other assertions unchanged.
3. Qualify static/unit against S88. Once Change 0126 is staged in a compatible
   modeling step, add the literal marker
   @pytest.mark.verifies("VER-HOLE-UNSUPPORTED-PATTERN",
   id="TEST-HOLE-UNSUPPORTED-PATTERN") to the new function.
   The marker cannot be added to this isolated S88 candidate because the
   corresponding independent VER is not yet in its source tree.
4. Qualify the combined exact head and confirm all four marked cases in its
   report before claiming the previously unmapped VER closed.

No change to the native inventory, runtime, existing tests or accepted tags.
