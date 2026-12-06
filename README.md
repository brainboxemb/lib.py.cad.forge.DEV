# CBPF — CAD-Bridge Python Forge

A lightweight, kernel-less Python library for parametric CAD. Author PythonSCAD-style models with a backend-independent modeling API and execute them through external CAD backends. SolidCraft is the qualified backend; MitCAD is experimental. This project remains independent of production Forge (`scpf`).

## Stable baseline

S107 is the first CBPF stable source baseline, promoted from the qualified development snapshot. The library uses the `cbpf` distribution, import and CLI. Drawing support is not part of this baseline. See [#526](https://github.com/brainboxemb/lib.py.cad.cbpf/issues/526) for qualification and release status. A published package release is a separate action.

Install the qualified S107 source (Python 3.12 or later):

```sh
python -m pip install 'git+https://github.com/brainboxemb/lib.py.cad.cbpf.git@snapshot/step0107'
```

```python
from cbpf import Box, Anchor

size_mm = 50
body = Box(size_mm, size_mm, size_mm, anchor=Anchor.BOTTOM)
```

[Documentation](https://brainboxemb.github.io/lib.py.cad.cbpf/) · [Development](https://github.com/brainboxemb/lib.py.cad.cbpf/tree/dev) · [Stable qualification](https://github.com/brainboxemb/lib.py.cad.cbpf/tree/build/main)

Library developers start with the [developer workflow](docs/dhf/architecture/development.md), and new developers read the [fundamentals](docs/dhf/architecture/fundamentals.md) first.
Start with the [documentation map](docs/README.md). It distinguishes controlled DHF documentation from working notes. The public API remains canonical at [api/](api/).

The repository contains one active Python package in `src/cbpf`, with tests, examples, API contracts and runtime configuration at the root. Install with `python -m pip install .`. The current milestone is recorded in `step.txt`.

Historical steps are immutable source snapshots on `archive/steps`, tagged `snapshot/stepXXXX`; see the [legacy snapshot index](modules/archive/data/legacy-snapshots.json). Normal qualification uses only the active source. Historical maintenance is a separate operation. Stable promotion to main remains reviewed.

For model authors and agents, use the [model authoring guide](model-authoring.md) and the qualified API reference for your selected revision.

## Consumer installation and historical maintenance

Pin a qualified commit or `snapshot/step0083` (or later) and install from the
repository root; use `cbpf` for current releases and the original `forge` import for pre-migration snapshots. Pre-S83 commit pins that use
`#subdirectory=stepXXXX` remain valid. Historical snapshot tags themselves
contain the snapshot at their root; Step0000 is tooling documentation only.

Install the qualification packages using the [module instructions](modules/README.md),
then run `python -m forge_dev_tools --branch dev --active-step`. Use the separate
Historical snapshot maintenance workflow for an explicit `verify`,
`qualify` or `publish` request. Qualification creates new diagnostic
artifacts and does not replace accepted evidence; publish renders from
existing evidence. Historical API maintenance checks the entire frozen
legacy corpus without CAD. Current API contracts run during normal CI.

See [test ownership](docs/dhf/architecture/testing.md) and
[maintenance](docs/dhf/changes/0107-maintenance-and-ownership.md).

Development tooling is organized in [independent modules](modules/README.md).
