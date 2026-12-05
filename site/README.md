# Forge evidence site

Hugo extended 0.169.0, Go 1.25 and Hextra 0.13.0 match the CAD library
template. The generator reads Git refs and outputs Markdown. It does not
execute Forge models or tests.

With the relevant origin refs fetched, from the repository root:

```sh
python -m pip install -e tools
python -m forge_dev_tools.pages --root . --out build/site/content
hugo --source site --contentDir "$PWD/build/site/content" --destination "$PWD/build/site/public"
```

The stable landing is /; development is /dev/. Raw evidence links target
the exact build commit, and source examples target the qualified commit.
If a build branch is absent, the page says so.

Pages workflow is independent of CI. It publishes the generated site to
`gh-pages`, including `.nojekyll`, even before hosting is enabled. Configure
Settings → Pages → Build and deployment → Source = Deploy from a branch,
branch = gh-pages, folder = /(root). After pages.yml is on main, use
Actions → Pages → Run workflow (main) to rebuild the branch. CI sends a
dispatch after durable publication but does not wait for Pages. A separate
REST build request refreshes hosting when enabled, because GITHUB_TOKEN
branch pushes do not automatically trigger Pages. The branch remains
available if that hosting request is rejected.

## Shared PR preview

There is one shared /pr/ lane backed by build/pr. Apply the pr-output label
to one open same-repository PR targeting main or dev. Remove it or close
the PR to release the slot. Two claims cause a conflict rather than
choosing a winner. The trusted Shared PR output workflow publishes the
current claimant's latest completed matching qualification (including
failure), or a status-only snapshot if no current evidence exists. Other
PRs retain their normal Actions artifacts. The publisher runs only main
code and does not execute candidate artifacts. Pages independently renders
candidate evidence, including session logs and native preview, with source
and run provenance. Never use PR evidence as a permanent qualification.

## Reader navigation

The lane landing pages distinguish practical walkthroughs, quick lookup,
formal behavior and verification. A Modeling Guide is generated only when
the selected revision has authored family guide metadata and a linked example.
Its cards lead to the same generated family pages; there is no second set of
model scripts or copied contracts. No guide is inferred from old snapshots.
