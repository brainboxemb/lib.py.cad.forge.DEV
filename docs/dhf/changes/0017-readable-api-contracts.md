# Change 0017 — Readable public modeling contracts

Status: maintainer approved 2026-11-30; PR #35 / issue #33.

Each S5 modeling operation has a short summary, a paragraph-based
description, and usage entries with a description and small Python
snippet. Usage illustrates the real public syntax, with imports and
inputs where needed; it is not a second set of acceptance fixtures.
The API reference renders the description and usage before the
parameter table. The cheatsheet uses the summary and compact usage.
Full examples reference executable model.py files; independently
authored expected IR moves to adjacent expected-ir.yml files.
Only example paths belong in the public API contract. The loader
resolves and checks expected_file inside the snapshot's examples
directory, preserving inline expected data for historical snapshots.
Existing S1–S4 contracts remain unchanged; shared tooling remains
backwards compatible. No public modeling or geometry behavior changes.
Test rendering, fixture resolution, rejection of ambiguous or escaping
paths, and actual example execution through the existing CI gate.
The Pages renderer must be updated on main before the new formatting
is visible on the published site.
