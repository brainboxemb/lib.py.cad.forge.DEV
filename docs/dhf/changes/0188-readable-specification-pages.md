# Change 0188 — Reader-first Forge documentation presentation

Maintainer direction 2026-12-05: use production SCPF cheatsheet and shared
Forge colour styling as the visual reference; make configuration and other
specification families readable to a first-time agent or engineer. Separate
the source documentation hierarchy (Change 0190) from presentation.

## Scope and design impact

- Keep root api/ as the canonical public API; retain every existing
  specification ID, verification ID, TEST ID, exact pytest node and source
  or report link. No schema, source CAD, API, qualification or snapshot change.
- Use the existing Hextra shell and SCPF palette, typography, wide page
  settings, blue links and light/dark styling. Do not copy model-specific
  catalog CSS or invent a second design system.
- Present a short summary and readable clause headings, quick API usage,
  functional and backend behavior, verification acceptance criteria and
  observed case summaries. Collapse long API and technical test details
  without removing them. Preserve existing anchor IDs and routes.
- Display revision, qualification status and diagnostic/missing evidence
  clearly. Never label a specification proved from a marker alone or
  collapse omitted/unmapped/unavailable cases into success.

## Ordered checkpoints

1. Read the production reference stylesheet and Forge DEV renderer and
   synthetic tests at pinned revisions. Use generated Markdown, not
   hand-authored duplicates of Configuration.
2. Implement presentation and test summary using the existing normalized
   data. Add a narrowly scoped Hugo details shortcode; keep unsafe HTML
   disabled. Retain all exact links and IDs.
3. Run focused static/unit tooling and independent Pages preview; compare
   Configuration, Shell, Box, matrix and historical/source-only variants.
4. Review the rendered preview in light and dark modes, including small
   screens, and verify navigation, anchors and keyboard-accessible details.
5. Stage for normal reviewed integration. Trusted main renderer requires
   its normal reviewed infrastructure delivery before live publication;
   do not claim the shared /pr slot or change accepted snapshots.

## Rendered preview review

Run 47506693125 rendered the full Pages artifact 15927760812. The local
Chromium review of the generated HTML and compiled CSS confirmed working
native details, retained anchors, light/dark palette and no 390 px
horizontal overflow. It also exposed duplicate H1 titles, generic labels
and overly loose spacing. Correct these in the same candidate: one H1,
optional source-authored descriptive titles (Configuration pilot, no changed
SPEC/VER semantics or IDs), observed-result badges, compact paragraph
rhythm and the production 1080 px navigation width. Older records without
titles keep the deterministic fallback; optional titles are validated when
present. This is presentation metadata only. Preserve the authoritative
source titles when Change 0190 relocates Configuration YAML.

## Reader-task revision (maintainer review, 2026-12-05)

The first styled page remained a list of engineering headings. Change the
reading order: purpose, working example and expected result, compact
functional behavior, optional API/backend detail and expandable evidence.
The Configuration pilot has a source-authored reader guide, linked to the
existing API example. The two-size top-view illustration derives exclusively
from the normalized expected example and is explicitly not a CAD screenshot.
Native model, verification and saved-edit links appear only when exact
build evidence contains the corresponding artifacts. The verification
rows are keyboard-native disclosure controls with stable fragment targets.
Historical records without guide metadata use the same compact layout.
No formal behavior, verification identity, test assertion or evidence
meaning is changed. Review the pilot before expanding authored guides.

## Compatible development baseline

The modeling track accepted S95 while this reader-task revision was being
prepared. Rebase the presentation candidate onto dev 1597f3dd, retaining
all newly accepted S95 source, API, tests and formal records. The only
original overlap was branch-local build.yml, now selecting step0095.
No accepted source or history is rewritten.

## Practical result imagery

The local reading-layout review exposed an oversized title gap and clipped
long code lines. Shorten the display title, keep the example source exact,
wrap the highlighted code and use a left-aligned reading title. The existing
Configuration native size-table test now captures Medium and Small immediately
after their already qualified saved-row activation and geometric measurement.
Two screenshot commands, no new CAD sessions or changed geometry assertions.
The existing preview.png is the restored Medium capture. Show the pair only
when both actual PNGs exist at the exact published source/run; retain the
same-scale dimensional illustration as a separately labeled diagram. The PR
preview copies the two PNGs into its local page bundle only from validated
exact-run evidence. No fabricated native preview on a source-only page.

## Task-oriented navigation

The existing Configuration walkthrough is now discoverable through a Modeling
Guide generated only where the selected snapshot contains authored guide
metadata and a real linked executable example. Landing and candidate pages
present task-oriented links to the guide, cheatsheet, API, specifications and
verification matrix, and to the revision-bound authoring guide when available.
The guide indexes the same existing family page rather than copying the example
or generating speculative tutorials. Older snapshots without authored guide
metadata have no invented walkthroughs or broken navigation. The family page
also shows its snapshot and qualification status before the example. This
preserves the distinction between the user's reading journey and DHF ownership.

## Rendered-link regression

Independent inspection of actual Hugo artifact 15929104886 checked 1,195
internal candidate specification links. It found 149 unresolved fragments
pointing to 43 distinct backend contract anchors across all 19 families.
The nested anchor shortcode is rendered as raw HTML inside the backend
Markdown disclosure; Goldmark correctly strips it under the existing safe
HTML policy. Preserve the stable BKS IDs using explicit Markdown heading
anchors within the collapsed technical section (not extra visible headings).
Do not enable unsafe HTML. Add a dependency-free rendered HTML link audit
for candidate specification and Modeling Guide pages, checking internal
page paths, fragments and duplicate IDs. Keep this check at Pages rendering,
not as an additional CAD execution gate. Existing VER and SPEC anchors and
exact source links remain unchanged.

## Latest navigation visual review

Run 47513987342 produced source-only candidate artifact 15929678924.
An independent HTML audit of the candidate landing, guide and 26
specification pages found zero broken local links or duplicate IDs,
including 192 backend-fragment references (all page links, including
the navigation shell, were counted). Offline Chromium rendering of
the original generated HTML and compiled CSS at 1440 px and 390 px,
in light and dark styling, showed one H1 and no document overflow.
The Modeling Guide card revealed a literal escaped newline from the
multiline YAML overview. Normalize whitespace in the card description
only; preserve the authored overview and full family page. Add a
regression to the existing Configuration reader test. Offline review
does not exercise the theme scripts or live browser navigation; review
the exact successful candidate with native PNGs separately.
