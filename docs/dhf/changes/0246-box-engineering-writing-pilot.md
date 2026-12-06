# Change 0246 — Box engineering writing pilot

Maintainer requested improved engineering requirements on 2026-12-06 and
approved continuation of the #562/#563 documentation work. Scope #562
within #374. This is a current-source review candidate, not a new modeling
feature or an accepted replacement for the frozen S110 evidence.

## Objective and impact

Make the existing authoring guide a concise normative writing standard.
Rewrite Box functional and SolidCraft-specific clauses in understandable
engineering English, with explicit axis/units/anchor/diagnostic semantics.
Separate geometry, parameter domain, rejection, anchor selection and valid
parametric edits. Retain every existing SPEC/BKS/VER identifier; new IDs
make previously combined obligations explicit. No CAD behavior changes.

Use the current API and implementation as the reviewed baseline, not a
speculative minimum size or a universal geometry tolerance. Existing
native tests use pytest.approx defaults for centered bounds/volume and
an explicit absolute 1e-6 mm for saved bottom-anchor bounds. These are
test-specific acceptance tolerances. An invalid native edit preserving
previous geometry is not established by this pilot.

Source review also found that the old SolidCraft clause describes only
corner-based placement, while the actual adapter uses minimum XYZ corner
for literal placement and native center with retained expressions for
symbolic placement. Distinguish those two obligations. Do not retain a
misleading verification link merely to show a green status.

## Verification and release boundary

1. Preserve existing test identities and assertions; make mapped VER
   acceptance criteria match those actual tests. Add separately visible
   unmapped obligations where existing unmarked tests or missing
   assertions still need review. No invented parent links or results.
2. Review exact source-only generated contracts and mapping. In particular:
   - Literal corner lowering: existing tests/unit/backend/test_translation.py
     and test_commands.py have the independent expected command.
   - All 27 literal anchor positions: existing
     tests/unit/frontend/test_anchors.py checks independent center values.
   - All 27 symbolic anchor initial positions:
     tests/unit/test_parametric_placement.py checks the initial center;
     its mixed primitive matrix must not be tagged as Box-only proof.
   - Symbolic dependency and unit conversion:
     tests/unit/test_parameter_geometry.py and test_parameter_units.py.
   - Error detail naming: implementation has details.dimension but the
     existing 48-case test asserts only the code.
   - Native bottom anchor: existing TEST-SC-BOX-ANCHOR-EDIT observes all
     three saved edits; other native anchors are not exhaustively proven.
3. Review the Box candidate and gaps. Add missing proof or map already
   sufficient tests in the next approved product qualification, coordinating
   with the modeling and test tracks. No new milestone allocation here.
4. Keep accepted S110 source/evidence/archive immutable. Current published
   qualified specifications cannot claim new obligations before a matching
   qualified evidence revision exists. Do not overlay candidate SPEC text
   on an older passing result. No new schema, renderer or workflow.
5. Apply the same standard to Hole/Shell after the Box review, not a bulk
   rewrite of the other 21 families.

Status: design recorded, candidate only. No new test outcomes claimed.

## Candidate review

First candidate `2febac8e`: independent module run 47676209846 and
source-focused qualification 47676209960 passed. Review tightened the
unmapped acceptance criteria: independent symbolic dimension values,
all 27 anchors at two explicit parameter settings, symbolic rejection,
and the six actual face planes and normals. Native face inspection is
already used by existing tests (e.g. test_boolean_join_edges_native.py);
the proposed absolute 1e-6 component/position acceptance limits for the
new topology verification follow existing native test practice but are
not a universal modeling tolerance or an observed Box result.

The geometry obligation does not imply success for every tiny positive
input. The anchor edit obligation explicitly applies to unchanged
placement using the constructor anchor; a placement-anchor override is
separate existing placement behavior and is not changed by this pilot.
No root test markers were changed. Four existing TEST mappings remain
and the additional unmapped obligations require future mapping/proof.

The authoring schema and both existing Hugo render paths already support
a concise source-authored title. Give each of the 11 SPEC, two BKS and 11
VER records a meaningful title instead of deriving an abbreviation from
its stable ID. This is a presentation/content correction, not a schema
change. The tightened candidate `6a483c2f` passed source-focused run
47676544105 and independent modules run 47676544108; the title-only
refinement retains all verification criteria and mappings.
