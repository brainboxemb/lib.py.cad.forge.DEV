# Specification-led design and verification (T02)

Status: approved specification-led architecture, 2026-12-04; first Box
pilot accepted in S88. Historical design examples below are retained for
review context, not authoritative copies of current contracts. Tracking #374. See
[parallel program](test-infrastructure-program.md).
This replaces the earlier API-YAML behavior-metadata proposal. Do not add
verification obligations to API YAML.

## Current implementation and developer entrypoint

Accepted S88 0b9c1877: Changes 0121/0124, published specification and
verification JSON with two exact observed Box test IDs. Full permanent
qualification and archive 47369960371 passed. Qualified candidate #391
extends the pilot to three families, selected geometry API definitions and
the verification matrix (24 VER, 23 mapped, 81 passing cases). Mixed
Box/BoxIR negative cases remain correctly labeled legacy rather than
frontend-only. Candidate #397 proves the last unmapped pattern obligation
but its marker must be joined with #391 before claiming closure.

See [authoring and evidence guide](specification-authoring.md) for the actual
working contract and commands. The trusted main Pages renderer backport
#393 has passed stable S1 and rendered real accepted S88 Box evidence; live
publication requires reviewed stable merge. T05 #392 and T07 #398 are
qualified advisory tools, not automatic test selection or gate enforcement.
[Backend implementation links](backend-implementation-traceability.md) are
a separate proposed schema decision, not part of the accepted pilot.
The [Pages publication boundary](specification-pages-publication.md)
records the stable-lane deployment dependency.

## Ownership and direction

The functional specification is the normative description of Forge behavior.
The API and backend contracts are two branches derived from it; verification
is a separate authored source, not a second API reference. Existing system
requirements in docs/requirements.md remain stable and can be refined by
functional specifications. The existing public API YAML, examples, binding
checks and standalone API Reference remain intact.

~~~text
                  Functional specification (SPEC)
                          /           \
               API contract          Backend specification
                    |                    |
             Frontend / IR          Adapter / CAD runtime
                    \                    /
                     Verification (VER)
                              |
                        pytest (TEST)
                              |
                    Collected cases / results
~~~

The specification is the logical input to design decisions. Existing API YAML
remains the canonical storage of signatures, types, defaults, usage and public
examples; the functional specification references API IDs and automatically
includes those fields in its rendered view. There is no manual copy, no reverse
generation of API YAML, and no implication that a signature alone specifies
CAD behavior. If behavior and API conflict, reconcile the specification and
contract in a reviewed change rather than silently choose the implementation.

| Authored entity | Canonical identity | Links authored here |
| --- | --- | --- |
| System requirement | Existing REQ ID | Existing baseline unchanged |
| Functional specification | SPEC-* | refines REQ IDs; API IDs derived from it via links below |
| API contract | Existing canonical API ID | Existing binding unchanged; specification's API references establish derivation |
| Backend specification | BKS-* | realizes one or more SPEC IDs, backend identity |
| Verification specification | VER-* | verifies SPEC and/or API and/or BKS IDs, test owner/evidence criteria |
| Logical test | TEST-* | verifies one or more VER IDs in pytest metadata |
| Collected test case | exact pytest node ID | generated relation to logical test |
| Result | source SHA, run, scope, node ID | generated result and evidence links |

All reverse links are generated. A specification can have several API
operations or none (internal behavior); several specs can share an API.
Backend-specific obligations refer to common functional behavior but do not
become common requirements merely because SolidCraft implements them. A VER
can have multiple tests, a test can prove multiple VERs. Only cite a layer
which the actual assertions prove. The dependency direction of production
Python remains unchanged.

## Candidate sources and minimal pilot

Keep new source contracts outside api/modeling. Proposed layout at the active
root (never a new step directory):

~~~text
api/modeling/                         # unchanged
docs/specifications/primitives3d/box.yml
docs/specifications/backends/solidcraft/box.yml
docs/verification/primitives3d/box.yml
tests/                               # existing ownership
~~~

These paths and schemas are pilot choices, not a new public API. The
functional input can be a concise family document with separately identifiable
clauses. Do not invent a clause for every parameter when one independently
verifiable property suffices.

Actual Box API at the inspected dev revision is `primitives3d.box`, with
length along X, width along Y, height along Z, optional keyword-only anchor
(default Anchor.CENTER) and name. The earlier conversational width/depth
signature was illustrative, not the current contract.

Example independent functional source (illustrative, not yet executable):

