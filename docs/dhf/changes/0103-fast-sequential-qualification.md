# Change 0103 — Fast, reliable sequential qualification

Maintainer approved on 2026-12-03: deliver S79 and S80 independently first;
then repair CI before continuing with S81. One active modeling step at a time.
Consumer catalog validation, extended models and Pages must not become
prerequisites of the next Forge implementation.

## Baseline and cause

S79 full PR 47209822821: runner about 213 s, native 145.7 s (two workers).
S79 permanent 47213496861: runner 201.19 s. S80 draft 47209944070:
runner about 441 s, 392 native tests serial, 280.7 s native.
S78 historical API contract test alone took 80.252 s. Every ordinary
architecture check repeats every frozen snapshot's API contract.
Source-only documentation errors are discovered after native tests.
Draft collection selection escalates to complete serial regression when
multiple snapshots are stacked or shared IR/backend code changes.
A stale branch-local focused override can also block a complete ready PR.

## Bounded changes (shared tooling, no snapshot changes)

- Run source-only documentation generation first, before native preparation.
  A docs-only focused request must be usable without CAD/runtime evidence.
  It is exploratory, not full evidence qualification. Support a separate
  source-only snapshot contract test for future steps. Keep final docs
  regeneration and every existing evidence assertion in complete gates.
- Validate the selected snapshot's API contract in ordinary single-step
  qualification. Shared tooling changes or unknown Git provenance require
  historical contract checks; all-step regression retains all snapshots.
- Explicit draft targeted feedback: existing requested collections plus core,
  primary smoke and known dependent collections, with broad/unproven risk
  reported as requiring full primary qualification. Preserve conservative
  manual focused behavior. Never publish or accept draft evidence.
  Ready PR and permanent gates ignore exploratory overrides and use the exact
  declared complete primary inventory with existing parallel workers.
- Report actual selected scope, escalation, docs scope and measured timings.
  Retain all native tests, geometry tolerances, complete acceptance evidence,
  source identity and independent extended/publication checks.
- No production/consumer changes; do not merge S81 or start S82 here.

## Acceptance

Test source-only failure before runtime, docs-only success without native
evidence, final docs evidence validation, conservative versus targeted
selection, stale draft override isolation, contract scope and complete native
inventory. Measure source-only docs and complete S80 primary wall times.
Performance targets are observations to verify, not gates to weaken.
No automatic merge service or branch-protection change.

## Measured tuning on accepted S80

Permanent S80 run 47214830642 published 392 passing native tests, 214.11 s
runner and 147.52 s native backend. Its old S74 weights estimated nearly equal
workers (95.434/95.420 s), but the observed workers took 121.92/145.56 s.
Refresh active weights from the published S80 JUnit (23c95c200cc9aa2cbc7f2e0aa8de4a7b65fe9e34),
73 observed modules, keeping historical-only weights. Evaluate three native
workers with the same exact inventory and combined evidence checks; retain
the existing 1–4 worker override and do not claim a speedup until measured.
Also run clean-install API examples in three independent subprocess workers,
retaining separate temporary directories, exact IR comparisons and deterministic
artifact/console order. No CAD test or example is removed. Source-only docs
proof 47215387825: 1.3 s runner, no runtime preparation.

Draft live proof 47215783323 passed all selected checks. Explicit Loft feedback
selected core/loft/primary-smoke despite unproven isolation; 78 native tests
passed, 319 deselected (including retired/extended inventory). Native duration
75.0 s versus 280.7 s in the previous serial draft S80 run. Shared-tooling
history checks deliberately retained (85.7 s) on this CI branch. Total draft
232.3 s; ordinary isolated feature development will not repeat the corpus.
The final complete primary gate remains mandatory.

Complete ready run 47216759765 passed all 392 native tests with three workers,
full historical tooling regression, API examples and final evidence docs.
Runner 200.7 s; native 137.0 s; API examples 11.8 s (prior S80 draft 25.4 s).
Worker times 127–135 s; actual gains are modest for full native execution and
not controlled A/B. The shared-tooling history regression is intentionally
retained in this repair. Final review also found the permanent checkout's
shallow history and local last-commit comparison could defeat trustworthy
scope selection. Fetch two commits on permanent runs, use the actual PR
merge parent or push event before/after SHA, and fail closed to historical
checks when provenance is unavailable. Requalify the final exact head.

## Follow-up — safe default draft feedback and setup overhead

