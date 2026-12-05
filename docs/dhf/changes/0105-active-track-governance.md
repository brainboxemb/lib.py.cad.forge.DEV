# Active-track documentation and no-op CI

Maintainer decision 2026-12-04: dev is the leading current development track,
or exp/another explicitly selected track. Main is a stable release pointer.
Move existing live guidance and roadmap to dev, retain prior unresolved
material, and update the main entry documents without merging main into dev.
Use branch-local build.yml, and work independently during CI.

Ordinary Markdown-only pushes and PR updates do not execute Step qualification.
A cheap preflight may trigger, but skips software qualification and publication
when only Markdown changed. Use the complete Git diff rather than GitHub path
filters, which can truncate large changed-file lists; ready PRs compare the
verified synthetic merge tree to its base so unrelated base changes do not
cause a build. A ready code-changing
PR still runs full acceptance, even after a docs-only last commit. Manual
dispatch and uncertain comparisons build conservatively. Executable YAML
contracts and all non-Markdown changes remain build-relevant. No changes to
the final acceptance contract, historical snapshots or branch protection.
