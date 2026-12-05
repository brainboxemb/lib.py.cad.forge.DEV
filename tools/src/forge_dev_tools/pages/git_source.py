"""Read immutable Git snapshots without checking out or executing them."""

import re
import subprocess
from pathlib import Path


class GitSource:
    """Expose source and evidence files at resolved Git revisions."""

    def __init__(self, root: Path) -> None:
        """Set the repository root."""
        self._root = root

    def revision(self, ref: str) -> str | None:
        """Resolve a ref, or report its absence."""
        result = subprocess.run(
            ["git", "rev-parse", "--verify", f"{ref}^{{commit}}"],
            cwd=self._root,
            capture_output=True,
            text=True,
            check=False,
        )
        return result.stdout.strip() if result.returncode == 0 else None

    def candidate_revision(self, number: int, expected: str) -> str | None:
        """Resolve the exact tested PR merge, fetching Git data if necessary.

        The checkout and executable renderer remain on the trusted branch.
        A moved merge ref must never be substituted for tested source.
        """
        if number < 1 or not re.fullmatch(r"[a-f0-9]{40}", expected):
            return None
        if self.revision(expected) == expected:
            return expected
        result = subprocess.run(
            ["git", "fetch", "--no-tags", "origin", f"refs/pull/{number}/merge"],
            cwd=self._root,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode == 0 and self.revision("FETCH_HEAD") == expected:
            return expected
        return None

    def tree(self, revision: str, path: str) -> str | None:
        """Resolve the exact directory tree, or report its absence."""
        result = subprocess.run(
            ["git", "rev-parse", "--verify", f"{revision}:{path}"],
            cwd=self._root,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            return None
        identity = result.stdout.strip()
        kind = subprocess.check_output(
            ["git", "cat-file", "-t", identity], cwd=self._root, text=True
        ).strip()
        return identity if kind == "tree" else None

    def root_tree(self, revision: str) -> str | None:
        """Resolve the complete immutable root tree."""
        result = subprocess.run(
            ["git", "rev-parse", "--verify", f"{revision}^{{tree}}"],
            cwd=self._root,
            capture_output=True,
            text=True,
            check=False,
        )
        return result.stdout.strip() if result.returncode == 0 else None

    def active_signature(self, revision: str) -> str:
        """Compare all active qualification inputs, not changing planning notes."""
        return subprocess.check_output(
            [
                "git",
                "ls-tree",
                revision,
                "--",
                "step.txt",
                "src",
                "tests",
                "examples",
                "api",
                "docs/specifications",
                "docs/verification",
                "docs/requirements.md",
                "docs/dhf/specifications",
                "docs/dhf/verification",
                "docs/dhf/requirements",
                "api-bindings.yml",
                "api-concepts.yml",
                "composition.yml",
                "model-collections.yml",
                "qualification.yml",
                "runtime.yml",
                "pyproject.toml",
                "ci.yml",
                ".github/actions/qualify",
                "tools",
            ],
            cwd=self._root,
            text=True,
        )

    def files(self, revision: str) -> list[str]:
        """List paths belonging to a resolved revision."""
        return subprocess.check_output(
            ["git", "ls-tree", "-r", "--name-only", revision],
            cwd=self._root,
            text=True,
        ).splitlines()

    def read(self, revision: str, path: str) -> str:
        """Read a text file from the exact revision."""
        return subprocess.check_output(
            ["git", "show", f"{revision}:{path}"],
            cwd=self._root,
            text=True,
            encoding="utf-8",
        )
