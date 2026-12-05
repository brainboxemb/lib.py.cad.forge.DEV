# Change 0221 — Direct native runtime evidence navigation

Refs #374, #505, #515. The published S104 direct Box result is 784 B
and includes the actual trace path. Its observed runtime record is
329 B, but is not linked from the direct test result or baseline index.
Reading the complete 434891 B verification inventory is unnecessary.
The root agent index also directs known TEST IDs to source declarations
without an equally explicit direct-result locator.

## Scope

- Expose the retained step-level runtime record only when it is a
  nonempty JSON object equal to the observed qualification inventory
  runtime. Missing, unreadable or inconsistent runtime data remains
  unlinked; never infer runtime from the current product configuration.
- Add an optional native runtime pointer to direct historical test
  records containing at least one observed native case, and the
  baseline index. The path is relative to the same pinned build root.
  It identifies the primary qualification runtime, not a new per-call
  assertion or proof that a current checkout was tested.
- Advertise the direct observed TEST-ID locator from the published root
  agent index only when the baseline is available. Source-only context
  continues to route to static declarations and asserts no observed
  test results. Preserve every case, report, trace and source identity.
- No CAD, evidence or snapshot rewrites, no new test execution, and
  no public API or architecture changes.

## Acceptance

Test matching, missing, malformed and differing runtime records,
native and source-only cases, and available/unavailable publication.
Run independent verification-module and focused checks. Inspect the
actual retained S104 baseline preview for all 86 native test records,
all 241 direct records and 22 discovery indexes. Verify that only
the intended additive fields change and all referenced paths exist.
Full exact primary and permanent agent publication remain required
before acceptance. Coordinate integration with the active modeling
milestone; historical-only remains historical-only.
