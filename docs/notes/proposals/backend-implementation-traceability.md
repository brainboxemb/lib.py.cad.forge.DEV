# T05 follow-up — backend implementation traceability

Status: design proposal only, #374. The qualified #392 impact query deliberately
leaves unmapped backend source paths unknown. The existing public API YAML and
api-bindings.yml must remain unchanged. No new schema or CI selection is
implemented here.

## Proposed relation

The backend specification is the right owner of the explicit relation to
implementation. Extend a BKS record with an optional implementation list of
fully qualified Python symbols. Use the existing source introspection approach
(Griffe or a precise AST resolver for internal methods) to resolve source paths
and line ranges at the selected revision. Author symbols once, not file paths
plus duplicated signatures plus manually maintained line numbers.

Example, using actual S88 source:

~~~yaml
- id: BKS-SC-BOX-PLACEMENT
  realizes: [SPEC-BOX-GEOMETRY, SPEC-BOX-ANCHOR]
  statement: Map Forge bounds datum to native corner/center placement.
  implementation:
    - forge.backend.solidcraft.translators.primitives3d.box.BoxTranslator.translate
    - forge.backend.solidcraft.commands.box.BoxCommand.to_dict
~~~

Existing frontend API binding remains the separate source of API→frontend
implementation relationships. BKS links are explicit claimed implementation
ownership, not proof that every line or caller is covered. The same source
symbol can realize several BKS clauses, and one clause can span several owners.
No separate dependency registry is needed.

## Concrete pilot from accepted S88

| BKS | Reviewed source symbols (candidate links) |
| --- | --- |
| BKS-SC-BOX-PLACEMENT | BoxTranslator.translate; BoxCommand.to_dict |
| BKS-SC-HOLE-ORDERED-NATIVE | ShapeTranslator._realize_geometry (HoleIR branch); _hole_options; HoleCommand.to_dict; SolidCraftBackend._execute_solids |
| BKS-SC-SHELL-PARAMETERS | ShapeTranslator._realize_geometry (ShellIR branch); ShellCommand.bind; ShellCommand.bind_faces; ShellCommand.to_dict; SolidCraftBackend._execute_solids |
| BKS-SC-SHELL-LINEAGE | observe_shell_faces; shell_face_name; SolidCraftBackend._execute_solids; SolidCraftBackend._select_face |

Exact modules: forge.backend.solidcraft.translators.shape,
forge.backend.solidcraft.commands.hole, forge.backend.solidcraft.commands.shell,
forge.backend.solidcraft.shell_faces, forge.backend.solidcraft.backend.
Shared functions such as _realize_geometry and _execute_solids intentionally
associate several BKS clauses; an impact query on those functions must not
narrow the result to one operation. This is not a request to reorganize
production code to make mapping convenient.

## Acceptance if approved

1. Validate optional symbol list, uniqueness per clause, existence and backend
   namespace. Resolve from the exact selected source without executing CAD.
   Unknown symbol or incorrect owner is an explicit validation error.
2. Emit generated backend implementation links in specifications.json and the
   combined family page; leave standalone public API untouched.
3. Extend T05 impact graph with exact path/symbol→BKS→VER→TEST links.
   Include shared functions and unknown paths; preserve explicit vs advisory
   relations and provenance. Existing #201 model collection dependency hints
   remain separately labeled coarse selection context, not verification links.
4. Qualify Box/Hole/Shell pilot at static/tooling level, inspect generated
   Pages against same source; use normal full gate when staged in a milestone.
5. No call-graph/dependency-closure inference and no automatic skipping.
   The future T07 ratchet only protects explicit reviewed links.

Review question: approve optional backend implementation symbol links on the
existing BKS records, rather than a separate second binding registry? This is
the next architecture decision after the first specification pilot.