Accepted CI #345 at fd5f66fe99554756985fa572330557371b1807b2. Final ready run
47217755412: 177.5 s runner, 121.0 s native, 10.5 s API examples; all 392
native nodes passed with identical inventory. Permanent publication pending
at this checkpoint. The next normal branch must not inherit the previous
branch's build.yml request or accidentally qualify every native model simply
because no new request was authored. For automatic draft PR mode only, treat
an absent request, or a request byte-identical to the verified PR base with
another branch owner, as no explicit request. Default to the configured active
snapshot's static, unit and source-only docs layers, fail-fast, exploratory.
If no such layer exists, require explicit selection. An edited malformed or
wrong-owner request must still fail closed; manual focus remains strict.
Ready PR and permanent qualification retain all existing gates. Log the
selection source. Also enable pip download/wheel caching in the existing
qualification composite using dependency manifests, not cached environments
or test evidence. Measure cold/warm runs; no claimed savings until observed.
No changes to frozen modeling snapshots, runtime identity or merge policy.

## Follow-up — historical API-contract performance (#347)

Accepted #346 at e7d02499abbec53a44d2cf2a137b344a59299396. Draft
47224567174 passed in 113.6 s (85.2 s architecture, 1043 unit tests,
no native runtime); ready 47224983621 passed in 170.0 s (117.4 s native,
392 exact primary nodes, 109 architecture tests, 1043 unit tests).
Cold pip cache was saved; ready run restored it. Not a controlled A/B speed
comparison. Permanent evidence for #346 is pending at this checkpoint.

First use this documentation-only branch with the inherited build.yml to
measure ordinary automatic draft selection with active-only API contract
scope. This is a representative CI selection probe on unchanged S80, not
qualification of new modeling code. No explicit override or snapshot change.

Then profile each historical snapshot separately, preserving all existing
contract assertions. Measure YAML loading, Griffe parsing and bindings.
Investigate safe LibYAML parsing and repeated category reads; require corpus
parity on pinned dependencies, safe fallback and negative input tests before
adoption. A local S80 Loft YAML microbenchmark on PyYAML 6.0.3 measured
1.4055 ms SafeLoader vs 0.1367 ms CSafeLoader per parse, identical values and
rejection of malformed/unsafe input. This is a candidate, not overall CI proof.
Keep primary native inventory and evidence requirements unchanged. Native
worker balancing is already close; measure contention before adding workers.
All modeling steps remain parked until CI feedback is usable.

Normal draft baseline 47225653027 (unchanged S80, docs-only branch diff):
21.9 s runner, about 36 s job including setup and artifact/cache save;
109 architecture tests in 4.8 s, 1043 unit tests in 3.7 s, no CAD runtime.
Historical contract scope was active, and the pip cache was cold. This
meets the proposed <45 s ordinary-draft goal for this representative probe.

The first implementation changes only the shared modeling-contract parser
from SafeLoader to CSafeLoader where available (safe fallback unchanged),
not cached data or validation logic. Keep individual historical snapshot
assertions with per-phase timings. Include a one-time corpus parity test in
the exploratory commit, measuring every distinct operation/category/
geometry/bindings/expected-IR YAML read across snapshots under both safe
loaders. After that proof passes, remove the expensive migration-only test,
retain targeted equivalence, fallback and negative tests, then measure the
actual accelerated complete gate. No native test or frozen snapshot changes.

Migration proof passed at 6cea89c6860fe5f10f6815eb7ab5c42821639044,
run 47226087097: all 80 snapshot contracts validated, 13,294 distinct YAML
files compared with identical parsed representations on pinned PyYAML.
SafeLoader 31.394 s, CSafeLoader 3.702 s (8.48x parser-only speedup).
195 architecture tests passed, including full parity, and 1043 unit tests.
Architecture 78.3 s including the one-time parity test; draft 105.0 s.
Retire only that duplicate migration benchmark from standard collection;
its exact executable source remains at the proof commit and the six targeted
parser cases remain mandatory. All 80 historical contract checks remain
mandatory on shared tooling changes. Next measure the exact final head
without the migration benchmark, and qualify complete native inventory.
Permanent #346 run 47225552847 passed: 166.9 s runner, 114.7 s native,
392 exact primary nodes, publication and independent dispatch succeeded.

## Follow-up — explicit CI check inventory

