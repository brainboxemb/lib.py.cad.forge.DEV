# Development history repair — 2026-12-05

Maintainer requested squash integration and the shared merge policy after
ordinary merge commits imported temporary work histories into dev. The repair
scope is the accepted S94/S95 sequence after the S93 documentation boundary
`2ba9eedfa19bd0ff908a70c4032e1fc3afc12cef`. Earlier history is not rewritten.

| Accepted PR | Original merge | Reconstructed single-parent commit |
| --- | --- | --- |
| #443 | `20199281e7d68dc9833647116fd748861955ae89` | `d69cea2c2ef97b7a11cd728c183977b901b2f2bc` |
| #444 | `0a9486c6813fb7708ac1bc812833f3375e8539d8` | `86f6a4ef29bfcca7b2a126fb450a03467af3621c` |
| #455 | `14fa447be7728a6d2cd9d804008de0649f546e36` | `5b2b26d1cfeda2065e0fcff13ea13ac08f673511` |
| #457 | `1597f3dd5772375eb880a06a366954407173b295` | `f57fa03088e6ae55d20d9d75472a76b782850e18` |
| #460 | `a48d0ed692ee1c3964b5478917d4e70cc3feb200` | `1f7bf71bdef67553156cce21de8f2259246d76cc` |

Every reconstructed commit uses its original Git tree. GitHub comparisons
against the unchanged boundary reported 51 commits before and five after,
with identical change statistics for all 140 files. The repaired dev tip
has the original tree `be2b103cf0387ddfe4d8773cc75c7bbcca20246a`. The update
used an expected old head (force-with-lease); no other durable branch or tag
was rewritten.

- Original dev: `backup/dev-before-squash-repair-20261205`.
- Open PRs #456, #458, #459, #461: identical working trees reconstructed on
  equivalent repaired bases; original detailed histories retained in the
  respective `backup/pr<number>-before-squash-repair-20261205` branches.
  The newer #458 head also has
  `backup/pr458-latest-before-squash-repair-20261205`.
- S94 archive `bdf6d1c224e1d0eb5263f12c14cf2d28ff24a973` and S95 archive
  `e1bbe82b149fbd12642b14310c8f9b467c1f70e1` remain unchanged. Evidence
  continues to reference the original accepted source SHAs, not the
  reconstructed commits. Never alter those evidence references or tags.

The shared policy bootstrap is PR #462 on main. The repair is Git-history
maintenance, not a new Forge modeling milestone. No software changes are
included in this governance record.
