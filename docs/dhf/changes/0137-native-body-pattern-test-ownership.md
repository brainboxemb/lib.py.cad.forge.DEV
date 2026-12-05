# Change 0137 — Native direct vent and body pattern test ownership

Status: independent T04/T09 migration under approved #374, based on accepted
S89 4409c8983e6b1bad37a023ee259f9c058f02033a. S90 #401 owns
native configurations. No change to its branch or frozen S89.

## Scope and design impact

REQ-004/008/012/013/014/023/024. Move only the direct vent and body/feature
pattern modules to integration/forge. Preserve existing independent
geometry, feature identities, eight individual vent parameter edits,
all pattern variants and saved-document proofs. Use existing native_case,
native_query, forge_session and snapshot_examples. Pass native_query to
local geometry helpers explicitly, without changing their assertions.
Keep direct vent initial-session.json and reopen-session.json names
exactly; preserve all other evidence paths. No extra native sessions.

## Ordered checkpoints

1. Inspect both modules, current fixture implementations, qualification,
   collection and composition references. Neither #400 nor S90 modifies
   these test bodies at proposal time. No incoming helper imports found
   in the S89 legacy audit.
2. Move modules, preserve test names/parametrization/expected geometry,
   document Given/When/Then. Remove only two legacy entries; update
   exactly two model collection path keys and two composition proof paths
   while keeping all proof IDs, criteria and collection membership.
3. Focused static and patterns native qualification, then full primary
   exact inventory and composition evidence comparison. Check saved
   models, evidence filenames and independent measured outcomes.
4. Stage for a compatible modeling milestone; reconcile only these
   substitutions with current #400/#402/#404 and modeling configs.
   Full combined acceptance is mandatory.

No new production code, API, runtime, selection algorithm, gate or
historical snapshot changes. No optimization of saved edit coverage.