Maintainer approved on 2026-12-03: first make the actual CI checks, their
responsibilities and parallel lanes understandable, then optimize using
measured dependencies. Consumer issue #349 is explicitly parked for now.
Accepted #348 at f30542331a896148d38cfe09c1c84402ab0cae84. Final full ready
run 47227160989: 153.1 s runner, 36.6 s architecture, 103.0 s native,
392 exact primary nodes across three workers (101.3/100.4/94.8 s).
Permanent qualification pending at this checkpoint.

Keep one shared runner and existing selectable layers (static, unit,
integration, docs, backend) and publication gates. Separate the overloaded
architecture command into snapshot static/architecture tests, shared tooling
tests, active API bindings and historical API bindings. Give each independent
JUnit evidence and timings, retaining every previously selected test. Active
API checks and real architecture are cheap source prerequisites; historical
contract checks can overlap on continue-on-error, but still must pass before
acceptance. Preserve fail-fast and all-step scope. Keep the optional snapshot
source documentation test distinct. Explicitly record check dependencies and
parallel eligibility in manifest/CI summary, retaining the existing layer
status and check result fields for downstream readers. Document actual source
locations and responsibilities. Do not change native inventory, worker count,
modeling snapshots or consumer repos in this slice. Compare the full test
inventory against #348 and measure before any further scheduling changes.

### CI inventory (current implementation)

| Check | Source / responsibility | Gate | Prerequisites / execution |
| --- | --- | --- | --- |
| lint, format | Ruff on snapshot src/tests/examples and shared tools | static | foreground |
| api_preflight | docs_cli: source docs generation | docs | foreground, no native runtime |
| api_contract | Optional snapshot tests/integration/test_docs_contract.py | docs | api_preflight |
| dev_env, dev_install, versions | Isolated development Python and dependency evidence | setup | sequential dependency chain |
| types | mypy snapshot and tools | static | dev_install |
| architecture | Snapshot tests/static (imports, dependency rules, Stepdown Rule) | static | foreground, no CAD |
| tooling_tests | Shared tools/tests except API owner cases | static | foreground, no CAD |
| active_api_contract | tools/tests/test_api_contracts.py, active snapshot | static | foreground, no CAD |
| historical_api_contracts | Same test, other declared API owners in all scope | static | may overlap in continue-on-error; required final gate |
| composition_contract | Source composition inventory | static | foreground |
| unit | Snapshot tests/unit with coverage | unit | dev_install |
| clean_env, clean_install | Independently installed snapshot | setup | clean_env before clean_install |
| integration | Snapshot tests/integration excluding separately run docs checks | integration | dev_install, clean_install |
| api_examples | Contract example execution and expected IR | integration | clean_install |
| runtime_health | Pull pinned image and verify identity/version | setup | selected cheap source checks |
| backend | Native primary/extended inventory as selected | backend | dev_install, runtime_health; full primary uses 3 parallel workers |
| composition_evidence | Native composition proof | backend | runtime_health; follows backend |
| api_generate, api_validate | Generate observed evidence docs, validate | docs | source preflight; after backend if selected |
| publication | ci.yml: verify source SHA, complete gates, publish build branch | workflow | full permanent qualification |
| Pages, Extended | Independent workflows | workflow | successful permanent publication |

Static reports: static.xml (snapshot architecture), tooling.xml, api-active.xml,
api-historical.xml (only when other owners are selected). The existing static
layer remains the aggregate status of these checks; old manifests still render.
The report records each check's declared prerequisites and overlap eligibility,
not a claim that every eligible operation actually ran concurrently. The
underlying scheduler is unchanged. No new GitHub runner jobs or workers yet.

## Follow-up — historical contracts are maintenance, not a development gate

Maintainer direction 2026-12-04: development speed takes precedence over
revalidating frozen history. Keep three native workers. Replace the previous
change-path escalation policy: regular draft, ready PR, permanent qualification
and explicit focused work validate only the selected snapshot's API contract,
even when shared tooling changes. Explicit all-step regression retains each
selected owner's contract. Do not remove historical source or artifacts.

Retain the complete corpus test as an independent source-only maintenance
workflow, at most daily and manually callable, with its own JUnit evidence.
It must not gate development, publish build evidence, trigger Pages or start
SolidCraft. Reassess whether this maintenance is worth keeping after observing
actual failures. GitHub schedules only execute from the default branch (main);
the dev candidate's schedule is not active until separately promoted or installed
on main. No unapproved main promotion. This deliberately changes the old
historical acceptance policy; active contract checks and all native gates remain.

## Follow-up — eliminate redundant active API example invocations

