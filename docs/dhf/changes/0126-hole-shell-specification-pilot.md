# Change 0126 — Hole and Shell specification families

Status: bounded T06 implementation under approved #374/#381. Stacked on
qualified #388 (0121/0124); includes the three non-build files of qualified
#390 (0125) for direct identity and shell-binding proof. Do not edit or merge
the frozen S87 base. Coordinate with S88; independent candidate, no modeling
feature, API contract, runtime pin or gate change.

## Scope and design impact

REQ-004/005/008/012/013/014/018/025: extend the existing specification graph
to real Hole composition and Shell topology behavior. Recognize geometry
value-type IDs from the existing normalized API data, not a second API
source. Render selected value types inline, preserving standalone API.
Map only individually reviewed assertions; retain explicit unmapped
obligations where proof is incomplete. Keep stable function IDs and
unchanged test node IDs/owners/geometry expectations.

## Checkpoints

1. Reuse 0125's exact test proof files. Validate operation and geometry IDs
   together and render the selected geometry definitions using existing
   renderer. Old snapshots and old API pages must remain unchanged.
2. Author independent functional, backend and verification YAML for Hole
   composition and Shell, using actual S87 code and reviewed assertions in
   #381. Add explicit test markers only; no native test body changes.
3. Add a generated coverage view showing declared, linked, passed, not
   collected and omitted cases separately. No aggregate pass implies a
   specification is complete; no CI enforcement or automatic selection.
4. Qualify tooling/unit and focused native hole/shell cases. Inspect
   exact result artifact and the generated pages. Full primary gate
   required before combined modeling integration. Preserve all old nodes.
5. Complete remaining Box verification mappings after source review: retain
   the 48 mixed legacy API/IR negative nodes as one explicit legacy logical
   test; strengthen the existing bottom-anchor native command assertion to
   check actual dimension and coordinate dependencies, alongside existing
   saved-edit geometry. No new native session or changed node IDs. No claim of permanent Pages
   until accepted milestone publishes it.

Changes 0121/0124 and 0125 remain independently integrable; this stacked
candidate does not replace their accepted evidence or block modeling.
