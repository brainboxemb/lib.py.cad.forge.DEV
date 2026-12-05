# Change 0106 — single active source and historical snapshot archive (Step0083)

Approved by maintainer 2026-12-04; issue #364. S82 accepted source:
`1d27a6109fb659420ae7bffe3d06c7004fe9c839`, PR #361, acceptance run 47320097175.
Permanent dev publication succeeded in run 47321038582.

## Contract

- Dev/main have one installable Forge source, tests, examples, API and runtime
  configuration at the repository root. No new step directories.
- Retain stable numerical step identities. Historical source snapshots are
  immutable commits on `archive/steps`; never merge that lane back to development.
  For migration, each archived root tree equals the original step subtree byte
  for byte, and the original full-layout commit remains an ancestor. Record
  the exact archive commit, tree and legacy source/layout in a versioned index.
  Use `snapshot/stepXXXX` tags as immutable aliases, never move an existing tag. A missing tag
  is not permission to substitute a different snapshot.
- Keep original accepted evidence/manifests on build branches and preserve their
  source/tree provenance. Do not invent historical acceptance or recompute
  evidence as part of normal CI. New steps archive only accepted dev revisions.
- Normal CI qualifies one active step; build.yml remains branch-local and
  ci.yml defines required layers. Explicit maintenance may qualify or publish
  a selected archived step (or all in a deliberately requested batch), with
  pinned source, tooling and runtime. It must not publish failed/ exploratory
  evidence as accepted.
- Preserve current Pages URLs and historical navigation; source resolution is
  independent of the current checkout layout. Stable promotion remains separate.
- No modeling behavior or public API changes. Preserve S82 source, examples,
  tests, native holds and contracts. Do not change consumer repositories without
  separate authorization. Audit installation and documented paths.

## Ordered implementation

| Package | Deliverable | Acceptance |
| --- | --- | --- |
| A | Pin legacy source; create archive lane and index | 83 snapshot trees verified; original baseline retained |
| B | Move S82 to root; configure install/build/selection | src/tests/api/examples tree identity; no step directories in active checkout |
| C | Adapt qualification, evidence, and extended checks | active-only normal gate; provenance remains exact |
| D | Historical source resolution and Pages | existing main/dev/history links and evidence compatibility |
| E | Archive and explicit maintenance workflow | immutable tags/index; reproducible selection; no automatic historical rebuild |
| F | Review governance, consumer paths and qualify | source equivalence, all required S83 gates, publication and reviewed merge |

## Tag namespace

Maintainer correction 2026-12-04: reserve `snapshot/stepXXXX` for historical
snapshots, distinct from release tags and the `archive/steps` branch. The
initial unprefixed step tags are replaced once with identical commit targets.
Thereafter do not delete, move or reuse accepted snapshot tags.

## Migration checkpoint

83 historical source trees were copied by identity into the archive commit
chain and independently checked against the pinned legacy tree and every
parent link. Archive tip: 00d5fd0646d2a03a8cfc07db5dae8af5d6683a27.
The legacy index is committed. Candidate root source, API, examples, runtime
and native inventory are exact S82 Git objects; the clean install test now
checks the stable distribution name. Focused run 47323242874 passed 1078
unit and 52 integration cases; seven historical API tooling regressions are
not run in the normal root checkout and remain on the pinned legacy source
for explicit maintenance. New archive and Pages regression tests are added.

Consumer audit: CAD #380 pins exact S82 commit 1d27a610 and snapshot step0082;
runtime dev sources.json pins S77 commit b54cb6c0 with explicit legacy paths.
Neither pin is invalidated. A future upgrade to S83+ requires root package
installation and `src/forge` source paths, not a step subdirectory. Do not
change those separate repos in this PR. Remote consumes runtime; audit its
next dependency update separately. New historical requalification is stored
as a separate Actions artifact, not a replacement of original evidence.
Maintenance publish requests Pages from existing evidence; no CAD rebuild.

## Accepted S83

PR #365 merged as 18dd59b2926ea4f991f5db3cc06c491788217101.
Permanent qualification 47326767922 and extended 47327109825 passed.
Automatic archive commit 4b3082df61044fca78b0135e86066cfeaff8fa42 and
tag snapshot/step0083 have the exact accepted tree. Evidence commit:
2bffd08372e0199e5863f1a5c3fbdd35bf489c2a. All 84 snapshots are retained.
Pages publication 47327349792 succeeded but its legacy main renderer
mislabels historical evidence as stale; fix in Change 0107 / S84.
Default-branch maintenance registration and live smoke proof also move
to S84. No change to historical source or accepted evidence.