~~~yaml
title: Box
api: [primitives3d.box]
specifications:
  - id: SPEC-BOX-GEOMETRY
    refines: [REQ-010]
    statement: >
      Create one closed rectangular solid with length along local X,
      width along local Y and height along local Z; default origin is center.
  - id: SPEC-BOX-DIMENSIONS
    statement: Dimensions must be finite and strictly positive.
  - id: SPEC-BOX-ANCHOR
    refines: [REQ-013]
    statement: >
      The selected bounds datum remains invariant when editable
      symbolic dimensions change.
~~~

Example backend source:

~~~yaml
backend: solidcraft
specifications:
  - id: BKS-SC-BOX-PLACEMENT
    realizes: [SPEC-BOX-GEOMETRY, SPEC-BOX-ANCHOR]
    statement: >
      Map the Forge bounds datum to the native corner-based placement.
      Preserve dimension dependencies in the native coordinate expressions.
~~~

This is a backend mapping, not a guarantee of how every future backend works.
Mitcad gets its own specifications and explicit unsupported/not-qualified
status until proven; no fictitious mappings or tests.

Example verification source:

~~~yaml
verifications:
  - id: VER-BOX-NATIVE-GEOMETRY
    verifies: [SPEC-BOX-GEOMETRY]
    owner: integration.backend.solidcraft
    method: Execute neutral BoxIR and independently measure the native body.
    criteria:
      - Exactly one closed body.
      - Volume equals length * width * height.
      - Bounds equal half extents around the default origin.
  - id: VER-BOX-API-DIMENSIONS
    verifies: [primitives3d.box, SPEC-BOX-DIMENSIONS]
    owner: unit.frontend
    method: Reject invalid dimensions at public construction.
    criteria:
      - INVALID_DIMENSION for each unsupported dimension input.
  - id: VER-SC-BOX-ANCHOR-EDIT
    verifies: [BKS-SC-BOX-PLACEMENT]
    owner: integration.backend.solidcraft
    method: Inspect native dependencies and measure after saved edits.
    criteria:
      - The selected datum remains fixed under independently varied dimensions.
      - Native coordinate expressions retain the required dependencies.
~~~

Verification describes the method and independent acceptance criteria, not
duplicated fixture values; test code owns concrete inputs and assertions.
A test can share a verification only if it meets that verification's scope.
If frontend and backend evidence differ, create different VER IDs.

~~~python
@pytest.mark.verifies("VER-BOX-NATIVE-GEOMETRY", id="TEST-BOX-NATIVE-GEOMETRY")
def test_adapter_box_geometry(native_backend):
    ...
~~~

The existing adapter test actually constructs BoxIR(60, 40, 10), measures
one closed body of 24000 mm³ and independently checks bounds
(-30, -20, -5) to (30, 20, 5). This link was subsequently installed and observed in the accepted S88 artifact. The public constructor
and backend anchor-edit verification require their own proofs. Existing
mixed Box/BoxIR negative cases cannot be marked as frontend-only until split
or scoped correctly.

## Generated combined specification: the primary developer reading view

The reader should not have to navigate between four pages to understand one
operation. Generate an integrated page for each functional family with a
stable heading and the following order:

1. Functional intent and stable SPEC IDs (authored specification).
2. API definition in place: actual signature, parameter table, return,
   description and usage (existing normalized API contracts, no hand copy).
3. Backend realizations by backend, including BKS IDs, neutral/native
   boundary, feature/parameter semantics and explicit support/gaps.
4. Verification criteria and links to their SPEC/API/BKS targets; owning
   layer, logical test IDs, source links and collected cases (expandable).
5. Version-bound results, evidence, and gaps (expandable detailed results).

Use the same category hierarchy as Modeling API where sensible, with a
separate internal/architecture category when no public API exists. A single
functional family page may embed multiple API definitions. Keep the existing
API Reference and cheatsheet, plus separate verification reference and
traceability matrix for specialized workflows; use links/backlinks for
navigation, not as a substitute for inlining the relevant API and summaries.

### GitHub Pages delivery

Existing Pages pipeline is Hugo: `.github/actions/render-pages/action.yml`
runs `python -m forge_dev_tools.pages --root . --out build/site/content`
without CAD, then Hugo renders all evidence lanes. Reuse
`modeling_api.load_contract` and normalized API render data, and existing
`modeling_render` formatting rather than parse API signatures independently.
The Pages renderer consumes generated versioned JSON, not live dev source for
older revisions. Extend the accepted evidence bundle with specifications,
verification links and provenance; use the existing Pages rendering path.

