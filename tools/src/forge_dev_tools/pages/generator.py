"""Generate reader-oriented Markdown from immutable source and evidence."""

import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import quote

from forge_dev_tools.modeling_render import (
    operation_anchor,
    render_cheatsheet,
    render_geometry,
    render_reference,
)
from forge_dev_tools.pages.git_source import GitSource
from forge_dev_tools.pages.test_reports import TestReport, coverage_percent


class SiteGenerator:
    """Present stable, development and shared PR evidence without executing models."""

    def __init__(self, source: GitSource, repository: str) -> None:
        """Configure the source reader and raw artifact link owner."""
        self._source = source
        self._repo = f"https://github.com/{repository}/blob"

    def generate(self, output: Path) -> None:
        """Write each site lane using its own source and evidence revisions."""
        for lane, folder in (("main", output), ("dev", output / "dev")):
            self._lane(lane, folder)
        self._pr_lane(output / "pr")

    def _pr_lane(self, folder: Path) -> None:
        build = self._source.revision("refs/remotes/origin/build/pr")
        evidence = set(self._source.files(build)) if build else set()
        lines = [
            "# Shared PR preview",
            "",
            "Claim this single slot using the pr-output label on an open PR.",
            "",
        ]
        if build and "owner.json" in evidence:
            owner = json.loads(self._source.read(build, "owner.json"))
            status = owner.get("status", "unavailable")
            lines.extend(
                [
                    f"Claim status: **{_cell(status)}**",
                    "",
                    f"Evidence revision: `{build}`",
                    "",
                ]
            )
            if "pr" in owner:
                number = int(owner["pr"])
                lines.extend(
                    [
                        f"Owner: [PR #{number}]({self._repo.removesuffix('/blob')}/pull/{number})",
                        "",
                        f"Head: `{_cell(owner.get('head_sha', ''))}`",
                        "",
                        f"Tested merge revision: `{_cell(owner.get('merge_sha', ''))}`",
                        "",
                    ]
                )
            if status == "published":
                base = owner["base"]
                current_base = self._source.revision(f"refs/remotes/origin/{base}")
                if current_base != owner.get("base_sha"):
                    lines.extend(["**Stale: the target branch has changed.**", ""])
                conclusion = _cell(owner.get("conclusion", "unavailable"))
                run = int(owner["run_id"])
                lines.extend(
                    [
                        f"Qualification: **{conclusion}**",
                        "",
                        f"[Actions run {run}]({self._repo.removesuffix('/blob')}/actions/runs/{run})",
                        "",
                        "Candidate evidence only; not a qualified main/dev release.",
                        "",
                        "| Step | Qualification | Passed | Failed/errors | Skipped |",
                        "| --- | --- | ---: | ---: | ---: |",
                    ]
                )
                self._source.candidate_revision(int(owner["pr"]), owner["merge_sha"])
                for step in sorted(
                    {
                        path.split("/")[0]
                        for path in evidence
                        if re.match(r"^step[0-9]{4}/manifest\.json$", path)
                    }
                ):
                    result = self._step(
                        step,
                        owner["merge_sha"],
                        build,
                        set(),
                        evidence,
                        folder,
                        candidate=True,
                    )
                    lines.append(f"| [{step}](steps/{step}/) | {result} |")
            else:
                lines.append("No current candidate evidence is published.")
        else:
            lines.append("No PR output has been published.")
        _page(folder / "_index.md", "PR preview", "\n".join(lines))
        _page(
            folder / "steps/_index.md", "PR steps", "Candidate qualification evidence."
        )

    def _lane(self, lane: str, folder: Path) -> None:
        head = self._source.revision(f"refs/remotes/origin/{lane}")
        build = self._source.revision(f"refs/remotes/origin/build/{lane}")
        source_files = set(self._source.files(head)) if head else set()
        evidence = set(self._source.files(build)) if build else set()
        step_ids = {
            path.split("/")[0]
            for path in source_files | evidence
            if re.match(r"^step[0-9]{4}/", path)
        }
        if head and "step.txt" in source_files:
            active = self._source.read(head, "step.txt").strip()
            if not re.fullmatch(r"step[0-9]{4}", active):
                raise ValueError("Invalid active source step")
            step_ids.add(active)
            step_ids.update(self._archive_index(head, source_files))
        steps = sorted(step_ids)
        lines = [
            "# Forge development evidence",
            "",
            f"Lane: **{'Stable' if lane == 'main' else 'Development'}**",
            "",
            f"Source revision: `{head or 'Unavailable'}`",
            "",
            f"Evidence revision: `{build or 'Unavailable'}`",
            "",
            "Only published qualification evidence is shown here. "
            "Failed candidate runs remain in GitHub Actions.",
            "",
        ]
        if steps:
            lines.extend([f"Latest source step: **{steps[-1]}**", ""])
        if not build:
            lines.extend(["**No qualified build is published for this lane yet.**", ""])
        lines.extend(
            [
                "## Development steps",
                "",
                "| Step | Qualification | Passed | Failed/errors | Skipped |",
                "| --- | --- | ---: | ---: | ---: |",
            ]
        )
        latest = next(
            (
                step
                for step in reversed(steps)
                if f"{step}/docs/modeling.json" in evidence
            ),
            None,
        )
        if latest and build:
            lines[2:2] = [f"Latest published API: **[{latest}](steps/{latest}/)**", ""]
            data = self._modeling_data(build, latest, evidence, head=head)
            if data is not None:
                _modeling_pages(folder, data)
                revision = data.get("source_sha", "")
                guide_source = self._source.revision(revision) if revision else None
                has_guide = self._authoring_page(folder, latest, guide_source)
                lines[2:2] = [
                    (
                        "[Model Authoring Guide](model-authoring/) · "
                        if has_guide
                        else ""
                    )
                    + "[API Reference](api/) · [Cheatsheet](cheatsheet/)"
                    + (
                        " · [Specifications](specifications/)"
                        if data.get("specifications")
                        else ""
                    ),
                    "",
                ]
        for step in steps:
            result = self._step(step, head, build, source_files, evidence, folder)
            lines.append(f"| [{step}](steps/{step}/) | {result} |")
        if not steps:
            lines.extend(["", "No development steps have been published."])
        lines.extend(["", "## Project documentation", ""])
        if head:
            for name in ("requirements", "architecture", "design-impact", "plan"):
                path = f"docs/{name}.md"
                revision = (
                    self._source.revision("refs/remotes/origin/dev")
                    if name == "plan"
                    else head
                )
                if revision and path in self._source.files(revision):
                    text = self._source.read(revision, path)
                    _page(folder / "guide" / name / "index.md", name.title(), text)
                    lines.append(f"- [{name.title()}](guide/{name}/)")
        _page(
            folder / "_index.md",
            "Stable" if lane == "main" else "Development",
            "\n".join(lines),
        )
        _page(
            folder / "steps/_index.md",
            "Development steps",
            "Select a step from the sidebar.",
        )

    def _step(
        self,
        step: str,
        head: str | None,
        build: str | None,
        source_files: set[str],
        evidence: set[str],
        folder: Path,
        *,
        candidate: bool = False,
    ) -> str:
        manifest_path = f"{step}/manifest.json"
        lines: list[str] = []
        manifest: dict[str, Any] = {}
        qualified = None
        if build and manifest_path in evidence:
            manifest = json.loads(self._source.read(build, manifest_path))
            revision = manifest.get("source_sha")
            if isinstance(revision, str) and re.fullmatch(r"[a-f0-9]{40}", revision):
                qualified = self._source.revision(revision)
        gates = manifest.get("gates", {})
        status = manifest.get("result") or (
            "passed"
            if gates and all(v == "passed" for v in gates.values())
            else "unavailable"
        )
        if manifest and not self._matches_step(step, qualified, head, candidate):
            status = f"{status} (stale)"
        lines.extend(
            [
                f"Qualification: **{_cell(status)}**",
                "",
                f"Qualified source: `{_cell(manifest.get('source_sha', 'Unavailable'))}`",
                "",
            ]
        )
        if candidate:
            source = qualified if qualified == head else None
        else:
            source = qualified or (
                self._step_source(head, step) if not manifest else None
            )
        files = set(self._source.files(source)) if source else set()
        prefix = _source_prefix(step, files)
        if candidate and head:
            path = prefix.rstrip("/")
            lines.extend([f"[Tested source]({self._link(head, path)})", ""])
        if manifest and not source:
            lines.extend(
                ["Tested source is unavailable; current source is not substituted.", ""]
            )
        readme = f"{prefix}README.md"
        if source and readme in files:
            lines.extend(
                [
                    f"[Step design and README]({self._link(source, readme)})",
                    "",
                ]
            )
        design_log = f"{prefix}design-log.md"
        if source and design_log in files:
            lines.extend([f"[Design log]({self._link(source, design_log)})", ""])
        lines.extend(
            self._model_results(
                step, source, files, build if manifest else None, evidence
            )
        )
        counts = [0, 0, 0]
        if build and manifest:
            lines.extend(
                ["## Qualification checks", "", "| Gate | Status |", "| --- | --- |"]
            )
            for name, result in manifest.get("layer_status", gates).items():
                lines.append(f"| {_cell(name)} | {_cell(result)} |")
            for name, result in manifest.get("checks", {}).items():
                reason = result.get("reason", "")
                lines.append(
                    f"| {_cell(name)} | {_cell(result['status'] + ' ' + reason)} |"
                )
            lines.extend(["## API documentation", ""])
            data = self._modeling_data(
                build, step, evidence, head=head, candidate=candidate
            )
            if data is not None:
                _modeling_pages(folder / "steps" / step, data)
                if not candidate and self._authoring_page(
                    folder / "steps" / step, step, source
                ):
                    lines.append("- [Model Authoring Guide](model-authoring/)")
                lines.extend(["- [API Reference](api/)", "- [Cheatsheet](cheatsheet/)"])
                lines.append(
                    "- [Specifications](specifications/)"
                    if data.get("specifications")
                    else "- Specification not yet available for this revision."
                )
            for name in ("reference", "concepts"):
                path = f"{step}/docs/{name}.md"
                if path in evidence:
                    text = self._source.read(build, path)
                    if candidate:
                        text = _code(text, "text")
                    else:
                        for artifact in (
                            "ir.json",
                            "execution.json",
                            "verification.json",
                        ):
                            text = text.replace(
                                f"../examples/single_box/{artifact}",
                                self._link(
                                    build, f"{step}/examples/single_box/{artifact}"
                                ),
                            )
                        text = text.replace(
                            "../examples/stub_single_box/execution.json",
                            self._link(
                                build, f"{step}/examples/stub_single_box/execution.json"
                            ),
                        )
                        text = text.replace(
                            "../examples/join/ir.json",
                            self._link(build, f"{step}/examples/join/ir.json"),
                        )
                    _page(
                        folder / "steps" / step / name / "index.md",
                        "Developer Reference"
                        if name == "reference"
                        else "Developer Concepts",
                        text,
                    )
                    label = (
                        "Developer Reference"
                        if name == "reference"
                        else "Developer Concepts"
                    )
                    lines.append(f"- [{label}]({name}/)")
            lines.extend(["", "## Test results", ""])
            reports = []
            for path in sorted(evidence):
                if (
                    path.startswith(f"{step}/tests/")
                    and path.endswith(".xml")
                    and not path.endswith("/coverage.xml")
                ):
                    report = TestReport.parse(self._source.read(build, path))
                    reports.append((path, report))
                    counts[0] += report.passed
                    counts[1] += report.failures + report.errors
                    counts[2] += report.skipped
            if reports:
                lines.extend(
                    [
                        "| Suite | Passed | Failed | Errors | Skipped | Seconds |",
                        "| --- | ---: | ---: | ---: | ---: | ---: |",
                    ]
                )
                for path, report in reports:
                    lines.append(
                        f"| [{Path(path).stem}]({self._link(build, path)}) | "
                        f"{report.passed} | {report.failures} | {report.errors} | "
                        f"{report.skipped} | {report.seconds:.3f} |"
                    )
                for path, report in reports:
                    lines.extend(
                        [
                            "",
                            f"### {Path(path).stem} cases",
                            "",
                            "| Test | Status | Seconds |",
                            "| --- | --- | ---: |",
                        ]
                    )
                    for case in report.cases:
                        lines.append(
                            f"| {_cell(case.name)} | {case.status} | {_cell(case.seconds)} |"
                        )
                    for case in report.cases:
                        if case.detail:
                            lines.extend(
                                [
                                    "",
                                    f"**{_cell(case.name)}**",
                                    "",
                                    _code(case.detail, "text"),
                                ]
                            )
            else:
                lines.append("No JUnit reports available.")
            coverage = f"{step}/tests/coverage.xml"
            value = (
                coverage_percent(self._source.read(build, coverage))
                if coverage in evidence
                else "Unavailable"
            )
            lines.extend(["", f"Line coverage: **{value}**", "", "## Raw evidence", ""])
            for path in sorted(evidence):
                if path.startswith(f"{step}/"):
                    lines.append(
                        f"- [{path.removeprefix(step + '/')} ]({self._link(build, path)})"
                    )
        elif step == "step0000":
            lines.append("Tooling documentation; no standalone CAD qualification.")
        else:
            lines.append("No qualified evidence is available for this step.")
        _page(folder / "steps" / step / "_index.md", step, "\n".join(lines))
        totals = " | ".join(str(value) for value in counts) if manifest else "— | — | —"
        return f"{status} | {totals}"

    def _authoring_page(self, folder: Path, step: str, source: str | None) -> bool:
        """Render only the authoring guide from the matching source snapshot."""
        if not source:
            return False
        files = set(self._source.files(source))
        path = f"{_source_prefix(step, files)}model-authoring.md"
        if path not in files:
            return False
        text = self._source.read(source, path)
        _page(folder / "model-authoring/index.md", "Model Authoring Guide", text)
        return True

    def _model_results(
        self,
        step: str,
        source: str | None,
        files: set[str],
        build: str | None,
        evidence: set[str],
    ) -> list[str]:
        prefix = f"{step}/examples/"
        models: dict[str, dict[str, str]] = {}
        for path in sorted(evidence) if build else []:
            if path.startswith(prefix):
                case, separator, artifact = path.removeprefix(prefix).partition("/")
                if separator:
                    if case.startswith("stub_"):
                        case = case.removeprefix("stub_")
                        artifact = f"stub/{artifact}"
                    models.setdefault(case, {})[artifact] = path

        sources: dict[str, str] = {}
        source_prefix = f"{_source_prefix(step, files)}examples/"
        for path in sorted(files) if source else []:
            if path.startswith(source_prefix) and path.endswith("/model.py"):
                case = (
                    path.removeprefix(source_prefix)
                    .removesuffix("model.py")
                    .rstrip("/")
                )
                case = case or "single_box"
                sources[case] = path
                models.setdefault(case, {})

        if not models:
            return []
        lines = ["## Model results" if build else "## Model source", ""]
        if source and not build:
            lines.extend(["Current unqualified source.", ""])
        for case in sorted(
            models,
            key=lambda name: (
                "preview.png" not in models[name],
                name != "single_box",
                name,
            ),
        ):
            artifacts = models[case]
            title = case.replace("_", " ").replace("-", " ").capitalize()
            lines.extend([f"### {_cell(title)}", ""])
            if build and "preview.png" in artifacts:
                raw = self._repo.replace(
                    "https://github.com/", "https://raw.githubusercontent.com/"
                ).removesuffix("/blob")
                url = f"{raw}/{build}/{quote(artifacts['preview.png'], safe='/')}"
                lines.extend(
                    [f"[![{_cell(title)} — native preview]({url})]({url})", ""]
                )
            if build and "verification.json" in artifacts:
                verification = json.loads(
                    self._source.read(build, artifacts["verification.json"])
                )
                status = _cell(str(verification.get("result", "unavailable")))
                observed = verification.get("observed", {})
                summary = f"Geometry verification: **{status}**."
                if isinstance(observed, list):
                    summary += f" Bodies: {len(observed)}."
                if isinstance(observed, dict) and "volume_mm3" in observed:
                    summary += f" Volume: {_cell(str(observed['volume_mm3']))} mm³."
                if isinstance(observed, dict) and "body_count" in observed:
                    summary += f" Bodies: {_cell(str(observed['body_count']))}."
                lines.extend([summary, ""])
            elif build:
                lines.extend(["No native geometry verification available.", ""])

            links = []
            if source and case in sources:
                links.append(f"[Model source]({self._link(source, sources[case])})")
            if build:
                for artifact, label in (
                    ("model.sc", "Native model"),
                    ("verification.json", "Verification"),
                    ("ir.json", "IR"),
                    ("execution.json", "Execution"),
                    ("session.md", "Session log"),
                    ("session.json", "Session JSON"),
                    ("diagnostic.json", "Diagnostic"),
                    ("exit_status.json", "Exit status"),
                    ("stub/execution.json", "Simulated execution"),
                ):
                    if artifact in artifacts:
                        links.append(
                            f"[{label}]({self._link(build, artifacts[artifact])})"
                        )
            if links:
                lines.extend([" · ".join(links), ""])
            if source and case in sources:
                lines.extend(
                    [_code(self._source.read(source, sources[case]), "python"), ""]
                )
            log_paths = [
                (artifact, path)
                for artifact, path in sorted(artifacts.items())
                if artifact.startswith(("logs/", "stub/logs/"))
            ]
            if build and log_paths:
                lines.extend(["#### Logging", ""])
                for artifact, path in log_paths:
                    label = _cell(artifact.removeprefix("logs/"))
                    lines.append(f"- [{label}]({self._link(build, path)})")
                lines.append("")
        return lines

    def _modeling_data(
        self,
        build: str,
        step: str,
        evidence: set[str],
        *,
        head: str | None,
        candidate: bool = False,
    ) -> dict[str, Any] | None:
        path = f"{step}/docs/modeling.json"
        if path not in evidence:
            return None
        data = json.loads(self._source.read(build, path))
        if data.get("schema") != 1 or data.get("step") != step:
            raise ValueError("Invalid modeling evidence metadata")
        manifest = json.loads(self._source.read(build, f"{step}/manifest.json"))
        revision = manifest.get("source_sha", "")
        data["source_sha"] = revision
        result = manifest.get("result", "unavailable")
        if candidate:
            result = f"Candidate — {result}; not an accepted release"
        elif not self._matches_step(
            step, self._source.revision(revision) if revision else None, head, False
        ):
            result = f"{result} (stale)"
        data["qualification"] = result
        spec_path = f"{step}/docs/specifications.json"
        if spec_path in evidence:
            specs = json.loads(self._source.read(build, spec_path))
            if specs.get("schema") != 1 or specs.get("step") != step:
                raise ValueError("Invalid specification evidence metadata")
            data["specifications"] = specs
            verification_path = f"{step}/tests/verification.json"
            if verification_path in evidence:
                observed = json.loads(self._source.read(build, verification_path))
                if (
                    observed.get("schema") != 1
                    or observed.get("step") != step
                    or observed.get("source_sha") != revision
                ):
                    data["verification_warning"] = (
                        "Stale or incompatible test evidence."
                    )
                else:
                    for test in observed["tests"]:
                        if revision:
                            test["source_link"] = (
                                self._link(revision, test["source"])
                                + f"#L{int(test['line'])}"
                            )
                        for case in test["cases"]:
                            report = f"{step}/{case.get('report', '')}"
                            if report in evidence:
                                case["report_link"] = self._link(build, report)
                    data["verification"] = observed
        for op in data["operations"]:
            links = {}
            for name, relative in op["evidence"].items():
                target = f"{step}/{relative.removeprefix('../')}"
                if target in evidence:
                    links[name] = self._link(build, target)
            op["evidence"] = links
        return data

    def _matches_step(
        self, step: str, qualified: str | None, head: str | None, candidate: bool
    ) -> bool:
        if not qualified or not head:
            return False
        if qualified == head:
            return True
        if candidate:
            return False
        current = self._step_source(head, step)
        if current is None:
            return False
        original = self._source.tree(qualified, step)
        if original is not None:
            tree = self._source.tree(current, step) or self._source.root_tree(current)
            return original == tree
        if (
            "step.txt" in self._source.files(qualified)
            and "step.txt" in self._source.files(current)
            and self._source.read(qualified, "step.txt").strip() == step
            and self._source.read(current, "step.txt").strip() == step
        ):
            return self._source.active_signature(qualified) == (
                self._source.active_signature(current)
            )
        return False

    def _archive_index(self, head: str, files: set[str]) -> dict[str, dict[str, str]]:
        path = "docs/history/snapshots.json"
        if path not in files:
            return {}
        data = json.loads(self._source.read(head, path))
        if data.get("schema") != 1 or data.get("archive") != "archive/steps":
            raise ValueError("Invalid historical snapshot index")
        return {
            name: row
            for name, row in data["steps"].items()
            if re.fullmatch(r"step[0-9]{4}", name)
        }

    def _step_source(self, head: str | None, step: str) -> str | None:
        if not head:
            return None
        if self._source.tree(head, step):
            return head
        files = set(self._source.files(head))
        if "step.txt" not in files:
            return None
        active = self._source.read(head, "step.txt").strip()
        if step == active:
            return head
        if step > active:
            return None
        row = self._archive_index(head, files).get(step)
        if row:
            revision = self._source.revision(row["commit"])
            if revision and self._source.root_tree(revision) == row["tree"]:
                return revision
            return None
        revision = self._source.revision(f"refs/tags/snapshot/{step}")
        if (
            revision
            and "step.txt" in self._source.files(revision)
            and self._source.read(revision, "step.txt").strip() == step
        ):
            return revision
        return None

    def _link(self, revision: str, path: str) -> str:
        return f"{self._repo}/{revision}/{quote(path, safe='/')}"


