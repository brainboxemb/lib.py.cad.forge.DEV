# Change 0168 — Body and component presentation specification

T06 under #374, following accepted S94 source 20199281, permanent
47452535471, immutable snapshot/step0094 bdf6d1c2, and dev governance
closeout 0a9486c6. Consolidation #442 is integrated and its 132 TEST IDs
and 307 concrete links are accepted. This independent mapping extends
existing accepted S69+/S93 presentation behavior; no public API, CAD
implementation, test ownership, selection membership or gate change.

## Ordered checkpoints

1. Read the five canonical presentation API contracts, accepted component
   presentation change, and neutral/material/backend source. Distinguish
   immutable body metadata from mutable-until-exposed component defaults.
   Distinguish physical density from visual overrides and independent
   definitions from linked occurrences.
2. Describe only existing contracts; link each existing unit or native
   test function to independent criteria matching its actual assertions.
   Keep the mixed frontend/translator tests in unit.legacy and the older
   public-body native cases in native.legacy. No fixture migration,
   extra CAD cases, parameter changes, or new assertions in this slice.
3. Explicitly record missing direct proofs of material-name validation
   bounds, pre-existing native material conflict, and invalid native
   response observations rather than claiming them from geometric tests.
4. Configure branch-local focused presentation qualification with all
   five layers; compare actual unit/integration/static/tooling identities
   and native collection/selected outcomes against permanent S94. Verify
   the exact new TEST IDs and concrete case counts, and preserve the
   existing verification mappings (focused omissions are not failures).
5. Stage the qualified changes for the next compatible modeling boundary;
   full primary qualification and archive remain modeling-owned.
   Do not merge a changed software tree onto frozen S94 or promote main.

## Design impact

Refines REQ-002/008/010/013/016/027 only within existing authored
material and appearance behavior. The specifications are additive and
verification markers do not modify executable CAD contracts. No claim
of arbitrary multi-body assignment, inherited parent defaults, PBR,
opacity, native built-in material reuse, or per-occurrence overrides.

## Expected evidence

Eight functional and five backend clauses; 25 VER records (22 mapped,
three intentionally unmapped), with 34 existing concrete cases (25 unit,
nine native). All previous assertions, native collection and gates stay
unchanged. No additional native case or expensive proof is introduced.
