# Change 0070 — Dimensioned constants (S47 preparation)

Status: maintainer approved 2026-12-02 (#176). Implementation follows S46 acceptance.

The exact consumer intent is `PITCH_MM = 100`, then `cadmath.floor(length_mm / PITCH_MM)` and pattern spacing `PITCH_MM`. The uppercase value is a non-editable dimensional constant, not a native user parameter. Existing suffix vocabulary is recognized case-insensitively. Unsuffixed uppercase names retain ordinary Python values.

## Ownership and design

The source parser currently excludes uppercase names from parameter_candidates. The preprocessor wraps only direct module assignments and does not traverse ordinary functions or classes. A distinct narrow constant-binding path must preserve suffix information before scalar arithmetic; changing _unit_from_name alone cannot restore the lost intent. Keep ordinary module/source and root parameter semantics unchanged. Review explicitly selected function root and component root bindings separately; don't silently turn every class attribute into a parameter.

Represent a dimension-bearing literal with a typed neutral scalar node carrying authored value and display unit; reuse the existing canonical unit conversion rules (mm/deg/unitless). Evaluate via num() in canonical units without recording a user-parameter dependency. Unit hint and dimensional validation recognize the literal's actual role, including equal-dimension division to a dimensionless count. Native translator renders the original unit-bearing literal inside expressions, but translate_parameters never emits an AddParameterCommand for a constant. Unannotated numbers keep the existing contextual literal semantics. Do not guess dimensions from identifier fragments that are not recognized suffixes. Explicitly document supported declaration scopes; avoid widening AST rewriting beyond the existing trusted authoring pipeline.

## Qualification

- Exact flat script: PITCH_MM=100, length_mm=250, count=cadmath.floor(length_mm/PITCH_MM), native count 2; change length to 350/1000 after save/reopen, counts 3/10; literal pitch spacing stays 100.
- PITCH_CM=10, PITCH_IN, angular constants and existing unitless suffixes: canonical num(), arithmetic, unit conflict, explicit parameter declaration value, correct rendered units. No user parameter named PITCH_MM or artificial proxy declaration.
- Unsuffixed uppercase integers remain valid in ordinary Python range/sequence operations. No bool conversion; internal underscore names unaffected. Existing automatic parameter/root/OO tests unchanged.
- Distinguish invalid dimensional arithmetic at model_definition from unsupported native lowering. Include source/IR/unit tests, native parameter table and geometry evidence. Actual mounting rail #175 remains S50 acceptance after straight/curved slots.
