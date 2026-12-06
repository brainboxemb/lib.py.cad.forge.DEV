# Change 0242 — Independent publication lanes

Maintainer approval 2026-12-06. Refs #525, #549, #550, #551.

## Contract

- `main -> build/main -> doc/main -> /`
- `dev -> build/dev -> doc/dev -> /dev/`
- `build/test -> doc/test -> /test/` (not `/pr/`). Preserve existing
  `/pr/` links with explicit redirects during transition.

Each lane produces its own complete static site with its own source/tooling,
including local assets, search and history. No main renderer interprets dev
contracts. Publishing a lane replaces only its route namespace, preserves
other lane trees byte-for-byte, and checks only its own source/evidence/doc
identities (test also checks the live claim/base where relevant). No CAD
execution, new permanent branches, cross-lane freshness barrier or product
promotion. Use existing workflow ownership. A privileged publisher never
executes candidate code or installs candidate packages: it only validates
and writes lane-scoped static data.

## Ordered migration and acceptance

1. Add lane-scoped replacement to the existing Pages publisher, using Git
   trees and exact target leases. Validate independent real-Git publication,
   stale own-lane input, unsafe paths, reserved namespaces, deletion of old
   own files, disjoint concurrent writes and unchanged unrelated trees.
   Keep the old full publisher callable only during migration.
2. Produce lane-local document projections and HTML from the exact lane
   revision in a read-only job; localize assets, search, history and routes.
   Bind generated output to source/build/doc identities. Preserve current
   API/verification/evidence links and old PR links. Use the existing test
   claim authority; never execute arbitrary PR source in a write job.
3. Wire existing publication workflow to validate the exact read-only
   artifact and publish only that lane; remove combined refresh/composition
   from the production path. Trusted publishing code is layout-agnostic.
   No repeated main bootstrap for a dev reader change.
4. Exercise live dev-only schema/path change (#550), main with failing or
   changing dev/test, and test claim/release at /test/. Verify untouched
   lane tree IDs, actual links/search/assets, freshness guards and no CAD.
   Retire the combined path only after all three live proofs. Do not claim
   independence on the strength of the publisher unit tests alone.

No change to the CAD package, accepted snapshot/evidence or merge security.

## Migration compatibility and test-base refresh

The existing live site at `770a8423` has shared root CSS/JS/search hashes in
both /dev/ and /pr/ HTML. A stable update before those lanes migrate must not
break their assets. Preserve only missing old fingerprinted root assets
while a legacy dev or PR tree remains; no stale HTML, no other lane freshness
requirement. The next stable update after both lanes migrate removes those
old assets. Real-Git regression verifies both preservation and cleanup.

The existing claim workflow also reconciles after successful permanent
main/dev qualification, so a moving PR base does not leave the test slot
stale when the former combined Pages refresh is retired. No new workflow,
qualification trigger or privileges. Only live claim metadata is authoritative.

Candidate proof before these migration safeguards: exact draft 7cbc7d6a,
focused 47667978796 passed (120.9 s), independent Pages module 146 passed,
8 skipped (22.64 s), actual three-lane Hugo preview 47667978780 passed
(main 244 and dev 247 verification rows; dev history 51.233 s). Live proof
remains mandatory. This is a working checkpoint, not final retrospective.

Number 0242 supersedes the draft-only 0240 designation to avoid a collision
with the accepted S109 sheet-cut change. No accepted record was renumbered.

## Live test-lane guard correction

Main and dev bootstrap merged in #553/#554. Live stable publication passed
47670756009. Test render 47670959165 succeeded but its publish-lane job was
skipped because the intentionally skipped publish-documents ancestor causes
the implicit Actions success() condition to fail. The overall run therefore
reported success without /test/ output. Explicitly evaluate the two direct
required job results (verify-publisher and render-lane) with always(), retaining
the trusted main and workflow_dispatch guards. Neither failed nor skipped
required job may publish. Verify the YAML contract with existing workflow
regression tests, then actual test publication and unaffected other lanes.
No CAD step, privilege change or additional permanent workflow.
