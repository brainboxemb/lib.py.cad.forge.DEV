# Change 0158 — Sketch pattern and mirror specification

Independent T06 mapping under #374 on the accepted S92 baseline.
Document the existing public sketch pattern and mirror operations;
canonical API remains in api/modeling/sketch. No production changes,
ownership migration, new assertions, gate or native selection changes.

## Ordered checkpoints

1. Record original-inclusive pattern counts, local placement, source
   ownership, symbolic roles, reflected-only mirror handles and the
   limited initial-grid suppression semantics from the existing API.
2. Link existing legacy unit and native cases without changing their
   bodies or parametrization. Separate neutral/command checks from
   observed native geometry, saved-edit and identity evidence.
3. Run focused patterns qualification with static, unit, integration
   and docs. Audit exact selected and mapped results against S92.
4. Stage for a compatible modeling boundary; full primary on the
   combined milestone remains mandatory. Never modify frozen S92.

## Limits

Grid select/exclude, body and feature patterns, and generalized mirror
planes are separate families. Suppression tests prove surviving curve
identities during the specific shrink/grow sequence, not recreation
of a deleted suppressed curve. Native alignment matrix covers fixed
examples; saved-edit evidence covers the four documented circular
seed examples and one four-quadrant mirror. Do not claim arbitrary
chained patterns track newly generated identities after count edits.