def _source_prefix(step: str, files: set[str]) -> str:
    """Map logical step IDs to legacy subdirectories or root source files."""
    prefix = f"{step}/"
    return prefix if any(path.startswith(prefix) for path in files) else ""


def _modeling_pages(folder: Path, data: dict[str, Any]) -> None:
    data = _modeling_presentation(data)
    if data.get("specifications"):
        _specification_pages(folder, data)
    categories: dict[str, list[dict[str, Any]]] = {}
    titles = {}
    for op in data["operations"]:
        operation_anchor(op["id"])
        parts = op.get("presentation_id", op["id"]).split(".")[:-1]
        for depth, category in enumerate(op["categories"], start=1):
            key = "/".join(parts[:depth])
            if key != category["id"]:
                raise ValueError(f"Invalid category path: {key}")
            categories.setdefault(key, []).append(op)
            titles[key] = category["title"]
    links = [
        f"- [{_cell(titles[key])}]({key}/)" for key in categories if "/" not in key
    ]
    overviews = _shape_overviews(data)
    for slug, (title, body) in overviews.items():
        if slug not in categories:
            _page(folder / "api" / slug / "_index.md", title, body)
    links = [
        f"- [{title}]({slug}/)"
        for slug, (title, _) in overviews.items()
        if slug not in categories
    ] + links
    geometry = data.get("geometry_types", [])
    if geometry:
        links.append("- [Geometry](geometry/)")
        for entry in geometry:
            name = entry["name"]
            slug = name.lower()
            if not slug.isidentifier():
                raise ValueError(f"Invalid geometry type: {name}")
            _page(
                folder / "api" / "geometry" / slug / "index.md",
                name,
                render_geometry(entry),
            )
        _page(
            folder / "api/geometry/_index.md",
            "Geometry",
            render_reference({**data, "operations": []}),
        )
    reference = render_reference(data, geometry_path="geometry/")
    navigation = "\n".join(["## Categories", "", *links, ""])
    _page(folder / "api/_index.md", "API Reference", navigation + "\n" + reference)
    for key, operations in categories.items():
        subset = {**data, "operations": operations}
        children = [
            f"- [{_cell(titles[child])}]({child.rsplit('/', 1)[-1]}/)"
            for child in categories
            if child.rpartition("/")[0] == key
        ]
        geometry_path = "../" * len(key.split("/")) + "geometry/"
        body = "\n".join(
            [
                *children,
                "",
                render_reference(
                    subset, geometry_path=geometry_path, include_geometry=False
                ),
            ]
        )
        if key == "primitives2d" and any(
            op["id"] == "primitives2d.move" for op in data["operations"]
        ):
            body += (
                '\n<span id="primitives2d-move"></span>\n\n'
                "[2D transformations](../transformations/#primitives2d-move)\n"
            )
        if key in overviews:
            body = overviews[key][1] + "\n\n" + body
        _page(folder / "api" / key / "_index.md", titles[key], body)
    _page(
        folder / "cheatsheet/index.md",
        "Cheatsheet",
        render_cheatsheet(data, "../api/"),
    )


