# M1–M4 closeout review against S103 candidate

Status: merged and permanently qualified M4; archive pending. #512 exact ready head 653dde83b78ab1cdddb1eb2cb865ce604623b640 and governed squash 34a58bbcce5ed5d637b11b762a2b4fa6c47a0db2 share tree 616791e376bd239b52a2415c98013e8617295d70. Primary 47567965567 and permanent 47568515147 both passed 1439 unit, 69 integration, 281 tooling (9 skipped), 5 architecture, 469 primary native. Both native runs used three workers with identical inventory. Primary 237.0 s / native 146.2 s, permanent 236.4 s / native 147.4 s. A green readiness-event job 47567822899 skipped qualification; it is not evidence (reported to #470/#374). No new milestone allocation or capability claim before archive.

## Original findings and actual ownership

| Finding | Current disposition | Evidence/remaining boundary |
| --- | --- | --- |
| A1 applied operation identity | M1 S98 accepted #490 | frontend/operations.py and neutral receiver identity; exact additive rectangular cylinder/attached extrusion patterns proven. SolidCraft Boss pattern not supported; #475 broader combinations remain explicit capability exclusions; #483 body pattern then Boolean is independent. |
| A2 receiver lineage | M1 S98 and S100 accepted | ir/operations/history.py and common pattern eligibility, shared shell lineage where qualified; named topology/configuration remain separately bounded. Do not equate history continuity and native topology survival. |
| A3 planner ownership | M2 S101 accepted #508 | translators/plan.py plus patterns.py, modifiers.py, booleans.py, transforms.py, sketch_features.py. One dependency coordinator retained in shape.py; no global dispatch registry. |
| A4 response ownership | M2 S101 accepted | SolidCraft results.py owns normalized BodyResponse and validated local transition. Native executor owns queries and actual mutation; core/execution.py owns ledger. This is not native rollback. #494 counters separate. |
| A5 datum/frame | M3 S102 accepted #510 | shared symbolic Pose, coordinates, cardinal Frame/Anchor, qualified primitive/extrude/loft support. Direct literal references and observed native faces remain intentionally distinct; not an assembly solver. |
| A6 unit roles | M3 S102 accepted | dataclass field-owned unit_role and identity/role-aware generic traversal; no concrete geometry dispatch in parameter_units.py. |
| A7 paths and sketch capability | M4 merged #512 | per-element normalized segment; unchanged contour batching; shared text eligibility; red/green distinct declaration closure regression. Circle-only grid suppression and open chain support are not broadened. |
| A8 plastic and Hole | M4 merged | typed field-owned roles, neutral kind vs native wire mapping, option-specific applicability. Existing receiver rules unchanged; native Boss pattern limitation persists. |
| A9 component/root binding | M4 merged | shared exact ordered occurrence conversion and root value publication; existing instance/copy semantics remain separate; no generic component hierarchy. |

M1 acceptance S98 3ae10e9d / 47548010284; M2 S101 af9402ea / 47562251321; M3 S102 8acccfc6 / 47565522405; M4 S103 merged 34a58bbc, permanent qualification passed, archive job 145827234799 pending. Final archive evidence still required before closing #511 or this audit.

## Package layout: distinguish responsibility from pathname

The L0 backend/core boundary is real and enforced by static tests. Pinned S97 tree contains 186 source Python files; S103 candidate contains 205 (frontend 41→42, IR 41→42, shared 14→14, backend core 0→8, backend root 6→6 including compatible exports, SolidCraft 68→77, Mitcad 6→6, application 10→10). These counts measure file organization only. The original L1 aspirational target locations were not fully enacted: Shape remains frontend/primitives3d/shape.py and ir/shape.py, Sketch remains frontend/sketch.py and ir/sketch.py, feature families remain flat in native translators, component IR remains ir/component.py. Do not report L1 directory layout complete. M2/M3/M4 moved behavior to cohesive owners without requiring a second relocation. Recommend deferring purely path-only moves unless a concrete new modeling family benefits, since existing import identities and API bindings would otherwise churn. This is a proposed disposition of residual layout cards, not a unilateral change to accepted architecture. Existing architecture allowlists and Stepdown Rule are retained.

## Forward work: no speculative refactor

The next real extensibility proof should be an independently planned native modeling feature (sheet-metal parity #413, or separately prioritized #483 patterned-solid Boolean). The former needs a genuine open chain, sheet rule and typed sheet lineage; the latter needs a result-cardinality contract. Neither is solved by M4 or justified by directory symmetry. Prepare from accepted S103 only, preserve existing gates, no production or catalog edits. See #413 for first production-source reconciliation. 
