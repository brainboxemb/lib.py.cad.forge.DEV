# Change 0193 — Historical evidence link routing

Refs #465, #374/T08 and Changes 0188/0190. Correct the existing
Developer Concepts/Reference presentation, without changing source
snapshots, generated evidence, public CAD API or CAD execution.

## Observed defect and design impact

The rendered Pages artifact 15931368851 contains 13,216 unresolved
relative example-evidence hyperlink occurrences across 89 development
steps. Cross-checking the exact raw-evidence inventories rendered in
each corresponding step page identifies 13,174 occurrences with
available artifacts and 42 without an inventory entry (15 steps).
The S95 permanent qualification ZIP independently confirms 209 of its
212 broken occurrences exist, with three absent artifacts. The former
renderer special-cases only single_box, stub_single_box and join.

Restore the existing documentation-to-evidence relation (REQ-005,
REQ-008, REQ-021, REQ-025), without treating a declaration or missing
file as a successful test. The step renderer already owns the exact
build revision, step and evidence inventory. Resolve only the emitted
standalone Markdown example-evidence link grammar outside code fences.
Use the existing immutable artifact URL builder when the complete
path is present. For invalid or absent targets retain the label and
explicitly state evidence unavailable. Preserve unrelated links,
code, candidate text-only display and historic source. Do not fetch
a different build, invent a target, run historical CAD or add a new
Markdown parsing dependency.

## Work plan and acceptance

1. Preserve the observed corpus baseline and exact-path inventory
   comparison in #465. Validate the existing generated-link grammar
   against sampled historical documents and real S95 output.
2. Replace the model-specific string replacements in SiteGenerator
   with the narrow evidence-link renderer. Test through the real
   step page generator: existing and new model paths, missing/wrong
   step evidence, invalid traversal, external links, code fences,
   and candidate display. Keep old test IDs and assertions.
3. Run focused static/unit/integration/docs and actual Hugo preview;
   audit all rendered historical Concepts/Reference article links
   for remaining relative example evidence. Compare emitted exact
   links and unavailable counts with the baseline inventories.
4. Refresh against the integrated DHF layout after #458/S96. This
   independent draft must not modify #458 or #461, advance step.txt
   or merge into the already archived S95. Full current-head
   qualification and a compatible later integration boundary are
   mandatory. No change to historical source/evidence, branch policy,
   public API or search indexing.

The temporary branch is rooted in the current authoritative dev
baseline before DHF delivery; relocate this change record to
docs/dhf/changes when integrating on the new layout. This is a
bounded independent defect correction, not a second S96 implementation.