def _specification_pages(folder: Path, data: dict[str, Any]) -> None:
    """Present specifications and current API together, without claiming proof."""
    specs = data["specifications"]
    root = folder / "specifications"
    operations = {op["id"]: op for op in data["operations"]}
    geometry = {entry["concept"]: entry for entry in data.get("geometry_types", [])}
    family_links: dict[str, list[tuple[str, str]]] = {}
    category_titles = {
        category["id"]: category["title"]
        for op in operations.values()
        for category in op["categories"]
    }
    navigation: dict[str, dict[str, str]] = {"": {}}
    for family in specs["families"]:
        key = family["key"]
        if not re.fullmatch(r"[a-z0-9-]+(?:/[a-z0-9-]+)*", key):
            raise ValueError(f"Invalid specification family: {key}")
        parts = key.split("/")
        for depth, part in enumerate(parts):
            parent = "/".join(parts[:depth])
            child = "/".join(parts[: depth + 1])
            title = (
                family["title"]
                if depth == len(parts) - 1
                else category_titles.get(child, part.replace("-", " ").title())
            )
            navigation.setdefault(parent, {})[part] = title
        unknown = set(family["api"]) - operations.keys() - geometry.keys()
        if unknown:
            raise ValueError(f"Unknown normalized API IDs: {sorted(unknown)}")
        selected = [
            operations[api_id] for api_id in family["api"] if api_id in operations
        ]
        selected_geometry = [
            geometry[api_id] for api_id in family["api"] if api_id in geometry
        ]
        api_path = "../" * (len(parts) + 1) + "api/"
        clauses = family["specifications"]
        spec_ids = {clause["id"] for clause in clauses}
        backends = [
            item
            for item in specs["backends"]
            if spec_ids.intersection(item["realizes"])
        ]
        targets = spec_ids | set(family["api"]) | {item["id"] for item in backends}
        verifications = [
            item
            for item in specs["verifications"]
            if targets.intersection(item["verifies"])
        ]
        lines = [
            f"**{len(clauses)} functional specifications · "
            f"{len(backends)} backend specifications · "
            f"{len(verifications)} verification obligations**",
            "",
            f"Snapshot: **{_cell(data['step'])}** · "
            f"Qualification: **{_cell(data.get('qualification', 'unavailable'))}**",
            "",
            f"Qualified source: `{_cell(data.get('source_sha', 'Unavailable'))}`",
            "",
            "Read the expected behavior, then consult the API and test evidence.",
            "",
            "## Functional specification",
            "",
        ]
        for clause in clauses:
            identifier = clause["id"]
            lines.extend(
                [
                    f"### {_spec_title(clause)} {{#{identifier.lower()}}}",
                    "",
                    _cell(clause["statement"]),
                    "",
                    f"Reference: `{identifier}`",
                    "",
                ]
            )
        if selected or selected_geometry:
            lines.extend(
                [
                    "## API definition",
                    "",
                    f"[Standalone API Reference]({api_path})",
                    "",
                ]
            )
            if selected:
                operation = selected[0]
                lines.extend(
                    [
                        _cell(operation.get("summary", operation["description"])),
                        "",
                        _code(operation["syntax"], "python"),
                        "",
                    ]
                )
                if operation.get("usage"):
                    usage = operation["usage"][0]
                    lines.extend(
                        [
                            _cell(usage["description"]),
                            "",
                            _code(usage["code"], "python"),
                            "",
                        ]
                    )
            lines.extend(
                [
                    '{{< forge-details "Complete API contract" >}}',
                    "",
                    render_reference(
                        {**data, "operations": selected},
                        geometry_path=api_path + "geometry/",
                        section_heading="Complete API contract",
                        selected_geometry=selected_geometry,
                    ),
                    "",
                    "{{< /forge-details >}}",
                    "",
                ]
            )
        lines.extend(["", "## Backend specification", ""])
        for backend in sorted({item["backend"] for item in backends}):
            lines.extend([f"### {_cell(backend)}", ""])
            for item in backends:
                if item["backend"] == backend:
                    lines.extend(
                        [
                            f"#### {_spec_title(item)} {{#{item['id'].lower()}}}",
                            "",
                            _cell(item["statement"]),
                            "",
                            f"Reference: `{item['id']}`",
                            "",
                            "Realizes: " + _spec_refs(item["realizes"], spec_ids),
                            "",
                        ]
                    )
        if not backends:
            lines.extend(["No backend specification available.", ""])
        lines.extend(
            [
                "## Verification specification",
                "",
                "Test markers declare intent; observed outcomes do not by themselves "
                "prove assertion adequacy. API example evidence is separate.",
                "",
            ]
        )
        observed = data.get("verification")
        if data.get("verification_warning"):
            lines.extend([_cell(data["verification_warning"]), ""])
        if observed is not None:
            if observed["exploratory"] or not observed["source_clean"]:
                lines.extend(
                    ["**Diagnostic evidence only** (focused or dirty source).", ""]
                )
            if runtime := observed.get("runtime"):
                lines.extend([f"Native runtime: {_cell(runtime['cli_version'])}.", ""])
        if verifications:
            lines.extend(
                [
                    "| Behavior | Test layer | Observed cases |",
                    "| --- | --- | --- |",
                ]
            )
        for item in verifications:
            identifier = item["id"]
            title = _spec_title(identifier)
            outcome = _verification_summary(identifier, observed)
            lines.append(
                f"| [{title}](#{identifier.lower()}) | "
                f"{_owner_title(item['owner'])} | {outcome} |"
            )
        lines.append("")
        local_ids = spec_ids | {item["id"] for item in backends}
        for item in verifications:
            identifier = item["id"]
            family_links.setdefault(identifier, []).append((key, family["title"]))
            lines.extend(
                [
                    f"### {_spec_title(identifier)} {{#{identifier.lower()}}}",
                    "",
                    f"**{_verification_summary(identifier, observed)}** · "
                    f"{_owner_title(item['owner'])}",
                    "",
                    _cell(item["method"]),
                    "",
                    "**Acceptance criteria**",
                    "",
                    *[f"- {_cell(criterion)}" for criterion in item["criteria"]],
                    "",
                    '{{< forge-details "Technical details and test evidence" >}}',
                    "",
                    f"Verification ID: `{identifier}`",
                    "",
                    "Verifies: " + _spec_refs(item["verifies"], local_ids),
                    "",
                    f"Owner: {_cell(item['owner'])}",
                    "",
                    *_verification_cases(identifier, observed),
                    "{{< /forge-details >}}",
                    "",
                ]
            )
        if not verifications:
            lines.append("No verification specification available.")
        _page(root / key / "index.md", family["title"], "\n".join(lines))
    for key, children in navigation.items():
        title = (
            category_titles.get(key, key.rsplit("/", 1)[-1].title())
            if key
            else "Specifications"
        )
        lines = [
            "Functional, API and backend specifications with verification criteria.",
            "",
            *[f"- [{_cell(name)}]({slug}/)" for slug, name in children.items()],
        ]
        if not key:
            lines.extend(["", "[Verification matrix](verification-matrix/)"])
        _page(root / key / "_index.md", title, "\n".join(lines))
    _verification_matrix(root, data, family_links)


