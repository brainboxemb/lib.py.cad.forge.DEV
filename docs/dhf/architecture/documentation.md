# API documentation and discovery design

Status: change 0015 supersedes the original source-only modeling reference direction.

The normative modeling API lives in each snapshot's api/modeling/ category tree. One operation per YAML file, with typed parameters, defaults, units, descriptions, constraints and executable examples. api-bindings.yml links those stable operation IDs to the Python implementation. Griffe validates signatures and generates the separate developer reference. Modeling reference, cheatsheet and modeling.json are projections of the same public contract.

## Tool selection

[Griffe](https://mkdocstrings.github.io/griffe/) is used for source-based implementation validation and developer reference extraction. Test source-only mode with runtime dependencies absent. [Sphinx autodoc](https://www.sphinx-doc.org/en/master/usage/extensions/autodoc.html), [Napoleon](https://www.sphinx-doc.org/en/master/usage/extensions/napoleon.html) and autosummary are an alternative; conventional autodoc imports modules, which is a consideration for backend-free generation.

Do not pick a second website system solely to extract API data. Render Markdown for later Hugo/Hextra presentation, following shared site conventions. Generated output belongs in build evidence, not manually edited source.

## Documentation source ownership

The controlled product documents live in docs/dhf/ and the public API at
root api/. See [DHF document control](../README.md). Working notes and
proposals under docs/notes/ are not publication inputs. Generated
build/<step>/docs output is evidence, not an authored contract.

The reader-facing presentation uses the existing Hugo/Hextra site, keeping
API, cheatsheet, specifications and verification routes distinct. A Modeling
Guide indexes authored tasks at the same revision and links to the existing
family examples; it is not a second registry or duplicate source. Landing
navigation starts with reader intent, not the qualification step table. A readable
family page combines expected behavior, canonical API usage, backend
realization and observed verification; the detailed IDs and evidence remain
available without making them the main reading experience. Source paths and
historical evidence must remain revision-bound. Change 0188 owns the visual
redesign; live publication uses the reviewed trusted renderer.

## Ownership and linkage

| Data | Authoritative source |
| --- | --- |
| Public modeling names, signatures, types, descriptions | Hierarchical API contract |
| Concept membership | Category hierarchy in API contract |
| Example source | Inline contract code or referenced executable example |
| IR operation | Actual generated IR evidence |
| Backend execution | Actual instrumented request/result from backend test |
| Supported backend/step | Observed capability with provenance; distinguish not tested, not supported, failed and verified |

Proposed linkage: stable concept key (e.g. primitives.box), public qualified symbol, example ID, IR operation ID and execution correlation ID. A documentation join links these without asserting that one API call always maps to one backend action. Do not add runtime decorators just for documentation if static extraction suffices.

S1 generates API JSON, Markdown reference and concept overview, with links to source and example IR. S2 extends the overview with actual backend traces and verified geometry. Example output may contain backend request details but neutral API docs must not duplicate backend commands. Record step and source commit for provenance; keep private or sensitive runtime data out of publication.

## Future MCP and skills

Forge owns API metadata and modeling guidance. An MCP adapter consumes version-compatible public discovery and execution contracts. Skills provide modeling strategy and tested examples; generate/check symbol references from the same API inventory. No MCP server or skill framework is introduced in S1.

S1 examples are user-owned model.py files executed by the engine's public loader. The generated IR evidence comes from the actual engine CLI. The engine entry point is documented separately from the modeling API.

## Readable operation definitions (change 0017)

S5 adds summary, detailed paragraph description and concrete usage snippets.
Full executable examples and independent expected-ir.yml fixtures remain
separate. Reference renders usage; cheatsheet uses summary and first usage.
Historical inline examples and expectations remain supported.