Add a sibling **Specifications** navigation entry on the active lane, with
category index and family pages; verification view and matrix can be
secondary. Keep existing API URLs and geometry links stable. On a
revision with no new evidence show "Specification not yet available", never
reuse current dev specifications for an old snapshot. main, dev and PR
preview must render their own source/evidence only. Historical snapshots
remain frozen. PR Pages preview builds should prove navigation and links
without requiring a CAD startup. Permanent publishing uses existing lanes
and existing acceptance; do not create an alternate Pages deployment.

T08 is not an excuse to defer readability: ship the first combined Box
page and index as part of the T03 pilot, even while test-result links are
explicitly unmapped/not-run; extend full reporting later. Review the
[Box combined-page design example](test-traceability-box-example.md) before
broad rollout. Check generated Markdown and rendered Hugo pages, links,
HTML escaping, stable anchors, same-revision data and missing historical
data behavior. Changes to API signature must automatically flow to the
combined view; test this without modifying the public reference.

## Evidence, reporting and reuse

Reuse existing operation IDs, examples, api-bindings.yml (Griffe),
composition.yml, qualification.yml, model-selection.json, review-inventory,
T01 collection and JUnit/manifest. Resolve implementation paths automatically
when available; no duplicate manually maintained registry. Preserve xunit2
and existing native_parallel.verify_junit normalization. Stable test IDs
survive renames; every collected parameter case has its own exact node ID.
One function marker applies to all of its cases. Unknown, unsupported,
unmapped, not run, skipped, failed, passed, and stale evidence must remain
distinct; a declared link is not proof of sufficient assertions.

Sphinx-Needs remains an optional downstream reporting/schema pilot. It can
import typed links and provide filtered views; evaluate reuse instead of
writing a second reporting system. Canonical Forge IDs need not be renamed;
generate safe Needs IDs with a reversible mapping. Do not install Sphinx
in the CAD runtime or change the default JUnit format to support the
documentation pilot. Existing Hugo Pages is the primary reading experience.
Observed coverage and import inference are advisory, not proof.

## Ordered implementation and acceptance

1. T03a: document a numbered change, author the Box sources, implement a
   small standalone schema/loader and reference validation against existing
   API IDs; no production API changes. Validate duplicate IDs, unresolved
   references, cycles where applicable and missing required fields. Optional
   sources for old snapshots; no global requirement for new files yet.
2. T03b: collect stable logical test IDs and VER targets, join exact pytest
   nodes and current JUnit with source SHA/runtime/scope checks. Explicit
   unknowns, no invented links. Unit negative cases for stale results,
   renamed tests, parameter identities and conflicting/missing IDs.
3. T03c: produce version-bound data and combined Box Pages page/index;
   validate automatic API synchronization and actual Hugo preview. Include
   no-evidence and historical scenarios. Measure overhead at cheap gates.
4. T06: extend to Hole and Shell, review assertions and fill real gaps,
   preserve qualification and owner boundaries; coordinate with modeling.
5. T05/T07/T08/T09: advisory impact, targeted ratchet, full verification
   views, and incremental migration after the pilot is accepted.

T01/T04 continue independently. No modeling step numbers are reserved.
No source or test change onto an already accepted snapshot; stage qualified
software into a compatible modeling step before combined exact-head
acceptance. No weakening of full gates. A design approval is not proof that
any implementation or publishing has been completed.

## Reviewed S85 pilot evidence and limits

