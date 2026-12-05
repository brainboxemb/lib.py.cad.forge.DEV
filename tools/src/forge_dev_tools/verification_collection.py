"""Capture marked nodes during the existing pytest invocation."""

import json
import os
from pathlib import Path

import pytest

from forge_dev_tools.layout import documentation_root, step_name
from forge_dev_tools.verification_links import marker_links


def pytest_collection_finish(session: pytest.Session) -> None:
    """Retain selected exact identities separately from the unchanged JUnit."""
    xmlpath = session.config.getoption("xmlpath", default=None)
    source = os.environ.get("FORGE_VERIFICATION_SOURCE")
    if not xmlpath or not source or session.config.option.collectonly:
        return
    step = Path(os.environ["FORGE_STEP"]).resolve()
    if not (documentation_root(step) / "specifications").is_dir():
        return
    nodes = []
    for item in session.items:
        marks = list(item.iter_markers("verifies"))
        if not marks:
            continue
        if len(marks) != 1:
            raise pytest.UsageError(f"Expected one verifies marker: {item.nodeid}")
        try:
            identifier, refs = marker_links(marks[0].args, marks[0].kwargs)
        except ValueError as error:
            raise pytest.UsageError(f"{item.nodeid}: {error}") from error
        path = item.path.resolve().relative_to(step).as_posix()
        _, member = item.nodeid.split("::", 1)
        nodes.append(
            {"nodeid": f"{path}::{member}", "id": identifier, "verifies": refs}
        )
    output = Path(xmlpath).with_suffix(".verification-collection.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "schema": 1,
        "step": step_name(step),
        "source_sha": source,
        "native_scope": os.environ.get("FORGE_NATIVE_SCOPE"),
        "nodes": nodes,
    }
    output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
