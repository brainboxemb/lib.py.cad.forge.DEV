# Specification authoring and verification workflow

The functional specification is leading. Existing public API YAML remains the
canonical source for actual signatures, types, defaults and usage, automatically
included in the combined family reading view. Do not duplicate those definitions
in verification files. See [the architecture](../architecture/traceability.md).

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

Existing local entrypoint (from the active root):

~~~sh
python -m pip install ./tools
python -m forge_dev_tools --active-step
~~~

After the corresponding independently qualified tools are integrated:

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
[historical publication boundary](../history/design/specification-pages-publication.md).