Read actual source and assertions at dev
`84b660a9d8fe6f9395efd8960895653f5ddeac47` (S85 modeling source accepted
at f3fcb496). These are candidate semantic links from the superseded draft (the API#behavior labels are review shorthand, not proposed IDs), not generated verification
claims or approval to add new contracts. Preserve legacy nodes and assertions
until ownership changes are qualified. The table uses abbreviated test paths
for human review; the actual generated index must use full collected IDs.

| Candidate behavior | Existing proof to review/map | What this proof does not establish |
| --- | --- | --- |
| `primitives3d.box#dimensions` | `unit/test_box.py::test_box_intent` checks all three dimensions and normalized float types | Centered native geometry or symbolic behavior |
| `primitives3d.box#invalid-dimensions` | Same module, `test_invalid_dimensions` checks INVALID_DIMENSION for 2 owners × 3 axes × 8 inputs | A homogeneous frontend owner: Box and BoxIR cases are mixed |
| `primitives3d.box#centered-geometry` | `integration/backend/solidcraft/test_adapter_box.py::test_adapter_box_geometry` proves one closed body, independent 24000 mm³ and exact centered bounds | The public constructor path; test uses neutral IR |
| `primitives3d.box#symbolic-anchor` | `unit/test_parametric_placement.py::test_symbolic_center_retains_correct_initial_extent` and `native_legacy/test_parametric_placement_native.py::test_unmodified_consumer_bottom_box` | All native anchor combinations; latter verifies one bottom anchor across three independent saved edits |
| `primitives3d.hole-compose#order` | `unit/test_hole_composition.py::test_composed_seat_order_rotation_and_copy`, and `native_legacy/test_hole_composition_native.py::test_native_composed_seat_on_orthogonal_arms` | Direct standalone copy identity or arbitrary Boolean cutter patternability (#372 is separate) |
| `primitives3d.hole-rotate#pose` | `test_nonzero_pivot_and_mixed_axis_rotation` checks numerical entries, two directions and original pivot; orthogonal-arm native proof checks ordered native directions | Symbolic angles are explicitly unsupported by the current API, not an unimplemented mandatory coverage gap |
| `primitives3d.hole-copy#independent-identity` | Current composition test calls copy, rotate, at and repeated apply; compares six authored identities | Direct copy behavior: rotate/reposition and group application each independently generate fresh identities, so deleting identity renewal in copy could escape this assertion |
| `features.shell#symbolic-thickness` | `unit/frontend/test_shell.py::test_shell_preserves_source_and_symbolic_thickness`; `unit/backend/test_shell_binding.py::test_shell_binds_symbolic_thickness` | Exact serialized body/face IDs are not asserted by the backend unit despite its docstring |
| `features.shell#invalid-opening` / `#invalid-thickness` | Four invalid opening and three invalid thickness nodes in frontend shell module | Diagnostic code specificity; these tests currently assert only ForgeError |
| `features.shell#inward-wall` | `integration/backend/solidcraft/test_adapter_shell.py::test_adapter_shell_saved_edits[rect/round]` verifies independent annular volume, closed/name, save/reopen and edits | Exact inner/outer face provenance or separate per-face wall offset; those are not proven by a volume assertion |
| `features.shell#public-tray` | `integration/forge/test_public_shell.py::test_documented_shell_box` verifies example IR, closed/name, 22112 mm³ and saved/rendered evidence | Future Shell inner/outer face API (#327/S87) |
| `features.shell#impossible-wall` | `test_adapter_shell_impossible_thickness` rejects a 40 mm inward wall on an 80 × 50 × 30 mm box | A specific diagnostic or all geometric failure modes |

Concrete owner paths: public Box binds `frontend/primitives3d/box.py::Box.__init__`,
its independent validation belongs to `ir/primitives3d/box.py::BoxIR.__post_init__`.
Hole composition/copy/pose bind distinct members of
`frontend/primitives3d/hole.py::PlacedHole`; application also depends on
`frontend/primitives3d/shape.py::Shape.__add__` and HoleIR.
Shell binds `frontend/primitives3d/shape.py::Shape.shell` and lowers through
`ir/shape.py::ShellIR`, the shape translator and
`backend/solidcraft/commands/shell.py::ShellCommand`. Resolve public symbols
via existing bindings/Griffe; internal module references in this review are
candidates for explicit owner links, not a second registry.

**Parametrization rule:** a function-level marker applies to every collected
case. Do not mark a mixed Box/BoxIR or box/sphere/cylinder matrix as if every
case verified Box frontend behavior. For a mixed-responsibility test, either retain its explicitly scoped legacy
owner and verify both boundaries, as the T06 Box pilot does, or split it into
homogeneous logical tests with reviewed old-to-new node mapping and identical
input/assertion coverage. Use existing pytest case IDs where practical.
Avoid introducing per-case marker complexity until a real need remains.
The unsupported-hole-intent loop also groups eleven distinct rejection
scenarios into one pytest node; a future bounded refactor should expose
individual case IDs and exact diagnostics where established.

**Loader and evidence integration:** current `modeling_api.load_contract`
normalizes category/examples; `validate_bindings` checks operation IDs.
Load independent specification and verification sources separately; reuse
normalized API data, preserving existing YAML/JSON contracts and signatures. Reuse the JUnit identity normalization
already present in `native_parallel.verify_junit` (path/class/function plus
parameter ID); do not use the display-only concatenated name from
`pages/test_reports.py` as a stable logical ID. Separate explicit assertion
intent from observed execution and actual review. For T06, a missing copy or
face-binding assertion should become an honest gap or a small reviewed test
improvement, not a misleading metadata link.

