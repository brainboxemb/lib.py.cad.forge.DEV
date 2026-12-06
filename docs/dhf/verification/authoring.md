# Specification authoring and verification workflow

The functional specification is leading. Existing public API YAML remains the
canonical source for actual signatures, types, defaults and usage, automatically
included in the combined family reading view. Do not duplicate those definitions
in verification files. See [the architecture](../architecture/traceability.md).

## Engineering writing standard

Every functional SPEC clause shall use clear engineering English and state
one independently verifiable mandatory behavior. Use the same rule for
system requirements and backend-specific BKS clauses.

- Give each SPEC, BKS and VER an explicit concise title using the existing
  title field. Use meaningful reader-facing words, not an abbreviation
  inferred from an internal ID. The stable ID remains traceable.
- State the subject, the relevant conditions and the observable result.
  Use "shall" for mandatory behavior; reserve "may" for permitted choices.
- Separate successful operation, input domain, error handling and
  distinct placement or edit behavior when they require different proof.
- Use defined technical terms, units and a stated comparison rule.
  Reference a shared definition instead of repeating it inconsistently.
- Specify the diagnostic code and affected input for rejected requests
  where the public contract defines them.
- Keep the functional obligation independent of the CAD backend. Put
  native commands, algorithms and implementation choices in BKS or design.
- Keep IDs stable. Link meaningful parent REQ IDs and independent VER
  acceptance criteria. Do not invent a link or mark a result as passed
  because the implementation appears correct.
- Write the acceptance method and expected values before the test.
  Use the cheapest reliable verification layer. Record missing coverage
  explicitly rather than weakening the requirement or its proof.

Specific, measurable, achievable and relevant behavior is required. Delivery
dates belong in the plan or change acceptance, not in an enduring geometry
contract. A sentence using "shall" is not sufficient by itself.

### Shared terminology

| Term | Definition |
| --- | --- |
| Local coordinate system | Coordinate system in which an object's geometry is defined before placement. |
| Owning coordinate system | Coordinate system relative to which that object is placed. For an independent unplaced object this is the model coordinate system. |
| Bounds | Minimum and maximum coordinates of geometry along the stated Cartesian axes. |
| Anchor | A reference point selecting the minimum, midpoint or maximum of the bounds along each stated axis. |
| Literal dimension | A numerical length supplied directly, without a parameter dependency. |
| Symbolic dimension | A length expression retaining a dependency on one or more named model parameters. |
| Canonical length | A length expressed internally in millimeters; parameter display units may be converted. |
| Closed solid | A solid body with a closed boundary enclosing volume. |
| Acceptance tolerance | Maximum permitted difference between an independently expected value and a measured value for a stated verification. |

State a numeric comparison rule in the VER, including units and absolute
or relative tolerance as applicable. A tolerance used by one test is not a
general modeling limit. Do not invent a minimum feasible feature size or a
universal backend tolerance where none has been established. A valid input
domain does not guarantee that arbitrarily small geometry can be realized.

### Example: an independently verifiable obligation

**SPEC-BOX-ORIGIN:** Without an explicit anchor, the Box shall use its
geometric center as its local origin.

**Verification:** Evaluate an unplaced 60 × 40 × 10 mm Box. Compare
independently measured minimum (-30, -20, -5) mm and maximum (30, 20, 5) mm
with the stated bounds acceptance tolerance. This is separate from checking
invalid dimensions or parametric edits.

## Author in this order

1. Read the accepted change and existing public contract; choose or refine a
   functional SPEC ID in docs/dhf/specifications/<category>/<family>.yml.
   Link canonical API IDs in the family api list, optionally existing REQ IDs
   in each clause refines list.
2. Describe backend-specific implementation behavior in
   docs/dhf/specifications/backends/<backend>/<family>.yml. A BKS realizes one or
   more SPEC clauses; keep backend-dependent behavior out of common clauses.
3. Author verification criteria in docs/dhf/verification/<category>/<family>.yml.
   A VER verifies SPEC/API/BKS identities and declares the owner, method and
   independent acceptance criteria. One broad geometric result does not prove
   unrelated face identities or command parameters.
4. Choose the cheapest reliable test owner. Give the test an independent TEST
   ID and link only the criteria its assertions actually prove. The marker
   applies to every parameterized case. Example from the accepted Box pilot:

   ~~~python
   @pytest.mark.verifies("VER-BOX-NATIVE-GEOMETRY",
                         id="TEST-BOX-NATIVE-GEOMETRY")
   def test_adapter_box_geometry(native_backend):
       ...
   ~~~

   Keep the existing Given/When/Then descriptions, independent numerical
   expectations and explicit native lifecycle fixtures. For unproven criteria
   leave the VER unmapped; don't attach a marker merely to improve a count.
5. Run the existing qualification entrypoint. For a focused branch, use its
   build.yml and the normal selected layers; then full active-step qualification
   before acceptance. Old snapshots and unrelated tests remain unchanged.

## Inspect actual evidence

The runner generates build/<step>/docs/modeling.json and
docs/specifications.json, and tests/verification.json alongside actual JUnit
and model-selection files. The manifest identifies source SHA, step, mode and
gates. Do not equate example execution evidence with semantic test proof.
A source-only preview can show declarations but cannot report execution;
focused or dirty evidence is diagnostic, not permanent acceptance.

Install the qualification packages from the active root using the
[modules instructions](../../../modules/README.md), then run:

~~~sh
python -m forge_dev_tools --active-step
~~~

For advisory verification queries against retained evidence:

~~~sh
python -m forge_dev_tools.verification_impact \
  --evidence build/step0088 --id primitives3d.box

python -m forge_dev_tools.verification_delta \
  --baseline /path/to/retained/step0088 \
  --baseline-sha 0b9c1877f2238d093aa5161864de3a7c914bed23 \
  --candidate /path/to/candidate/step0089
~~~

The first gives explicit and family-advisory relationships; the second gives
ID-specific additions, removals, changed obligations and debt. Unknown
backend paths remain unknown until explicitly mapped. Neither authorizes test
selection, and no new gate has been enabled.

## Reading Pages

The existing Hugo renderer consumes version-bound evidence. The active lane
and each qualified step can render a family under specifications/; the
existing API Reference and cheatsheet retain their own routes. The matrix
summarizes VER targets, linked logical-test counts and observed case states;
the family details list stable TEST IDs, exact pytest node IDs and source/JUnit
links. Historical steps without these artifacts show no fabricated mappings.
Trusted renderer changes follow normal reviewed infrastructure delivery; see
[historical publication boundary](../../notes/archive/infrastructure/specification-pages-publication.md).