#351 accepted at 24d5b525a100c0ec933fcb379c6c8835db3d4c6c. Its final
ready qualification 47287844889 passed with three workers and all 392
primary native nodes. Draft 47287597157 took 35.2 s, compared with 58.7 s
in the #350 shared-tooling draft; no historical gate was executed. Full
ready run took 206.3 s (141.4 s backend), demonstrating considerable
host variance, not a controlled comparison with the previous 127.7 s
permanent qualification. Daily historical maintenance is not yet scheduled
on the default branch.

The published active S80 modeling.json contains 112 operations, 179 example
references and only 126 distinct exact source strings (22 repeated groups,
53 duplicate invocations, no conflicting expected IR in the repeated groups).
Execute each distinct exact source once per qualification in a fresh isolated
clean-install process and temporary directory. Reuse its observed stdout only
within that invocation of contract_examples. Compare independently against
every original expected IR, including aliases with differing expectations;
any mismatch still fails. Retain all per-operation evidence paths and PASS
lines in original contract order. Log reference and process counts. No persistent
cache, fixture changes, snapshot changes, native test changes or worker changes.
Test duplicate references, conflicting expectations and exact-text distinction.
Measure full qualification and API example elapsed time; do not infer a 29.6%
wall-time improvement merely from the eliminated process count.

Native inventory audit: accepted #350 manifest 127.731 s total, backend
82.861 s, 392 nodes / 73 modules / 236.202 s aggregate test durations.
Tube family (32.184 s), Shell (20.079 s) and Hole composition (13.415 s)
account for 65.678 s aggregate, around 28%. Direct probe modules cost little
and some supply public composition proofs. Next prioritize actual expensive
overlap, retaining direct kernel geometry, unique helper placement, signed
extrusion, native edit and evidence contracts. Do not edit frozen S80 to
change its test scope; apply reviewed native test rationalization in a new
snapshot, not a silent shared override. #349 remains parked.

### Superseding execution design — a source build job

Maintainer direction 2026-12-04: do not launch Python repeatedly for the
API examples; follow the proven build-job pattern from the older Forge.
Inspection of canonical Forge dev modules/ci/src/cad_library_ci/batch.py
and runtime.py confirms a manifest with build/verify/preview records and
one Python runtime per batch (or engine interpreter). The SCPF builder
calls run_script in-process. Use the same principle, not the old CAD stack.

For this PR, supersede the per-source isolated subprocess design above.
Prepare a manifest of exact distinct source texts in the shared runner;
execute the manifest in one clean-install isolated Python interpreter per
selected snapshot, using the existing Forge model-loading API and a fresh
Forge instance / fresh model file directory for every source. Old snapshots
with the earlier path-based load_model API remain supported. Return ordered
observed IR; independently validate each original reference and publish its
own evidence file. No native CAD, cache, or state reuse between model
instances. A Python interpreter is shared, so this is for trusted repository
examples, not a security sandbox for arbitrary scripts. Existing integration
CLI tests remain mandatory (including isolated interpreter invocation and
structured errors). Explicitly test the worker's per-model lifecycle and
legacy path, process count, output inventory, conflicting expectations and
failure propagation. Validate all 179 S80 references in actual CI before
acceptance. Retain three native workers. Do not copy the old architecture
or change frozen snapshots.

## Follow-up — overlap independent clean-package preparation

#352 accepted d37d990b, ready 47290417122 and permanent 47290861453
passed with all 179 API references, 126 unique sources, one clean interpreter
(0.5 / 0.4 s) and 392 native nodes with three workers. Permanent runner
155.9 s, native 108.0 s; publication and independent dispatch succeeded.

The full runner still serializes two venv creations and two package installs.
Use the existing single overlap lane (idle since #351) to prepare the clean
venv alongside dev installation and install the clean package alongside
source tests. The clean install explicitly waits for dev installation: both
pip builds can write setuptools metadata in the same source tree. No two
installs against that tree run concurrently. Preserve independent clean and
development environments, dependency and CLI checks, fail-fast behavior,
all native prerequisites and publication gates. Only select clean preparation
when integration is selected. Report eligibility, dependency edges and elapsed
wall time; host variability precludes asserting a controlled overall gain.
No native worker count change or snapshot/test scope change in this slice.

## Follow-up — publish evidence without materializing historical worktrees

#353 accepted at 3b555a24, full ready run 47293094692 passed (159.8 s,
113.7 s backend, 392 exact nodes). The logs prove clean_env overlapped
with dev_install and clean_install with types; no concurrent pip writes
against the same source. Permanent run pending at this checkpoint.

