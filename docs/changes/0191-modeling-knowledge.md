# Change 0191 — Version-bound Forge modeling knowledge (S96, #339)

Status: proposal for maintainer approval; not implementation or an accepted
S96 step. S95 source 1597f3dd5772375eb880a06a366954407173b295 has
merged; permanent qualification/archive 47510112745 is still required.
This proposal supersedes the older design-only #340, retaining its evidence
and the existing Forge-owned knowledge decisions. Do not start dependent
implementation until S95 has been archived and this scope approved.
Coordinate path/layout changes with #458 and rendering with #456; this
change does not introduce a second documentation authority.

## Need and evidence

REQ-005, 018–021, 025–026. The actual Remote Codex mounting-plate
acceptance guessed forge.box, forge.cylinder, Shape.cut, translate and an
invented result variable because release-matched authoring knowledge was
not available. Model intent was correct; the missing API grounding belongs
upstream, not in agent-specific prompts or a parallel MCP registry.

Immutable S94 evidence build 8d2c2286088666e0aae9e5f70ebec8af024960ec,
source 20199281e7d68dc9833647116fd748861955ae89:
- docs/modeling.json blob 846807a20b71f2a11eea739cf78a5684b0fc6000,
  schema 1, 126 operations, nine geometry types, 148 usage entries,
  130 distinct example files, 962810 characters.
- docs/api.json blob f9269aaa69a65b1328e4e011b991924779b78b6b,
  122 developer symbols. 105 operation rows have observed native evidence,
  21 do not; this is not a blanket capability assertion.
- 17 unqualified operation names are ambiguous, including at (6),
  move and copy (5 each), rotate and feature (4 each).
- Existing source contracts, bindings, examples and Griffe validation
  already provide the essential authoring vocabulary. The developer
  signature renderer omits default values, positional-only and
  keyword-only markers, variadic markers and bound cls handling.
  Geometry dataclass constructor rendering also includes ClassVars
  (Edges.VERTICAL/HORIZONTAL/ALL) and properties
  (Reference.is_extrusion_datum), incorrectly representing actual calls.

Production precedent: pinned 538faa7e999b5b40c111d1a7c105bbceb15c7ce5
cadlib/src/scpf/agent/knowledge.py and resources/index.json provide
index/read/api_index/api_lookup, release identity, bounded path allowlist,
reviewed public members and signature fingerprint. Reuse the discovery
principles, not the handwritten SCPF API registry, runtime imports, or
SCPF-specific examples. Forge DEV already has a more authoritative
source-based contract. Consumer transport and static/runtime validation
remain Remote/MCP/Runtime responsibilities.

## Proposed contract and ownership

