# Change 0167 — Boolean edge provenance (S94)

Issue #294. Baseline accepted S93 source 3f3ba428, dev 2ba9eedf,
permanent 47446822978 and immutable snapshot/step0093 2da9eb31.
Implementation candidate follows the maintainer's affirmative continuation
after the explicit proposal in #294 comment 7427469625 (2026-12-05 local).
The interpretation is limited to this contract; it does not authorize
a stable promotion, generalized topology management, or other new APIs.

## Production comparison and need

Pinned production Forge 538faa7e999b5b40c111d1a7c105bbceb15c7ce5
and DEV S93 retain native fillet/chamfer and semantic/cardinal selectors;
do not change their contracts. DEV S75 already qualifies named operation/
profile boundaries (#317). The actual MFT insert currently uses numerical
XYZ picks for two roots introduced by separate Boolean joins.
#429 native probes 47441798032 and 47443345666 independently proved exact
operand face adjacency survives later lug joins; the joins produce no
new F<join>: faces. Reuse this evidence; no new speculative probe.

## Public contract

    Edges.between("CornerInsert", "LipY", faces=(Faces.RIGHT, Faces.BACK))
    + Edges.between("CornerInsert", "LipX", faces=(Faces.BACK, Faces.RIGHT))

Add keyword-only faces=(first_cardinal, second_cardinal) to between().
Without the keyword the existing two-name and two-Faces semantics and
serialization are unchanged. With it the strings name the original
receiver and one independently realized tool in its ordered left-spine
join history. The face directions are in owning component coordinates
after each operand's own placement/copy/mirror, before consumption.
Inherited receiver display names on intermediate joins are not new
source identities. Names must identify distinct exact source roles;
reject missing, repeated or unrelated labels. A copied tool's own
visible label, not a hidden source ancestor's name, is the operand name.

First slice: only a named receiver and independently realized named
tools joined by native CombineCommand('join'), with a pure ordered join
spine before the modifier. Direct primitive/face-extrusion lowering,
cuts/intersections and intervening topology operations on the receiver
are not part of this slice. No forced materialization of primitive tools,
public union naming API or generalized topology manager. Permit rigid
placement/copy/mirror of operands where already supported. One exact
surviving edge per member; ambiguous/missing/split/nonexact matches fail.
No coordinate, area, native index ordering or ancestry suffix fallback.
Existing selector composition uses + and deduplicates selected indices.

## Design impact

REQ-002/008/012/014/027: distinct backend-neutral selector kind; ordered
cardinals and labels in IR, no dependency from shared geometry to IR.
Resolve roles in the authored join spine; map those joins to exact
command indices, rejecting direct/unsupported lowering. Do not search
global body names. Capture demanded original receiver faces before the
first join and demanded tool faces before their consuming join. Exact
disjoint observed body-face identities establish that a cross-operand
edge cannot exist before the join; reject overlapping identities rather
than adding redundant pre-edge RPCs. Verify exact receiver lineage
through each later join, and the requested singleton edge after its
creation and through every later join. Reuse select_provenance_edges and
adjacent_faces; native edge index only binds the final modifier. No
topology queries on join histories without this selector. Keep old
operation/profile and shell selector behavior independent.

## Ordered checkpoints

1. Frontend/IR validation, serialization and unchanged old selectors,
   named role resolution including inherited display labels.
2. Pure command planning and scripted backend exact-lineage checks,
   missing/ambiguous/split cases, direct-lowered join rejection and
   demand-only observation.
3. One compact native public API test with two exact roots, copy/
   mirror, later joins and saved parameter edit; independent geometry
   expectation. Reuse existing diagnostic geometry and evidence.
4. Actual MFT consumer acceptance in its owning CAD repository:
   all eight saved edits, exact root geometry, one closed body and
   existing 0.05 mm STEP comparison. No duplicated heavy consumer
   in Forge primary. Separate consumer delivery, no pin before acceptance.
5. Update API documentation, design log, test ownership and active
   milestone. Cheap gates first, then native/full exact-head qualification.
   Integrate independently qualified test-track #442 only at the next
   compatible acceptance boundary after its complete evidence audit.
   Permanent S94 evidence/archive must use the exact accepted tree;
   preserve snapshot/step0093 and do not promote main.

#302 and #349 remain independent; #317's S75 proof is retained. No
production Forge or external repository edits in this change.
