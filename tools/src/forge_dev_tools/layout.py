"""Resolve an active root or an explicitly checked-out legacy snapshot."""

import re
from pathlib import Path


def documentation_root(step: Path) -> Path:
    """Resolve controlled sources, preserving the original historical layout."""
    docs = step / "docs"
    dhf = docs / "dhf"
    if dhf.is_dir():
        legacy = ("requirements.md", "specifications", "verification", "history")
        if any((docs / path).exists() for path in legacy):
            raise ValueError("Mixed DHF and legacy documentation sources")
        return dhf
    return docs


def step_name(step: Path) -> str:
    """Return the milestone ID independently of its checkout directory."""
    marker = step / "step.txt"
    if not marker.is_file():
        return step.name
    name = marker.read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"step[0-9]{4}", name):
        raise ValueError(f"Invalid active step: {name!r}")
    return name


def discover_steps(root: Path) -> dict[str, Path]:
    """Discover one active package, or the legacy historical layout."""
    legacy = {
        path.name: path
        for path in sorted(root.iterdir())
        if re.fullmatch(r"step[0-9]{4}", path.name)
        and (path / "pyproject.toml").is_file()
    }
    if not (root / "step.txt").is_file():
        return legacy
    if legacy:
        raise ValueError("Mixed active and legacy step directories")
    if not (root / "pyproject.toml").is_file():
        raise ValueError("Active package has no pyproject.toml")
    return {step_name(root): root}


def step_path(root: Path, name: str) -> Path:
    """Resolve the selected source without substituting a historical snapshot."""
    try:
        return discover_steps(root)[name]
    except KeyError as error:
        raise ValueError(f"Unavailable source step: {name}") from error