1. Keep api/modeling/*.yml, api-bindings.yml, source signatures and actual
   examples as the only authoritative authoring records. Continue
   publishing existing docs/modeling.json schema 1 and developer api.json.
   No parallel authored API catalog, duplicate example corpus, new CAD
   package dependency, MCP server or model language.
2. Maintain one concise source skill at skills/forge-modeling/SKILL.md.
   Its release-matched copy is published with the generated evidence.
   Teach the authoring workflow, naming/units, independent parameters vs
   derived expressions, root collection, primitive/profile/Boolean intent,
   face-relative holes, pattern/edge selection and diagnostics. Link to
   stable operation IDs and existing executable example paths rather than
   reproducing a second signature table. Do not teach unqualified sheet
   metal, assembly joints, TaperedBox or other future APIs.
3. Publish one small docs/agent/manifest.json plus
   docs/agent/SKILL.md in the existing step evidence. Proposed manifest
   schema 1: step, source_sha, skill name/path, modeling schema and
   relative paths with SHA-256 digests of the exact modeling.json,
   api.json and skill bytes. Use source_sha already owned by run_step;
   do not invent a build commit before publication or include the manifest
   in its own digest. Bind the actual immutable build commit and check the
   accepted step manifest at consumer packaging time. A focused preview
   is not an accepted bundle. The existing qualification manifest remains
   authoritative for gates/result/source; don't duplicate those outcomes.
4. Consumers can index the local immutable modeling artifact; no need to
   publish a second JSON API registry initially. Exact operation ID or
   owner-qualified symbol resolves a contract; ambiguous short names return
   choices, unknown names remain unknown. Compact discovery can project
   category, stable ID, public name/owner, summary, overloads and evidence
   status. Expected IR and traces are optional evidence, not default agent
   prompt content. A consumer that needs further data may request an
   additive projection derived from the same authoritative artifacts.
5. Repair signature display using the already extracted Griffe parameter
   kind and default, distinguish missing default from literal None, omit
   bound self/cls only for actual bound receiver methods, preserve all
   overloads. For dataclasses distinguish real init fields from ClassVar,
   init=False and properties, preserve default/keyword-only semantics.
   Do not expose developer internals as authoring recommendations. Exact
   source constructor metadata may be informative while factories and
   existing geometry usage remain preferred. Preserve existing schema
   fields; additive structured metadata only when demonstrably needed.
   Geometry values and properties must not be inferred as callable methods.
6. Audit inherited current-source authoring notes: current cut.yml still
   calls its restriction the S6 implementation; the one-surviving-body
   boundary is still real, but S95 also supports one targeted finite cut
   from a bounded detached multi-region sketch. Update descriptions
   accurately and retain all actual unsupported-case diagnostics. Refresh
   model-authoring.md from S88 to the qualified current baseline and link
   to the versioned skill. Historical snapshots stay unchanged.

## Implementation and qualification checkpoints (after approval)

A. Source-only reproduction of signature faults in tools/tests/test_documentation.py
   and existing modeling contract tests; test positional-only, optional
   positional/keyword, required/default keyword-only, *args/**kwargs,
   class/static/instance methods, dataclass defaults, ClassVar,
   init=False and read-only property. Check exact Edges.between keyword-only
   faces=None and valid AxisLine/Edges/Reference constructor metadata.
   Retain existing static extraction (no CAD imports) and historical
   fixture compatibility. Reuse existing renderer rather than a second
   AST parser or new runtime introspection system.

B. Write concise skill with checked operation IDs and example paths.
   Validate declared references against load_contract/load_geometry_contract
   and bindings; invalid references, unknown/missing examples, unsupported
   public methods and stale source/example identity must fail. Preserve
   existing source-only vs observed-evidence tests; do not make heuristic
   parsing of arbitrary Markdown a new normative API validation system.
   Use a simple explicit reference inventory in skill metadata if required.
   No handwritten duplicated list of every API symbol.

C. Generate manifest from exact existing bytes after api_generate, using
   runner's explicit source_sha (not a branch guess or a Git operation in
   the pure generator). Verify paths stay in expected bundle, step and
   source identity agree, SHA-256 values match, deterministic serialization
   and identical skill bytes. Existing docs_cli may still run source-only
   without producing an accepted artifact; require bundle only for the new
   snapshot that owns the skill. No changes to historical evidence,
   schema/verification gate policy, native test counts or software archive.

D. Cheap gates first (format, lint, types, unit, static API/skill and docs
   contract). Use existing executable model examples and full ordinary
   native qualification, not a second CAD suite for unchanged operations.
   Confirm accepted build and archive carry matching source and manifest;
   preserve independent Pages, DHF and test-track ownership. Verify
   permanent accepted identity before handoff.

E. Consumer handoff: exact immutable evidence identity, three manifest
   file digests, example source and lookup contract, separation of upstream
   native evidence from current WASM/Remote backend capability. Consumer
   can independently test Box, Hole.on, Shape.rectangular_pattern,
   booleans.cut, Edges.between, ambiguous move, unknown forge.box/Shape.cut,
   known invalid vs dynamic uncertain validation, and actual new Codex
   authoring followed by validation. Real agent/Windows acceptance is
   separate from upstream qualification. No external repository writes
   in this change.

## Scope / review decision

Approve the versioned Forge-owned skill, minimal digest manifest and
correction of existing signature/authoring projections, with no additional
public CAD API or new backend architecture. Keep S97–S101 roadmap order
and consumer blocker repairs independent; #435/#436/#349/#210/#450 remain
open. Do not combine DHF/Pages refactoring or speculative registry work
with this implementation. The exact manifest layout is proposed for
review, not yet a released schema.
