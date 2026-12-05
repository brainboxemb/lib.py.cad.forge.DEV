# Change 0116 — Basic2D shared fixture consumption (T04)

Tracking: #374. Approved program direction 2026-12-04; independent
test-only maintenance slice. Baseline dev S85 84b660a9d8fe6f9395efd8960895653f5ddeac47.
No modeling milestone or change to accepted snapshots.

## Motivation and design impact

The S85 collect-only probe (#378, run 47342998621) collected 409 native
nodes in 84 modules, with 55 modules carrying syntactic cross-test import
candidates. `test_basic_2d_native.py` imports private `_runtime` and
`_query` helpers from the unrelated parameter test module. Existing
`native_case` and `native_query` fixtures in root conftest provide the
same workspace and protocol operations. Consume those fixtures explicitly;
do not add a new helper, modify the provider, or introduce a new schema.

This reduces accidental coupling (REQ-004/023/024) without changing the
CAD API, runtime, native lifecycle, expectations, test ownership or evidence
format. Full owner migration and Forge lifecycle cleanup are separate
packages; the file remains explicitly legacy-pending. #380's forge_session
candidate is independent and not required for this slice.

## Ordered work and acceptance

1. Preserve all five logical tests, eleven parameterized native nodes,
   decorators, model construction, commands, assertions, save/reopen,
   evidence paths and parameter IDs. Replace only helper imports/calls and
   add fixture arguments. Do not edit the shared conftest or other test modules.
2. Compare candidate source against baseline after normalizing the two
   helper names and added arguments. Verify no remaining cross-test import
   in this module.
3. Run focused static and native Basic2D collection qualification; check all
   eleven original nodes pass. Record scope, source SHA, CI run and result.
4. Stage for a compatible modeling milestone; exclude branch-local build.yml,
   rerun full combined qualification. Do not merge directly onto archived S85.
   Modeling continues independently; this optional slice must not block S86.

No reduction of existing tests or unique assertions. No default CI change.

## Observed candidate evidence

Renumbered from 0114 after the parallel S86 modeling PR #383 allocated
that number. The software change is unchanged.

- First focused run 47345377498: static gates passed; native collection
  failed closed before executing tests because S85's imported-constants
  module was missing from model-collections.yml (independent #384).
- Full primary exploratory run [47345707992](https://github.com/brainboxemb/lib.py.cad.forge.DEV/actions/runs/47345707992)
  at f4055602d2e56d57c41c5c012cac3794f1624854: static passed, all 392
  primary native nodes passed (17 deselected by existing scope), including
  all eleven Basic2D cases; composition evidence passed. Backend 140.6 s,
  qualify-read-only job 188 s. All 25 assertion-leading lines preserved.
- The final documentation-only rename does not change the qualified test
  blob. Combined new-milestone qualification is still mandatory.