The #352 permanent publication logs show about 9 s fetching evidence,
12 s materializing a complete historical worktree, and about 9 s for
replacement/commit/push. Avoid the checkout entirely. Fetch only the
current target commit (depth one), read its tree into a temporary index,
and stage only the selected evidence directories directly from build/.
Write a tree and create a commit whose parent is the exact observed
build-branch tip (or no parent at bootstrap). Preserve every other tree
entry and the full remote commit history. Never modify the source index,
source branch or historical evidence. Validate exact qualification scope,
source revision and successful gates before publishing. Check source and
target freshness again immediately before push; use an exact target lease
so a concurrent update cannot be overwritten. The lease is only a compare-
and-swap guard: the constructed commit always extends the observed tip.
Keep immutable evidence SHA output and independent workflow dispatches.
Exercise bootstrap, updates, deleted artifacts, unchanged publication,
stale source/target, validation failures and a shallow source checkout
against a local bare remote before accepting. A live timing is required
before claiming publication speedup. No native test or snapshot changes.

## Follow-up — test architecture by responsibility, with reviewable contracts

Maintainer approved on 2026-12-04: implement the responsibility-based test
architecture first, and define how individual tests are documented in code.
REQ-004/006/022/023/024 apply. Native describes execution, not ownership.
Backend integration calls the backend directly with typed IR or native
commands; no public frontend constructors or Forge engine. Forge integration
exercises the complete public modeling chain. Extended integration retains
complex consumer scenarios and exhaustive regression matrices. Unit tests
should prove one responsibility at the cheapest reliable layer.

First implement opt-in qualification schema 2 in shared tooling. Native roots
are tests/integration/backend/solidcraft, tests/integration/forge,
tests/integration/extended and tests/integration/retired. Separate source-only
integration collection from all native roots. Keep module names globally
unique, exact complete/disjoint inventories, composition proof IDs and three
workers. The legacy backend gate and backend.xml remain compatibility names
for evidence consumers; the actual scope is native integration. Frozen
snapshots continue using their existing schema/layout without changes. Do not
allocate a new step number on this infrastructure PR: #344 already owns a
pending S81 modeling proposal. Migrate tests in a separately reviewed new
snapshot, preserving all original nodes until their unique coverage is mapped.

Test code is the review source: module docstring explains responsibility;
each native test has a short contract docstring with Given/When/Then (setup,
action, independently observable expected outcome), not a restatement of
implementation. Optional Regression: references issue/feature; numeric
expectations must explain their independent derivation where nonobvious.
Use meaningful names and visibly separated arrange/act/assert. Parametrized
cases must have meaningful IDs when a raw value is insufficient. Shared
helpers must not hide assertions or duplicate modeling; backend helpers must
not cross frontend/engine boundaries. AST validation in the new layout checks
required native docstrings and direct forbidden imports, not semantic truth
or transitive dependencies. Generate a review inventory with owner, scope,
source location and contract text. Existing tests are not retrospectively
claimed to meet this standard. No test exclusion, worker count, runtime pin,
consumer or frozen snapshot changes in this infrastructure slice.

## Follow-up — review the source test owners as well

#355 accepted 41067d61; ready 47298350328 and permanent 47298842905
passed (392 exact legacy primary native nodes, three workers). Real schema 2
pilot 47298314447 passed. The expanded migration pilot #356, fa9af77e,
qualified all five existing Shell and eight Tube native cases in their
new owner boundaries (run 47299402451). Four Shell nodes consume typed IR
directly; the documented public Shell and eight Tube nodes retain the
complete Forge chain and evidence. No coverage reduction yet. Source
migration 0022ba06, run 47300261301: 38 unit cases in 0.30 s (18 frontend,
18 backend, two engine), one source-only integration, no runtime batch;
14 primary native nodes including the Box pilot and independent extended
case passed. No accepted snapshot changes or allocated successor step.

