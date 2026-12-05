# Change 0112 — T01 opt-in test collection inventory

Status: implementation slice under maintainer-approved incremental program #374 (2026-12-04). Baseline dev `8784f0732bd67bbdb45194e10aba75b0543337ee` (S85 modeling accepted; documentation-only follow-up). No modeling step, public API, IR, runtime, qualification selection or existing test changes.

## Design impact

REQ-004/023/024: reuse pytest's actual collection mechanism rather than infer executable nodes from AST. Existing test_layout review inventory remains the source of owner/scope and source function contracts. Existing model-selection and JUnit reports remain the sources of native qualification and results. The diagnostic inventory is not qualification or semantic test coverage. T02 architecture/metadata decisions remain separate.

## Ordered implementation

1. Add an explicitly loaded pytest plugin in forge_dev_tools, with one optional --inventory-output argument that requires --collect-only. Record final selected node IDs and pytest fixture closure (including autouse and parameter pseudo-fixtures), parameter names, module source paths and static imports. Mark cross-test import candidates, not verified dependencies. Include Git revision and dirty state if available. No output after unsuccessful collection; do not overwrite existing evidence.
2. Test the plugin with a tiny real pytest subprocess fixture: exact parametrized node IDs, no test execution or fixture startup, filtered collection, misuse, stale report refusal, failure and Git provenance. Run cheap lint/format/types/tooling checks on draft PR. No new dependency and no change to default CI path.
3. Use the plugin for actual source/native collection when a full installed checkout is available, one scope per invocation. Compare selected native IDs to existing model-selection.json and review differences; compare observed source JUnit counts only for exact same source/selection. Record fixture/import findings in #374. Do not equate imported names with behavior verification or absence with no test.
4. Independently qualify the candidate; incorporate the code/docs into a compatible new modeling step before its final acceptance, not into frozen S85. Do not merge this software-changing PR directly onto dev while an accepted tag has the same step number. Change 0112 replaces the original candidate number 0109 (independently used by #379); coordinate numbering with modeling; branch-local build request must not be copied over the modeling branch's build request.

## Example diagnostic invocation

From the repository root with Forge and its tooling installed, run a fresh output path per layer:

~~~bash
python -m pip install . ./tools
mkdir -p build/inventory
export FORGE_STEP="$PWD"
export FORGE_EVIDENCE="$PWD/build/inventory"
python -m pytest -p forge_dev_tools.test_collection --collect-only \
  --rootdir=. --inventory-output=build/inventory/unit.json tests/unit
python -m pytest -p forge_dev_tools.test_collection --collect-only \
  --rootdir=. --inventory-output=build/inventory/native.json \
  tests/native_legacy tests/integration/backend/solidcraft \
  tests/integration/forge tests/integration/extended tests/integration/retired
~~~

These commands do not execute fixtures; pytest collection still imports modules. Use the existing runner environment where tests require additional variables. Do not combine source and native suites or tooling in one invocation when their environments or node names differ. Do not set exploratory selection variables unless a selected collection is intended. Report kind is selected_collection, not all tests; pytest args show the requested selection. A dirty checkout is not exact-commit evidence. For static module imports, dynamically imported modules and indirect helper calls are not resolved. A fixture closure name does not assert the fixture setup ran. Parametrization names can also occur in closure.

## Acceptance

- Exact node IDs and parameter IDs retained; no test/fixture setup executes.
- No silent success for failed collection or stale output. No automatic selection or execution changes.
- Existing tests, source review, qualification and runtime contracts unchanged.
- Actual repository collection and comparisons still require a suitable installed checkout; synthetic pilot alone does not establish full repository fixture baseline.

## Observed candidate evidence, 2026-12-04

- Six synthetic pytest subprocess tests passed locally. Initial static run 47342388788 failed one missing type annotation; corrected. Static run [47342626660](https://github.com/brainboxemb/lib.py.cad.forge.DEV/actions/runs/47342626660), exact code head `631002b4ab4850ce1ae48d6772e51058d2f5c571`, passed lint, format, mypy (205 files), architecture, tooling (161 passed/9 skipped), API/composition and test contracts; 30.0 s focused manifest.
- Real collect-only probe [#378 / 47342998621](https://github.com/brainboxemb/lib.py.cad.forge.DEV/actions/runs/47342998621) passed (30.7 s focused manifest). The temporary diagnostic PR was closed without merging. Source test corpus is unchanged from accepted S85 `f3fcb496ff881cf2185fbb9c4841eda9e0feca28`; expected native selection from build `dbf60613f0931ad05d41e52fb78fc1f47410340a`. Exact equality for all 409 collected native node IDs, including 392 primary, 3 extended and 14 retired. Source-layer collection counts match accepted JUnit: 1087 unit, 54 source integration, 3 static, 1 docs (count equality, not identity proof for those source layers). No native setup or CAD execution in the collection subprocesses.
- 55 of 84 native modules have syntactic cross-test import candidates, mostly legacy imports from test_parameters_native of _runtime, _query and _table; zero of 85 unit or 6 source modules flagged. Native fixture closure: runtime_batch 408, legacy_native_runtime 375, native_case 32, native_query 26, native_session 8. This describes collection, not actual fixture execution. One native node lacks runtime_batch in its static closure; investigate before asserting it bypasses batching. Dynamic fixture requests may not appear in closure.
- Static candidate and real collection probe are qualified; final combined modeling-head qualification and integration remain pending. No new required CI action or default test selection.
