# Change 0128 — Refresh measured native-worker weights

Status: bounded #201/T10 data-only candidate, under existing approved
risk-based collection and measured-duration design. No modeling change,
selection or partition algorithm change, no CI gate change.

## Observations

Full S87 candidate runs 47363700855 (artifact 15855408026) and 47367980929
(artifact 15858531382) both executed exactly the same 396 native cases across
78 modules with three workers, identical inventory and pinned SolidCraft
0.54.1. Existing S80 weights estimate about 75.3 seconds per worker, but the
actual worker elapsed times were 85.20/123.55/84.29 and 108.47/151.00/108.08 s.
The corresponding JUnit sums were 84.34/122.89/83.36 and 107.30/150.15/106.87.
New S86 composed cut and S87 shell-face suites have no historical weights.

Cross-run scheduling simulation (same longest-first algorithm) using the
earlier measured module costs on the later observations predicted maximum
125.65 instead of 150.15 s; the reverse simulation predicted 97.66 instead
of 122.89 s. Two-run means predicted 122.94 vs 150.15 s in the later sample.
These are cost-sum estimates, not measured speedup; contention may change.

## Ordered work and acceptance

1. Sum exact JUnit testcase durations by the unique collected module basename
   for both retained full runs; verify identical module and case inventories.
   Store the arithmetic mean rounded to milliseconds for active modules.
   Keep every historical-only weight unchanged.
2. Run current full primary qualification on this independent S87 candidate,
   exercising the existing 3-worker algorithm. Verify 396 exact native
   nodes and all other gates, worker partition disjointness and runtime pin.
3. Compare measured worker elapsed and JUnit sums; report actual skew and
   total duration with runner variation caveat. No promised speedup.
4. Stage for compatible S89 or later modeling milestone; S88 remains
   independent. Never merge onto frozen S87, never change accepted snapshot,
   test count, qualification scope, or runtime.

Only tools/native-test-weights.json and this change record are changed.