The review contract also applies to source tests, not only native tests.
For schema 2, inventory migrated unit owners frontend, ir, engine, backend
and shared (common geometry/diagnostics), plus source-only integration
under tests/integration/source. Require meaningful module/test docstrings
with nonempty ordered Given/When/Then and direct import boundaries. Keep
flat legacy unit/integration files visible as pending migration in the same
report; continue running them normally. Do not silently label old tests
as reviewed, and do not require a big-bang conversion of 1043 unit nodes
before moving native integration. New tests must use an owned directory.
This is a documentation/import check, not semantic coverage approval or a
transitive dependency checker. No change to native inventory, runtime,
worker count, historical snapshots or acceptance gates. The #356 prototype
is read-only and stays outside production until incorporated into a new
snapshot after review of unique coverage.

## Accepted sequencing — Step0081 test architecture adoption

Maintainer 2026-12-04 explicitly requests actual adoption now and authorizes moving unaccepted step numbers. S81 is the test architecture snapshot, based on accepted S80 with unchanged library source, API, runtime and examples. #344 moves to S82 or later and must be rebuilt after S81 acceptance. Adopt the qualified #356 owner tests, retain every remaining native test in a clearly named transitional integration inventory until reviewed, and retain every source test not replaced by qualified owner cases. No blanket reduction in coverage. Preserve documented example and composition evidence; record migration gaps explicitly. Do not copy the diagnostic workflow into production. Qualify, merge and publish S81 before resuming modeling.

## S81 qualification checkpoint and scope review

Ready run 47304404857 passed: 393 exact primary native nodes, 1046 units,
52 source integration cases, 154 tooling tests, docs and composition evidence.
The 160.7 s runner / 112.8 s native result is a no-reduction baseline for S81.
31 documented functions, 569 pending. Do not equate this with a full review.

Maintainer correction: #344 is superseded by CAD #380, not deferred to a
new step; it is closed with its historical branch retained. The actual
consumer blocker #349 remains distinct. This supersedes the earlier S82
reservation in this document; no new coupler implementation in Forge.

Before accepting S81, move actual protocol, radius constraint and old runtime
file compatibility tests to direct adapter integration; preserve every
assertion and fixture. Move the three existing extended consumer modules to
the owned extended root and two retired Mitcad modules to retired. Do not
change their qualification scope. Split expensive public Tube saved-edit
matrices: primary retains all five initial anchor geometries and full
representative Z/rectangular saved edits. The complete X/Y/oval edit sequences
move to Extended, with identical numeric assertions. All documented examples,
direct Shell true offset/open ends and saved edits stay primary. No composition
proof nodes reference the Tube matrix. Full original coverage stays executable;
record exact old/new node mapping, run primary and independently prove
extended. Remaining old tests stay explicitly pending; no invented review.

## S81 ownership and scope acceptance evidence

Exact source 7f77a5ba passed ready run 47306400530 (153.7 s runner,
106.2 s primary native, 393 exact primary cases on three workers, 1046
unit, 52 source integration, 154 tooling, docs/composition green). Compare
160.7/112.8 s for the no-reduction S81 checkpoint; these are observed times,
not a controlled A/B speed guarantee. Independent extended run 47306400663
passed all six selected cases in 54.0 s native / 75.3 s runner, including
the three existing consumer regressions and full X/Y/oval Tube saved edits.
Retired two Mitcad nodes were collected but not executed. Artifact 15827240224
contains the exact extended evidence. Remove the temporary read-only proof
workflow before merge; the standard independent extended lane remains.
The S80 and S81 src/api/examples/runtime tree/blob IDs are identical.
S81 has 75 primary, four extended and two retired modules. 67 primary
modules remain transitional, explicitly pending review; the inventory has
40 documented and 562 pending test functions. This is actual adoption,
not a claim that the full old suite has been reviewed. Next native review
priority: orthogonal reusable-seat edit matrix and exact signed-extrusion
consumer case. No new modeling or consumer repository changes in this step.

## S81 follow-up — focused selection includes shared test support

S81 merged bc806835, final ready 47306958966 passed (127.2 s total,
87.9 s native; 393 exact primary cases). The accepted schema 2 test roots
share fixtures and independent oracles outside native_roots. The old
_changed_paths inventory scans only src and native roots, so changes to
shared tests/conftest.py, integration ancestor fixtures or tube_geometry.py
could escape conservative native collection escalation. For schema 2,
compare the entire test tree (including shared fixtures and unowned helpers)
when planning explicit native collections. Unknown dependencies escalate;
draft-only targeted feedback retains its existing explicit warning. Legacy
snapshot selection remains unchanged, and final acceptance stays complete.
Prove changed/added/deleted shared files trigger escalation, while unchanged
support still allows a mapped local change. No snapshot, modeling, runtime,
worker or consumer changes.
