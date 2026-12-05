# Forge DEV

An independent, incremental experiment to understand and rebuild a Python CAD library. It is not a replacement for the production Forge repository.

Start with the [documentation map](docs/README.md). It distinguishes controlled DHF documentation from working notes. The public API remains canonical at [api/](api/).

The repository contains one active Python package in `src/forge`, with tests, examples, API contracts and runtime configuration at the root. Install with `python -m pip install .`. The current milestone is recorded in `step.txt`.

Historical steps are immutable source snapshots on `archive/steps`, tagged `snapshot/stepXXXX`; see the [snapshot index](docs/dhf/history/snapshots.json). Normal qualification uses only the active source. Historical maintenance is a separate operation. Stable promotion to main remains reviewed.

For model authors and agents, use the [model authoring guide](model-authoring.md) and the qualified API reference for your selected revision.

## Consumer installation and historical maintenance

Pin a qualified commit or `snapshot/step0083` (or later) and install from the
repository root; the import is `forge`. Pre-S83 commit pins that use
`#subdirectory=stepXXXX` remain valid. Historical snapshot tags themselves
contain the snapshot at their root; Step0000 is tooling documentation only.

Run development checks with `python -m pip install ./tools` and
`python -m forge_dev_tools --branch dev --active-step`. Use the separate
Historical snapshot maintenance workflow for an explicit `verify`,
`qualify` or `publish` request. Qualification creates new diagnostic
artifacts and does not replace accepted evidence; publish renders from
existing evidence. Historical API maintenance checks the entire frozen
legacy corpus without CAD. Current API contracts run during normal CI.

See [test ownership](docs/dhf/architecture/testing.md) and
[maintenance](docs/dhf/changes/0107-maintenance-and-ownership.md).
