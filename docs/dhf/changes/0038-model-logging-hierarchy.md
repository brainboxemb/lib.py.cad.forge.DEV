# Change 0038 — Model logging hierarchy

Approved by maintainer 2026-12-01, issue #86. Group generated log paths
with the first example-directory segment, not the last parent directory.
Render a level-four Logging subsection beneath its level-three model
result, with links to the unchanged log artifacts, including simulated
logs. Keep source, native preview, verification and raw evidence intact.
No changes to frozen steps or runtime/session contracts.
Regression: nested session and simulated log paths must not produce
separate model headings. Qualify renderer on main, synchronize to dev.