def _verification_matrix(
    root: Path,
    data: dict[str, Any],
    family_links: dict[str, list[tuple[str, str]]],
) -> None:
    """Summarize revision-bound declarations and observed outcomes."""
    verifications = data["specifications"]["verifications"]
    observed = data.get("verification")
    lines = [
        "# Verification matrix",
        "",
        f"Snapshot: **{_cell(data['step'])}**",
        "",
        f"Qualified source: `{_cell(data.get('source_sha', 'Unavailable'))}`",
        "",
        f"Qualification: **{_cell(data.get('qualification', 'unavailable'))}**",
        "",
        "A declaration is not proof of completeness or assertion adequacy.",
        "Counts are concrete pytest cases, not unique logical tests or requirements.",
        "Cases linked to multiple verification IDs appear in multiple rows.",
        "",
    ]
    if data.get("verification_warning"):
        lines.extend([_cell(data["verification_warning"]), ""])
    if observed is None:
        lines.extend(["No revision-bound test evidence available.", ""])
    elif observed["exploratory"] or not observed["source_clean"]:
        lines.extend(["**Diagnostic evidence only** (focused or dirty source).", ""])
    lines.extend(
        [
            "| Verification | Verifies | Family | Logical tests | Observed cases |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    tests = (observed or {}).get("tests", [])
    for verification in verifications:
        identifier = verification["id"]
        links = [
            f"[{_cell(title)}](../{key}/#{identifier.lower()})"
            for key, title in family_links.get(identifier, [])
        ]
        linked = [test for test in tests if identifier in test["verifies"]]
        counts: dict[str, int] = {}
        for test in linked:
            if not test["cases"]:
                counts["not collected (logical test)"] = (
                    counts.get("not collected (logical test)", 0) + 1
                )
            for case in test["cases"]:
                status = case["status"]
                counts[status] = counts.get(status, 0) + 1
        status_text = ", ".join(
            f"{status}: {count}" for status, count in sorted(counts.items())
        )
        logical = str(len(linked)) if linked else "Unmapped"
        if observed is None:
            logical = "Unavailable"
        lines.append(
            f"| {_cell(identifier)} | {_cell(', '.join(verification['verifies']))} | "
            f"{', '.join(links) or '—'} | {logical} | "
            f"{_cell(status_text) if status_text else '—'} |"
        )
    _page(
        root / "verification-matrix/index.md", "Verification matrix", "\n".join(lines)
    )


def _spec_title(record: dict[str, Any]) -> str:
    """Prefer a source-authored title; older evidence keeps an ID-derived label."""
    if record.get("title"):
        return _cell(record["title"])
    identifier = record["id"]
    parts = identifier.split("-")
    offset = 3 if identifier.startswith("BKS-") else 2
    words = parts[offset:] or parts[-1:]
    return _cell(" ".join(words).capitalize())


def _spec_refs(identifiers: list[str], local: set[str]) -> str:
    return ", ".join(
        f"[`{item}`](#{item.lower()})" if item in local else f"`{_cell(item)}`"
        for item in identifiers
    )


def _owner_title(owner: str) -> str:
    return {
        "unit.frontend": "Frontend unit",
        "unit.backend": "Backend unit",
        "unit.ir": "IR unit",
        "unit.shared": "Shared unit",
        "unit.legacy": "Legacy unit",
        "native.legacy": "Legacy native",
        "integration.source": "Source integration",
        "integration.forge": "Forge native",
        "integration.backend.solidcraft": "SolidCraft native",
    }.get(owner, _cell(owner))


def _verification_summary(identifier: str, observed: dict[str, Any] | None) -> str:
    """Summarize observed cases only; a declared marker is not a pass."""
    if observed is None:
        return "Mapping unavailable"
    tests = [
        test for test in observed.get("tests", []) if identifier in test["verifies"]
    ]
    if not tests:
        return "Unmapped"
    counts: dict[str, int] = {}
    for test in tests:
        if not test["cases"]:
            counts["not collected"] = counts.get("not collected", 0) + 1
        for case in test["cases"]:
            status = case["status"]
            counts[status] = counts.get(status, 0) + 1
    return ", ".join(
        f"{count} {_cell(status)}" for status, count in sorted(counts.items())
    )


def _verification_badge(identifier: str, observed: dict[str, Any] | None) -> str:
    """Style observed outcomes without converting partial or missing evidence to pass."""
    summary = _verification_summary(identifier, observed)
    if re.fullmatch(r"[0-9]+ passed", summary):
        state = "ok"
    elif "failed" in summary or "error" in summary:
        state = "failed"
    elif summary in {"Mapping unavailable", "Unmapped"}:
        state = "unknown"
    else:
        state = "pending"
    return f'{{{{< forge-status "{state}" {json.dumps(summary)} >}}}}'


def _verification_cases(identifier: str, observed: dict[str, Any] | None) -> list[str]:
    """Describe only declared test links and the outcomes actually observed."""
    if observed is None:
        return ["Evidence: **Mapping unavailable**.", ""]
    tests = [
        test for test in observed.get("tests", []) if identifier in test["verifies"]
    ]
    if not tests:
        return ["Evidence: **Unmapped**.", ""]
    lines = []
    for test in tests:
        name = _cell(test["id"])
        if test.get("source_link"):
            name = f"[{name}]({test['source_link']})"
        lines.extend([f"Test: **{name}**", ""])
        if not test["cases"]:
            lines.extend(["Declared; no collected cases in this run.", ""])
            continue
        lines.extend(["| Exact pytest case | Outcome |", "| --- | --- |"])
        for case in test["cases"]:
            status = _cell(case["status"])
            if case.get("report_link"):
                status = f"[{status}]({case['report_link']})"
            lines.append(f"| {_cell(case['nodeid'])} | {status} |")
        lines.append("")
    return lines


def _shape_overviews(data: dict[str, Any]) -> dict[str, tuple[str, str]]:
    """Index operations by documented implementation owner, without duplicating them."""
    overviews = {}
    for name, slug, primitive in (
        ("Shape", "shape", "primitives3d"),
        ("Shape2D", "shape2d", "primitives2d"),
    ):
        operations = [
            op
            for op in data["operations"]
            if any(
                item["symbol"].split(".")[-2] == name
                for item in op.get("implementation", [])
                if "." in item["symbol"]
            )
        ]
        constructors = [
            op
            for op in data["operations"]
            if op["id"].startswith(primitive + ".") and op.get("form") == "constructor"
        ]
        if not operations and not constructors:
            continue
        description = (
            "Common 3D geometry interface. Primitives and the results of solid "
            "modeling operations are shapes."
            if name == "Shape"
            else "Common planar geometry interface. Sketch entities and independent "
            "planar values share operations; their ownership semantics can differ."
        )
        lines = [
            description,
            "",
            "## Creating geometry",
            "",
            f"See [primitives](../{primitive}/) for constructors.",
            "",
            "## Available operations",
            "",
            "| Operation | Syntax | Description |",
            "| --- | --- | --- |",
        ]
        for op in operations:
            category = op.get("presentation_id", op["id"]).rsplit(".", 1)[0]
            category = category.replace(".", "/")
            anchor = operation_anchor(op["id"])
            syntax = _cell(op["syntax"].replace("\n", " / "))
            label = _cell(op["name"])
            summary = _cell(op.get("summary", op["description"]))
            lines.append(
                f"| [{label}](../{category}/#{anchor}) | `{syntax}` | {summary} |"
            )
        overviews[slug] = (name, "\n".join(lines))
    return overviews


def _modeling_presentation(data: dict[str, Any]) -> dict[str, Any]:
    """Group historical planar moves with solid transformations in Pages."""
    operations = data["operations"]
    planar = next((op for op in operations if op["id"] == "primitives2d.move"), None)
    if planar is None:
        return data
    planar = {
        **planar,
        "name": "move (2D)",
        "presentation_id": "transformations.move2d",
        "categories": [{"id": "transformations", "title": "Transformations"}],
    }
    grouped = []
    for op in operations:
        if op["id"] == "primitives2d.move":
            continue
        if op["id"] == "transformations.move":
            grouped.extend([{**op, "name": "move (3D)"}, planar])
        else:
            grouped.append(op)
    if planar not in grouped:
        grouped.append(planar)
    return {**data, "operations": grouped}


def _page(path: Path, title: str, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"---\ntitle: {json.dumps(title)}\n---\n\n{body}\n", encoding="utf-8"
    )


def _cell(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("|", "&#124;")
        .replace("[", "&#91;")
        .replace("]", "&#93;")
        .replace("`", "&#96;")
        .replace("\n", " ")
        .replace("{{", "&#123;&#123;")
    )


def _code(text: str, language: str) -> str:
    text = text.replace("{{", "{\u200b{")
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}{language}\n{text.rstrip()}\n{fence}"
