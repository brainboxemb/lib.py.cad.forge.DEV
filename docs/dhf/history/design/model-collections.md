# Exploratory model collections and timing (#201)

Draft implementation of approved change 0065. Complete active-step merge and
publication qualification remains unchanged. Model selection is only allowed in
a branch-local focused run with a stated risk reason. Example:

```yaml
schema: 1
branch: issue/example
steps: [step0042]
layers: [static, unit, backend]
model_collections: [patterns]
risk_reason: Local sketch pattern change; no compiler or runtime change.
```

The candidate step's model-collections.yml declares schema 1, collections of
backend test module filenames, and exact changed-path-to-collection dependencies.
Every backend module must be classified for a reduced run. Core is always
included. Verified PR merge-parent changes and comparison with the previous
snapshot determine the risk decision. Shared/unmapped changes, changed runtime
or unavailable comparison evidence escalate to the full backend suite.
Ready PRs and permanent builds ignore focused model subsets. The backend
selection report records collected, selected and omitted node IDs; the manifest
records the risk decision, check durations, total duration and slowest tests.
No existing historical model is disabled. A collection map needs review when
introduced for an active snapshot; this tooling PR is not a reduction of gates.

The reduced run is restricted to a new snapshot not present at the merge base.
Package build configuration differences other than the snapshot project name
escalate to full. Changed backend test files add their own collections.
