# Change 0142 — Configuration specification and verification

T06/T08 follow-up under approved specification-led architecture, #374.
Accepted S90 source 7be749cb1d16df7d64dafe5da102d907637fec0c, permanent
47389010005 and snapshot/step0090 verified. Normative input is the approved
Change 0134 and its final contracts, not new behavior. S91 #409/0141 owns
Edge mirror investigation; no overlapping feature files.

## Scope and design impact

REQ-013/014/016/017. Add one functional family spanning body.configure,
components.configure, three component/occurrence feature reference methods
and features.feature. Existing API YAML remains canonical for signatures,
examples and types; the combined page automatically includes it. Add
SolidCraft realization clauses and independent VER criteria. Use existing
literal markers on 15 already-qualified logical test functions (20 cases).
Do not claim continuous trig interpolation, independent linked-occurrence
placement measurement or transactional rollback. Direct native clamp
proof measures bounds/volume; public clamp additionally checks arc radii.
The final linked occurrence proof observes exact definition and occurrence
IDs, even when measure returns one definition body.

Existing apply_configuration validates observed native feature identity,
table targets/columns, row values, rule fields and activation. Positive native
tests exercise this, but independent injected mismatches were not covered.
Add one cheap backend-only neutral-IR/scripted-send unit test with one
valid and seven invalid observations. Assert exact native command payloads,
BACKEND_CONFIGURATION_FAILED and phase, and no further commands after
failure. This proves rejection, not rollback or actual native geometry.

## Ordered checkpoints

1. Author five SPEC clauses and three BKS clauses, separate VER criteria;
   use existing schema, no new metadata fields or gate.
2. Review exact accepted test assertions, add 15 literal markers only;
   add the eight-case scripted binding verification without CAD.
3. Focused existing static/unit/integration/docs and configurations native
   collection. Verify all 16 new logical test IDs, 28 passing cases,
   no unmapped new obligations. Existing other-family native links may be
   omitted in focused evidence; do not report these as lost.
4. Full primary read-only qualification on accepted S90 baseline:
   expect 4 families, 40 VER/TEST IDs, 113 mapped passing cases, +8 unit
   cases and no added native cases. Compare exact inventories and evidence.
5. Stage for compatible S91+ acceptance with #407/#408; never merge
   onto frozen S90. Existing full gates remain mandatory.

No production source, API, runtime, selection rules or historical changes.
Backend implementation symbol metadata and mandatory ratchet remain
separate unapproved design decisions.
