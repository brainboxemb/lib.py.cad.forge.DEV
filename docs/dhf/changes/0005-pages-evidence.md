# Change 0005 — Independent Pages evidence site

Status: maintainer approved implementation in chat on 2026-11-30; qualification and deployment pending. Issue #8.

## Design

Use Hugo/Hextra (same versions as the CAD library template) and generate
Markdown from Git source and already published evidence. One site contains
stable root and development /dev/. Both source and evidence refs are
resolved to commit IDs; show the source revision, qualified revision and
build revision. Missing and stale evidence must be explicitly labelled.
The source shown with a result is read at the qualified source commit.
No model execution, CAD backend or qualification commands in Pages.

A separate pages.yml workflow renders both lanes on one runner and publishes
the generated gh-pages branch, including .nojekyll. PR validation is read-only and uploads a
rendered candidate; production deployment is manual dispatch on main.
The permanent CI job dispatches Pages after successful publication, using
actions:write on that job only. It never waits for Pages. A failed dispatch
is a warning with manual recovery. A docs-only Pages rebuild can be manually
dispatched without running CAD CI. The maintainer explicitly requests a gh-pages branch before enabling hosting.
Publish the branch independently of Pages settings, then request a Pages
hosting refresh through the REST API when enabled. A GITHUB_TOKEN push alone
does not trigger branch-based Pages. Hosting refresh failure is a warning,
not a failure to publish the generated branch. The maintainer selects
Deploy from a branch, gh-pages, /(root).

Source Markdown is maintained in docs/; site/ owns the theme/config;
tools/src/forge_dev_tools/pages/ owns evidence presentation. Generated
Markdown and rendered site are local build outputs. Link to raw evidence
using exact Git commit IDs. No duplicate test/CAD artifact storage.

JUnit cases are grouped by suite/report with real totals, duration and
case status. Missing XML and unavailable coverage are not successful
results. Render manifest layers and per-check failure reasons separately
from test totals. Display IR, diagnostics and source examples when present.
Test-only fixtures cover failures, skipped cases and missing evidence.
Stable lane can honestly be empty during bootstrap.

## Acceptance

- Render both routes from actual durable evidence, including missing main.
- Test case counts, failure details, coverage, source/evidence provenance,
  generated API and concept pages and raw links.
- Prove Pages workflow and trigger separation; deploy and verify routes
  after the workflow is available on main and Pages settings permit it.
- Do not require a successful Pages deployment for CI or product merge.
