"""Generate reader-oriented Markdown from immutable source and evidence."""

import json
import posixpath
import re
from pathlib import Path
from typing import Any
from urllib.parse import quote

from forge_dev_tools.archive import PARKED_STEPS
from forge_dev_tools.modeling_render import (
    operation_anchor,
    render_cheatsheet,
    render_geometry,
    render_reference,
)
from forge_dev_tools.pages.git_source import GitSource
from forge_dev_tools.pages.prepare_checkout import archive_index_path
from forge_dev_tools.pages.site_data import write_developer_data, write_modeling_data
from forge_dev_tools.pages.test_reports import TestReport, coverage_percent
from forge_dev_tools.published_evidence import published_baseline


class SiteGenerator:
    """Present stable, development and shared PR evidence without executing models."""

    def __init__(self, source: GitSource, repository: str) -> None:
        """Configure the source reader and raw artifact link owner."""
        self._source = source
        self._repo = f"https://github.com/{repository}/blob"

    def generate(
        self,
        output: Path,
        history: Path | None = None,
        *,
        data_root: Path | None = None,
    ) -> None:
        """Generate current and independent per-lane history content roots."""
        history = history if history is not None else output.parent / "history-content"
        if data_root is not None:
            write_modeling_data(data_root, "candidate", {})
            write_developer_data(data_root, "candidate", {})
        for lane in ("main", "dev", "test"):
            self.generate_lane(lane, output, history, data_root=data_root)

    def generate_lane(
        self,
        lane: str,
        output: Path,
        history: Path,
        *,
        data_root: Path | None = None,
        test_build: str | None = None,
    ) -> None:
        """Stage a single lane at its normal Pages-relative paths."""
        if lane == "test":
            self._pr_lane(output / "pr", build=test_build)
            return
        if test_build is not None:
            raise ValueError("Explicit test evidence is only valid for the test lane")
        if lane not in {"main", "dev"}:
            raise ValueError(f"Unknown documentation lane: {lane}")
        if data_root is not None:
            write_modeling_data(data_root, lane, {})
            if lane == "dev":
                write_developer_data(data_root, lane, {})
        folder = output if lane == "main" else output / lane
        self._lane(lane, folder, history / lane, data_root=data_root)

    def _pr_lane(self, folder: Path, *, build: str | None = None) -> None:
        build = build or self._source.revision("refs/remotes/origin/build/test")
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

    def _lane(
        self, lane: str, folder: Path, history: Path, *, data_root: Path | None = None
    ) -> None:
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
            "Modeling documentation for the published qualification of this lane.",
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
        latest = None
        if build:
            for step in reversed(steps):
                manifest_path = f"{step}/manifest.json"
                if manifest_path not in evidence:
                    continue
                manifest = json.loads(self._source.read(build, manifest_path))
                gates = manifest.get("gates", {})
                status = manifest.get("result") or (
                    "passed"
                    if gates and all(v == "passed" for v in gates.values())
                    else "unavailable"
                )
                if status == "passed":
                    latest = step
                    break
        if latest and build:
            lines[2:2] = [
                f"Latest published qualification: **[{latest}](history/{latest}/)**",
                "",
                "[Development history](history/)",
                "",
                f"Qualified source: `{_cell(manifest.get('source_sha', 'Unavailable'))}`",
                "",
            ]
            data = self._modeling_data(build, latest, evidence, head=head)
            if data is not None:
                if data_root is not None:
                    write_modeling_data(data_root, lane, data)
                walkthroughs = _modeling_pages(
                    folder, data, native_specifications=data_root is not None
                )
                revision = data.get("source_sha", "")
                guide_source = self._source.revision(revision) if revision else None
                has_guide = self._authoring_page(folder, latest, guide_source)
                lines[2:2] = _reader_routes(
                    walkthroughs=walkthroughs,
                    authoring=has_guide,
                    specifications=bool(data.get("specifications")),
                )
            else:
                for name in ("reference", "concepts"):
                    document = f"{latest}/docs/{name}.md"
                    if document in evidence:
                        label = (
                            "Developer Reference"
                            if name == "reference"
                            else "Developer Concepts"
                        )
                        text = self._evidence_links(
                            self._source.read(build, document), latest, build, evidence
                        )
                        _page(folder / name / "index.md", label, text)
                        lines.append(f"- [{label}]({name}/)")
        if (
            lane == "dev"
            and data_root is not None
            and build
            and "agent/developer-data.json" in evidence
        ):
            developer = json.loads(
                self._source.read(build, "agent/developer-data.json")
            )
            bundle = json.loads(self._source.read(build, "agent/manifest.json"))
            if (
                developer.get("source_sha") != bundle.get("source_sha")
                or len(developer["topics"]) != bundle.get("topics")
                or len(developer["tests"]) != bundle.get("declared_tests")
            ):
                raise ValueError("Developer bundle identity differs")
            baseline, _ = published_baseline(
                evidence,
                lambda path: self._source.read(build, path),
                developer["source_sha"],
            )
            if baseline["status"] == "available":
                developer["accepted_baseline"] = {
                    **baseline,
                    "manifest_link": self._link(build, baseline["manifest"]),
                    "verification_link": self._link(build, baseline["verification"]),
                }
                if "agent/evidence/index.json" in evidence:
                    published = json.loads(
                        self._source.read(build, "agent/evidence/index.json")
                    )
                    if all(
                        published.get(key) == value for key, value in baseline.items()
                    ):
                        developer["accepted_baseline"]["index_link"] = self._link(
                            build, "agent/evidence/index.json"
                        )
            write_developer_data(data_root, lane, developer, head=head, build=build)
            lines[2:2] = [
                "[Developer workflow](developer/) — change, review and debug the library.",
                "",
            ]
        if latest is None:
            lines.extend(["[Development history](history/)", ""])
        self._history_lane(lane, history, steps, head, build, source_files, evidence)
        lines.extend(["", "## Project documentation", ""])
        if head:
            for name in ("requirements", "architecture", "design-impact", "plan"):
                revision = (
                    self._source.revision("refs/remotes/origin/dev")
                    if name == "plan"
                    else head
                )
                if not revision:
                    continue
                files = set(self._source.files(revision))
                path = _project_document(name, files)
                if path is None:
                    continue
                title = name.replace("-", " ").title()
                if name == "plan":
                    # Retain the public navigation without publishing working notes.
                    text = (
                        "The development plan is a live, non-normative work record. "
                        "It coordinates work order; it is not an accepted contract.\n\n"
                        f"[Open current development plan]({self._link(revision, path)})"
                    )
                    title = "Development plan"
                else:
                    text = self._source.read(revision, path)
                    if path.startswith("docs/dhf/"):
                        text = self._project_document_links(text, revision, path, files)
                        text = (
                            f"[Controlled source]({self._link(revision, path)})\n\n"
                            + text
                        )
                _page(folder / "guide" / name / "index.md", title, text)
                lines.append(f"- [{title}](guide/{name}/)")
        _page(
            folder / "_index.md",
            "Stable" if lane == "main" else "Development",
            "\n".join(lines),
        )

    def _history_lane(
        self,
        lane: str,
        folder: Path,
        steps: list[str],
        head: str | None,
        build: str | None,
        source_files: set[str],
        evidence: set[str],
    ) -> None:
        """Render the independent history overview and exact step pages."""
        lines = [
            "[Return to current documentation](../)",
            "",
            f"Lane: **{'Stable' if lane == 'main' else 'Development'}**",
            "",
            f"Evidence revision: `{build or 'Unavailable'}`",
            "",
            "| Step | Scope | Qualification | Passed | Failed/errors | Skipped |",
            "| --- | --- | --- | ---: | ---: | ---: |",
        ]
        parked = {step for step in PARKED_STEPS if steps and step <= steps[-1]}
        for step in sorted(set(steps) | parked, reverse=True):
            if step not in steps:
                lines.append(f"| {step} | — | Parked (not accepted) | — | — | — |")
                continue
            result = self._step(
                step, head, build, source_files, evidence, folder, section=""
            )
            lines.append(f"| [{step}]({step}/) | {result} |")
        if not steps:
            lines.extend(["", "No development steps have been published."])
        _page(folder / "_index.md", "Development history", "\n".join(lines))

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
        section: str = "steps",
    ) -> str:
        step_folder = folder / section / step
        manifest_path = f"{step}/manifest.json"
        lines: list[str] = ["[History overview](../)", ""] if not section else []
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
                walkthroughs = _modeling_pages(step_folder, data)
                if walkthroughs:
                    lines.append("- [Modeling Guide](modeling-guide/)")
                if not candidate and self._authoring_page(step_folder, step, source):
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
                        text = self._evidence_links(text, step, build, evidence)
                    _page(
                        step_folder / name / "index.md",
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
        _page(
            step_folder / "_index.md",
            step,
            "\n".join(lines),
            exclude_sidebar=not section,
        )
        totals = " | ".join(str(value) for value in counts) if manifest else "— | — | —"
        if not section:
            scope = self._history_scope(step, source, files, prefix)
            return f"{_cell(scope)} | {status} | {totals}"
        return f"{status} | {totals}"

    def _history_scope(
        self, step: str, source: str | None, files: set[str], prefix: str
    ) -> str:
        """Use only the selected source's own milestone heading."""
        if source:
            pattern = rf"^#+\s+step\s*{int(step[4:]):04d}\s*[-–—:]\s*(.+)$"
            for name in ("README.md", "design-log.md"):
                path = prefix + name
                if path in files:
                    heading = re.search(
                        pattern, self._source.read(source, path), re.I | re.M
                    )
                    if heading:
                        return heading.group(1).strip()
        return "—"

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
                            self._case_evidence_links(case, step, build, evidence)
                    for case in observed.get("diagnostic_cases", []):
                        self._case_evidence_links(case, step, build, evidence)
                    data["verification"] = observed
        for op in data["operations"]:
            links = {}
            for name, relative in op["evidence"].items():
                target = f"{step}/{relative.removeprefix('../')}"
                if target in evidence:
                    links[name] = self._link(build, target)
            op["evidence"] = links
            for example in op["examples"]:
                filename = example.get("file", "")
                if not re.fullmatch(r"examples/[a-zA-Z0-9_/-]+/model\.py", filename):
                    continue
                prefix = f"{step}/{filename.removesuffix('model.py')}"
                artifacts = {}
                for name, label in (
                    ("model.sc", "Native model"),
                    ("verification.json", "Geometry verification"),
                    ("restored.sc", "Reopened and restored model"),
                    ("reopen-session.json", "Saved-edit trace"),
                ):
                    target = prefix + name
                    if target in evidence:
                        artifacts[label] = self._link(build, target)
                example["artifacts"] = artifacts
                raw = self._repo.replace(
                    "https://github.com/", "https://raw.githubusercontent.com/"
                ).removesuffix("/blob")
                if prefix + "preview.png" in evidence:
                    target = quote(prefix + "preview.png", safe="/")
                    example["preview"] = f"{raw}/{build}/{target}"
                variants = ("preview-medium.png", "preview-small.png")
                if filename == "examples/configured_body/model.py" and all(
                    prefix + name in evidence for name in variants
                ):
                    example["variant_previews"] = [
                        f"{raw}/{build}/{quote(prefix + name, safe='/')}"
                        for name in variants
                    ]
        return data

    def _case_evidence_links(
        self, case: dict[str, Any], step: str, build: str, evidence: set[str]
    ) -> None:
        report = f"{step}/{case.get('report', '')}"
        if report in evidence:
            case["report_link"] = self._link(build, report)
        for artifact in case.get("artifacts", []):
            path = f"{step}/{artifact['path']}"
            if path in evidence:
                artifact["link"] = self._link(build, path)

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
        path = archive_index_path(files)
        if path is None:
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

    def _project_document_links(
        self, text: str, revision: str, path: str, files: set[str]
    ) -> str:
        """Resolve existing repository-relative links at the exact source revision."""

        def link(match: re.Match[str]) -> str:
            target, anchor = match.group(1), match.group(2) or ""
            if ":" in target or target.startswith("/"):
                return match.group(0)
            resolved = posixpath.normpath(
                posixpath.join(posixpath.dirname(path), target)
            )
            if resolved not in files:
                return match.group(0)
            return f"]({self._link(revision, resolved)}{anchor})"

        return re.sub(r"\]\(([^)#\s]+)(#[^)]*)?\)", link, text)

    def _evidence_links(
        self, text: str, step: str, build: str, evidence: set[str]
    ) -> str:
        """Resolve generated example links against this exact build inventory."""
        lines = []
        fence: str | None = None
        for line in text.splitlines(keepends=True):
            content = line.rstrip("\r\n")
            ending = line[len(content) :]
            mark = re.fullmatch(r" {0,3}(`{3,}|~{3,})(.*)", content)
            if mark:
                token, suffix = mark.groups()
                if fence is None:
                    fence = token
                elif (
                    token[0] == fence[0]
                    and len(token) >= len(fence)
                    and not suffix.strip()
                ):
                    fence = None
                lines.append(line)
                continue
            match = (
                re.fullmatch(r"\[([^\]\n]+)\]\(\.\./examples/([^\s)]+)\)", content)
                if fence is None
                else None
            )
            if match is None:
                lines.append(line)
                continue
            label, target = match.groups()
            path = f"{step}/examples/{target}"
            if (
                re.fullmatch(r"[A-Za-z0-9_./-]+", target)
                and all(part not in ("", ".", "..") for part in target.split("/"))
                and path in evidence
            ):
                lines.append(f"[{label}]({self._link(build, path)}){ending}")
            else:
                lines.append(f"{label} — evidence unavailable.{ending}")
        return "".join(lines)

    def _link(self, revision: str, path: str) -> str:
        return f"{self._repo}/{revision}/{quote(path, safe='/')}"


def _project_document(name: str, files: set[str]) -> str | None:
    """Find a controlled source or the explicit non-normative plan entry."""
    modern = {
        "requirements": "docs/dhf/requirements/README.md",
        "architecture": "docs/dhf/architecture/README.md",
        "design-impact": "docs/dhf/risks/design-impact.md",
        "plan": "docs/notes/plan.md",
    }[name]
    legacy = f"docs/{name}.md"
    if modern in files and legacy in files:
        raise ValueError(f"Mixed DHF and legacy project document: {name}")
    if modern in files:
        return modern
    return legacy if legacy in files else None


def _source_prefix(step: str, files: set[str]) -> str:
    """Map logical step IDs to legacy subdirectories or root source files."""
    prefix = f"{step}/"
    return prefix if any(path.startswith(prefix) for path in files) else ""


def _modeling_pages(
    folder: Path, data: dict[str, Any], *, native_specifications: bool = False
) -> bool:
    data = _modeling_presentation(data)
    walkthroughs = False
    if data.get("specifications"):
        _specification_pages(folder, data, native=native_specifications)
        walkthroughs = _modeling_guide(folder, data, native=native_specifications)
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
    return walkthroughs


def _reader_routes(
    *, walkthroughs: bool, authoring: bool, specifications: bool
) -> list[str]:
    """Route readers by intent, not the directory layout of the sources."""
    routes = [
        ("cheatsheet/", "Find an operation", "Browse the compact syntax and examples."),
        ("api/", "Look up a signature", "Exact parameters, types, defaults and usage."),
    ]
    if walkthroughs:
        routes.insert(
            0,
            (
                "modeling-guide/",
                "Learn by example",
                "Start with a practical modeling task.",
            ),
        )
    if specifications:
        routes.extend(
            [
                (
                    "specifications/",
                    "Understand expected behavior",
                    "Read the modeling contracts and their limitations.",
                ),
                (
                    "specifications/verification-matrix/",
                    "Inspect verification",
                    "Find observed test outcomes and trace their source.",
                ),
            ]
        )
    if authoring:
        routes.append(
            (
                "model-authoring/",
                "Write reliable models",
                "Read the modeling rules for this published revision.",
            )
        )
    lines = ["## What do you want to do?", "", "{{< forge-routes >}}", ""]
    for route in routes:
        args = " ".join(json.dumps(value, ensure_ascii=False) for value in route)
        lines.extend([f"{{{{< forge-route {args} >}}}}", ""])
    lines.extend(["{{< /forge-routes >}}", ""])
    return lines


def _modeling_guide(
    folder: Path, data: dict[str, Any], *, native: bool = False
) -> bool:
    """Index authored walkthroughs from the same revision, never invent a tutorial."""
    operations = {op["id"]: op for op in data["operations"]}
    cards = []
    for family in data["specifications"]["families"]:
        guide = family.get("guide", {})
        primary = operations.get(guide.get("example_api"))
        if (
            primary is None
            or not primary["examples"]
            or not guide.get("example_title")
            or not guide.get("overview")
        ):
            continue
        if native:
            (folder / "modeling-guide/index.md").unlink(missing_ok=True)
            return True
        target = f"../specifications/{family['key']}/"
        overview = " ".join(guide["overview"].split())
        args = " ".join(
            json.dumps(value, ensure_ascii=False)
            for value in (target, guide["example_title"], overview)
        )
        cards.extend([f"{{{{< forge-route {args} >}}}}", ""])
    if not cards:
        if native:
            (folder / "modeling-guide/index.md").unlink(missing_ok=True)
        return False
    lines = [
        "Choose a task to see the model, runnable Python and expected result.",
        "The walkthroughs use the same examples and contracts as the API reference.",
        "",
        f"Snapshot: **{_cell(data['step'])}** · "
        f"Qualification: **{_cell(data.get('qualification', 'unavailable'))}**",
        "",
        "{{< forge-routes >}}",
        "",
        *cards,
        "{{< /forge-routes >}}",
        "",
        "More operations are available in the [Cheatsheet](../cheatsheet/) "
        "and [API Reference](../api/). "
        "Browse [all specifications](../specifications/) for the full contracts.",
    ]
    _page(folder / "modeling-guide/index.md", "Modeling Guide", "\n".join(lines))
    return True


def _specification_pages(
    folder: Path, data: dict[str, Any], *, native: bool = False
) -> None:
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
        lines = _family_reading_view(
            data,
            family,
            selected,
            selected_geometry,
            clauses,
            backends,
            verifications,
            api_path,
        )
        for item in verifications:
            family_links.setdefault(item["id"], []).append((key, family["title"]))
        _page(
            root / key / "index.md",
            family["title"],
            "\n".join(lines),
            exclude_sidebar=native,
            exclude_search=native,
        )
    for key, children in navigation.items():
        if native:
            # Current section routes belong to the native Hugo adapter.
            (root / key / "_index.md").unlink(missing_ok=True)
            continue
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
        _page(
            root / key / "_index.md",
            title,
            "\n".join(lines),
            exclude_sidebar=native,
            exclude_search=native,
        )
    if native:
        (root / "verification-matrix/index.md").unlink(missing_ok=True)
    else:
        _verification_matrix(root, data, family_links)


def _family_reading_view(
    data: dict[str, Any],
    family: dict[str, Any],
    selected: list[dict[str, Any]],
    selected_geometry: list[dict[str, Any]],
    clauses: list[dict[str, Any]],
    backends: list[dict[str, Any]],
    verifications: list[dict[str, Any]],
    api_path: str,
) -> list[str]:
    """Start with a modeling task; keep the controlled records one click away."""
    observed = data.get("verification")
    guide = family.get("guide", {})
    primary = next(
        (op for op in selected if op["id"] == guide.get("example_api")),
        selected[0] if selected else None,
    )
    overview = guide.get("overview")
    if overview is None and primary is not None:
        overview = primary.get("summary", primary["description"])
    lines = [_cell(overview), ""] if overview else []
    if data.get("qualification"):
        lines.extend(
            [
                f"Snapshot **{_cell(data['step'])}** · {_cell(data['qualification'])}",
                "",
            ]
        )
    links = []
    if (
        guide.get("example_title")
        and guide.get("overview")
        and primary is not None
        and primary["id"] == guide.get("example_api")
        and primary["examples"]
    ):
        parent = "../" * (len(family["key"].split("/")) + 1)
        links.append(f"[Modeling Guide]({parent}modeling-guide/)")
    if selected or selected_geometry:
        links.append(f"[API reference]({api_path})")
    links.extend(
        [
            "[Expected behavior](#expected-behavior)",
            "[Verification evidence](#verification-evidence)",
        ]
    )
    lines.extend([" · ".join(links), ""])
    if primary is not None and primary["examples"]:
        example = primary["examples"][0]
        lines.extend(
            [
                f"## {_cell(guide.get('example_title', example['name']))}",
                "",
            ]
        )
        if guide.get("example_intro"):
            lines.extend([_cell(guide["example_intro"]), ""])
        code = _code(example["code"], "python")
        diagram = _box_configuration_diagram(example)
        if diagram:
            lines.extend([diagram, "", code, "", "{{< /forge-size-example >}}", ""])
        else:
            lines.extend([code, ""])
        if guide.get("example_result"):
            lines.extend([_cell(guide["example_result"]), ""])
        if example.get("artifacts"):
            lines.extend(
                [
                    " · ".join(
                        f"[{_cell(label)}]({url})"
                        for label, url in example["artifacts"].items()
                    ),
                    "",
                ]
            )
        if variants := example.get("variant_previews"):
            if len(variants) == 2:
                args = " ".join(json.dumps(url) for url in variants)
                lines.extend(
                    [
                        f"{{{{< forge-variant-previews {args} >}}}}",
                        "",
                    ]
                )
        elif example.get("preview"):
            url = example["preview"]
            lines.extend([f"![Native model preview]({url})", ""])
    lines.extend(
        [
            "## Expected behavior",
            "",
            "| Behavior | What Forge must do |",
            "| --- | --- |",
        ]
    )
    for clause in clauses:
        title = _spec_title(clause)
        anchor = clause["id"].lower()
        label = f'{{{{< forge-anchor "{anchor}" {json.dumps(title, ensure_ascii=False)} >}}}}'
        lines.append(f"| {label} | {_cell(clause['statement'])} |")
    lines.append("")
    if selected or selected_geometry:
        lines.extend(
            [
                '{{< forge-details "API definition — signatures, parameters and examples" >}}',
                "",
                f"[Standalone API Reference]({api_path})",
                "",
                render_reference(
                    {**data, "operations": selected},
                    geometry_path=api_path + "geometry/",
                    section_heading="API definition",
                    selected_geometry=selected_geometry,
                ),
                "",
                "{{< /forge-details >}}",
                "",
            ]
        )
    spec_ids = {item["id"] for item in clauses}
    if backends:
        lines.extend(
            [
                '{{< forge-details "Backend specification — how the contract is realized" >}}',
                "",
            ]
        )
        for item in backends:
            title = f"{_cell(item['backend'])} · {_spec_title(item)}"
            anchor = item["id"].lower()
            # RenderString strips nested raw HTML when unsafe HTML is disabled.
            # A Markdown heading retains the exact fragment inside the disclosure.
            lines.extend(
                [
                    f"#### {title} {{#{anchor}}}",
                    "",
                    _cell(item["statement"]),
                    "",
                    "Realizes: " + _spec_refs(item["realizes"], spec_ids),
                    "",
                ]
            )
        lines.extend(["{{< /forge-details >}}", ""])
    lines.extend(
        [
            "## Verification evidence",
            "",
            f"**{len(verifications)} verification obligations** · "
            f"{len(clauses)} functional specifications · "
            f"{len(backends)} backend specifications",
            "",
            f"Snapshot: **{_cell(data['step'])}** · "
            f"Qualification: **{_cell(data.get('qualification', 'unavailable'))}**",
            "",
            f"Qualified source: `{_cell(data.get('source_sha', 'Unavailable'))}`",
            "",
            "Expand a check to see its acceptance criteria, test implementation "
            "and observed cases. A declared test is not evidence that it passed "
            "or that its assertions are sufficient.",
            "",
        ]
    )
    if data.get("verification_warning"):
        lines.extend([_cell(data["verification_warning"]), ""])
    if observed is not None:
        if observed["exploratory"] or not observed["source_clean"]:
            lines.extend(
                ["**Diagnostic evidence only** (focused or dirty source).", ""]
            )
        if runtime := observed.get("runtime"):
            lines.extend([f"Native runtime: {_cell(runtime['cli_version'])}.", ""])
    matrix_path = "../" * len(family["key"].split("/")) + "verification-matrix/"
    lines.extend([f"[Full verification matrix]({matrix_path})", ""])
    local_ids = spec_ids | {item["id"] for item in backends}
    for item in verifications:
        identifier = item["id"]
        title = _spec_title(item)
        outcome = _verification_summary(identifier, observed)
        state = _verification_state(outcome)
        owner = _owner_title(item["owner"])
        header = " ".join(
            json.dumps(value, ensure_ascii=False)
            for value in (identifier.lower(), title, owner, state, outcome)
        )
        lines.extend(
            [
                f"{{{{< forge-record {header} >}}}}",
                "",
                _cell(item["method"]),
                "",
                "**Acceptance criteria**",
                "",
                *[f"- {_cell(criterion)}" for criterion in item["criteria"]],
                "",
                f"Verification ID: `{identifier}`",
                "",
                "Verifies: " + _spec_refs(item["verifies"], local_ids),
                "",
                f"Owner: {_cell(item['owner'])}",
                "",
                *_verification_cases(identifier, observed),
                "{{< /forge-record >}}",
                "",
            ]
        )
    if not verifications:
        lines.append("No verification specification available.")
    lines.extend(
        [
            '{{< forge-details "Controlled specification references" >}}',
            "",
            "| Identity | Contract | Refines / realizes |",
            "| --- | --- | --- |",
        ]
    )
    for item in [*clauses, *backends]:
        identifier = item["id"]
        refs = item.get("refines", item.get("realizes", []))
        lines.append(
            f"| [`{identifier}`](#{identifier.lower()}) | {_spec_title(item)} | "
            f"{_spec_refs(refs, local_ids) or '—'} |"
        )
    lines.extend(["", "{{< /forge-details >}}", ""])
    return lines


def _box_configuration_diagram(example: dict[str, Any]) -> str | None:
    """Draw only the bounded one-box, two-row size example from declared IR."""
    expected = example.get("expected", {})
    objects = expected.get("objects", [])
    config = expected.get("configuration", {})
    if len(objects) != 1 or len(config.get("columns", [])) != 1:
        return None
    geometry = objects[0].get("geometry", {})
    length = geometry.get("length")
    if geometry.get("type") != "box" or not isinstance(length, dict):
        return None
    if length.get("type") != "parameter" or length.get("unit") != "mm":
        return None
    if config["columns"] != ["parameter:" + str(length.get("name", ""))] or config.get(
        "drives"
    ):
        return None
    rows = config.get("rows", {})
    if not isinstance(rows, dict) or len(rows) != 2:
        return None
    if any(
        not re.fullmatch(r"[A-Za-z0-9 _-]+", name)
        or not isinstance(values, list)
        or len(values) != 1
        for name, values in rows.items()
    ):
        return None
    width, height = geometry.get("width"), geometry.get("height")
    lengths = [values[0] for values in rows.values()]
    dimensions = [*lengths, width, height]
    if any(
        type(value) not in (int, float) or not 0 < value < 1000000
        for value in dimensions
    ):
        return None
    scale = min(216 / max(lengths), 48 / width)
    args = []
    for (name, _), value in zip(rows.items(), lengths, strict=True):
        args.extend(
            [
                json.dumps(name),
                json.dumps(
                    f"{value:g} × {width:g} × {height:g} mm", ensure_ascii=False
                ),
                f"{value * scale:.3f}",
            ]
        )
    args.append(f"{width * scale:.3f}")
    return "{{< forge-size-example " + " ".join(args) + " >}}"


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


def _verification_state(summary: str) -> str:
    """Style observed outcomes without converting partial or missing evidence to pass."""
    if re.fullmatch(r"[0-9]+ passed", summary):
        return "ok"
    if "failed" in summary or "error" in summary:
        return "failed"
    if summary in {"Mapping unavailable", "Unmapped"}:
        return "unknown"
    return "pending"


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


def _page(
    path: Path,
    title: str,
    body: str,
    *,
    exclude_sidebar: bool = False,
    exclude_search: bool = False,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    sidebar = "sidebar:\n  exclude: true\n" if exclude_sidebar else ""
    search = "excludeSearch: true\n" if exclude_search else ""
    path.write_text(
        f"---\ntitle: {json.dumps(title)}\n{sidebar}{search}---\n\n{body}\n",
        encoding="utf-8",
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
