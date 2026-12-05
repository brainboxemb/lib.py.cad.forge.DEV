# Change 0190 — DHF and working notes

Maintainer direction 2026-12-05: split docs into a controlled Design
History File and non-normative notes. Numbered changes belong to DHF.
The public API remains canonical at root api/; do not duplicate it in DHF.
Use one task-oriented entry point and explicitly distinguish approved
current documents, historical evidence, proposals and planning.

## Scope and design impact

- Move existing requirements, architecture, approved design, risks,
  functional/backend specifications, verification criteria, numbered
  changes and accepted history into docs/dhf/. Preserve all identifiers,
  content and evidence. Separate historical designs from the current
  authoritative architecture. Do not silently approve proposed designs.
- Move current planning, handoff, research, proposed work and archived
  notes into docs/notes/. Live plan/issue priorities coordinate work;
  they cannot override accepted product contracts.
- Update repository links, agent entry instructions, contract loaders,
  qualification, archive index, Pages freshness checks and path-based
  workflow filters. Generated evidence paths (build/step.../docs) and
  public URLs remain unchanged. Reject simultaneous old/new source trees
  instead of merging duplicate authorities. Read the original layout
  for frozen historical snapshots.
- Preserve root api/, src/, tests/, examples/ and accepted snapshots.
  Root design-log and authoring guide are handled at the coordinated
  modeling boundary; this slice starts with the existing docs tree.
- Do not claim regulatory compliance from the DHF name. No new CAD
  feature, specification schema, requirements, or verification gate.

## Ordered checkpoints

1. Inventory all active files, classify by status and responsibility;
   move every existing docs file exactly once. Preserve all numbered
   records as history, not current instructions.
2. Update the active readme, AGENTS.md and internal links. Add a concise
   documentation map and explicit current authority for each subject.
3. Adapt code paths with historical compatibility; preserve normalized
   semantic content, IDs and API output, changing only source paths.
   Verify both layouts and duplicate authority rejection.
4. Qualify static/unit/tools/docs and full primary at the next modeling
   acceptance; inspect Pages and legacy archives without rewriting them.
5. Current test delivery #454 and Pages #456 use pre-migration paths.
   Hold integration until they are accepted or explicitly coordinated.
   Refresh all new change files and shared edits against the actual dev
   head. Do not replace an archived S94 source or lose pending work.

The separate Pages presentation change is 0188. This change is about
canonical source ownership, not a second website or a new roadmap.

## S95 synchronization

S95 was accepted while this relocation was staged. The candidate now uses
current dev 1597f3dd. The 23 new formal sources (11 numbered changes, eight
functional/backend files and four verification files) are relocated byte for
byte, and the two changed verification files retain their S95 content.
Working plan and blocker register retain the updated S95 text with only the
approved path/authority corrections. Requalify all cheap layers and Pages;
full primary at the coordinated integration. Preserve all accepted S95 API,
CAD source and tests exactly. Coordinate the optional Configuration reader
metadata and renderer edits in #456 after its preview is reviewed.

## Project guide routing

The S95 audit found one remaining live path consumer: the Pages project
navigation used legacy requirements/architecture/risk/plan paths. Preserve
those public routes, resolve current DHF sources at their exact revision and
link repository-relative references back to their controlled source. The
existing Development plan route remains available but links to the current
non-normative plan rather than publishing its working prose. Legacy snapshots
retain their original rendering behavior. Reject simultaneous old/new sources.

Independent S95 JUnit comparison found four original archive tooling case
IDs were renamed by an added layout parameter. Retain the original test
function and its two parameters; add a separate DHF function with the same
shared assertion body. No original assertion or historical test identity
change is intended. Requalify and compare the actual inventory.

## Coordinated delivery of Changes 0188 and 0190

The two independently qualified candidates share the Pages renderer and
specification loader. Combine their exact approved payloads on this existing
DHF branch; relocate all three Configuration sources and Change 0188, retain
their reader metadata, and compose both non-overlapping code changes. Keep
root API, product CAD source, accepted step and history unchanged. The only
native test-source difference is the already qualified two screenshot captures
from Change 0188. Run static, unit and documentation checks first, then full
primary qualification before staging for the next compatible modeling snapshot.
Keep #456 as the presentation review record until combined checks succeed.
Do not merge into the archived S95 or interfere with the independent S96 work.

## Ancestry repair and joint evidence

The independent repository history repair changed dev and the candidate commit
IDs without changing their trees. Verified the dev tree equals a48d0ed6 and
this candidate tree equals 8280e8b3 before adding this qualification request.
The history-only synchronize run 47512917814 skipped qualification; a green
workflow status is not test evidence. The first combined candidate passed
static/unit/docs (47512530152). The separately built reader-first Hugo artifact
15929104886 from run 47511690931 is valid: one H1, 16 verification records,
unique anchors, two real 720x540 PNGs, no horizontal overflow in desktop or
390 px Chromium review, native keyboard disclosure and fragment opening.
Use a new cheap combined run including integration for the navigation revision,
then full primary in regular PR mode. No frozen snapshot is modified.
