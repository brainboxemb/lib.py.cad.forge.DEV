# Change 0252 — Sketch Pattern native test ownership

Refs #374 (T09). S111 accepted source
`75fdccac00035dc041c6128b2e07b7be7781937a`,
immutable snapshot `575ea086aba4c412cec3821cdd719197708d6bd9`.

## Objective and design impact

The four test functions (seven native cases) in
`tests/native_legacy/test_sketch_patterns_native.py` exercise the public
Forge chain, real geometry, persistence, suppression and identity.
S111 strengthened the independent center oracles (Change 0249).
Move the reviewed family into integration/forge, preserving all those
assertions. Remove private imports of _runtime, _query and _table from
another test file. Reuse existing native_case, native_query and
snapshot_examples fixtures. No new fixture or infrastructure.

## Work plan and acceptance

1. Preserve all seven case names and semantic IDs, assertions, inputs,
   edits, session phases, model artifacts and saved evidence. Inline
   the sole parameter-list read and preserve its cycles==[] assertion
   and exact expected name set. Put private helpers after tests and add
   specific Given/When/Then descriptions.
2. Remove only this basename from the legacy list in qualification.yml,
   keeping primary membership, all model collections and weights.
   Correct the four matching VER owner fields to integration.forge;
   leave all criteria and IDs unchanged.
3. Include this disjoint migration with Change 0251 in the same candidate
   to avoid two separate full native qualifications. Test-quality changes
   and this ownership-only move remain separately reviewable in commits.
4. Run cheap source gates, then full candidate qualification. Compare
   seven normalized node identities and complete semantic and artifact
   mappings with S111; confirm unchanged actual native command sequences
   and saved centers. No claim of performance savings from ownership.
5. Keep S111 immutable and integrate only in a compatible later milestone.
