"""Translate supported planar material and extent into native extrusion intent."""

import math
from dataclasses import dataclass, replace

from forge.backend.solidcraft.commands.extrude import ExtrudeCommand
from forge.backend.solidcraft.translators.datum import (
    CardinalDatumPlan,
    plan_cardinal_datum,
    plan_extrusion_datum,
)
from forge.backend.solidcraft.translators.parameters import native_scalar
from forge.ir.dimensions import literal_dimension
from forge.ir.extrude import ExtrudeIR
from forge.ir.profile_selection import (
    PatternProfileSelectionIR,
    PointProfileSelectionIR,
)
from forge.ir.scalar import ScalarIR, add_scalar
from forge.ir.shape import Face, Reference
from forge.ir.sketch import (
    Boolean2DIR,
    Circle2DIR,
    ProfileIR,
    ProfileMoveIR,
    Rectangle2DIR,
    SketchEntityIR,
    SketchIR,
    Text2DIR,
)
from forge.shared.diagnostics import ForgeError
from forge.shared.geometry.direction import Direction
from forge.shared.geometry.plane import Plane

Entity = SketchEntityIR


@dataclass(frozen=True)
class ExtrudePlan:
    """One sketch dependency and selection of authored outer boundaries."""

    sketch: SketchIR
    command: ExtrudeCommand
    selected: tuple[int, ...] = ()
    pattern_selection: PatternProfileSelectionIR | None = None
    datum: CardinalDatumPlan | None = None


class ExtrudeTranslator:
    """Preserve native sketch/extrude history without a planar kernel."""

    def translate(self, intent: ExtrudeIR, name: str = "Profile") -> ExtrudePlan:
        """Plan a supported extrusion before executing any native commands."""
        source = intent.source
        if isinstance(source, SketchIR):
            sketch = source
            selected: tuple[int, ...] = ()
        else:
            entities, selected = self._material(source)
            sketch = SketchIR(name, Plane.XY, entities)
        if not sketch.entities:
            raise _unsupported()
        if any(isinstance(entity, Text2DIR) for entity in sketch.entities) and (
            len(sketch.entities) != 1
            or sketch.patterns
            or not isinstance(sketch.plane, Face)
            or intent.through_all
            or intent.profiles is not None
            or intent.direction is Direction.BOTH
            or isinstance(intent.distance, tuple)
        ):
            raise ForgeError(
                "BACKEND_UNSUPPORTED_OPERATION",
                "Text requires finite attached extrusion of one text entity.",
                "backend_translation",
            )
        if intent.through_all:
            command = ExtrudeCommand(None, "negative", through_all=True)
        elif isinstance(intent.distance, ScalarIR):
            direction = (
                "symmetric"
                if intent.direction is Direction.BOTH
                else "negative"
                if intent.direction is Direction.NEGATIVE
                else "positive"
            )
            command = ExtrudeCommand(native_scalar(intent.distance), direction)
        else:
            lower, upper = intent.bounds()
            if intent.direction is Direction.BOTH:
                command = ExtrudeCommand(upper - lower, "symmetric")
            elif lower == 0:
                command = ExtrudeCommand(upper, "positive")
            elif upper == 0:
                command = ExtrudeCommand(-lower, "negative")
            else:
                command = ExtrudeCommand(upper, "positive", -lower)
        if intent.taper_deg != 0:
            command = replace(command, taper=native_scalar(intent.taper_deg, "deg"))
        pattern_selection = None
        if isinstance(intent.profiles, PointProfileSelectionIR):
            command = replace(command, points=intent.profiles.points)
        elif isinstance(intent.profiles, PatternProfileSelectionIR):
            pattern_selection = intent.profiles
        elif sketch.patterns:
            command = replace(command, all_profiles=True)
        datum = None
        if isinstance(sketch.plane, Reference):
            if intent.through_all:
                datum = plan_cardinal_datum(sketch.plane)
            elif sketch.plane.is_extrusion_datum:
                datum = plan_extrusion_datum(sketch.plane)
        return ExtrudePlan(sketch, command, selected, pattern_selection, datum)

    def _material(
        self, source: ProfileIR
    ) -> tuple[tuple[Entity, ...], tuple[int, ...]]:
        if isinstance(source, Boolean2DIR):
            left, right = _entity(source.left), _entity(source.right)
            if _contains(left, right):
                outer, inner = 0, 1
            elif _contains(right, left):
                outer, inner = 1, 0
            else:
                raise _unsupported()
            selected: tuple[int, ...]
            if source.operation == "cut":
                if outer != 0:
                    raise _unsupported()
                selected = (outer,)
            elif source.operation == "intersect":
                selected = (inner,)
            else:
                selected = (outer, inner)
            return (left, right), selected
        return (_entity(source),), ()


def _entity(source: ProfileIR) -> Entity:
    if isinstance(source, SketchEntityIR):
        return source
    if isinstance(source, ProfileMoveIR):
        entity = _entity(source.source)
        x, y = entity.position
        dx, dy = source.offset
        return replace(entity, position=(add_scalar(x, dx), add_scalar(y, dy)))
    raise _unsupported()


def _contains(outer: Entity, inner: Entity) -> bool:
    """Require literal topology for this bounded planar Boolean lowering."""
    try:
        return _literal_contains(outer, inner)
    except ForgeError as error:
        if error.code != "SYMBOLIC_GEOMETRY_UNSUPPORTED":
            raise
        raise ForgeError(
            "BACKEND_UNSUPPORTED_OPERATION",
            "Symbolic 2D Boolean containment is not qualified; use native sketch profiles.",
            "backend_translation",
        ) from error


def _literal_contains(outer: Entity, inner: Entity) -> bool:
    """Recognize strict containment for the current two primitive families."""
    if not isinstance(outer, (Circle2DIR, Rectangle2DIR)) or not isinstance(
        inner, (Circle2DIR, Rectangle2DIR)
    ):
        raise _unsupported()
    dx = abs(
        literal_dimension(outer.position[0]) - literal_dimension(inner.position[0])
    )
    dy = abs(
        literal_dimension(outer.position[1]) - literal_dimension(inner.position[1])
    )
    if isinstance(outer, Rectangle2DIR):
        hx, hy = (
            (
                literal_dimension(inner.length) / 2,
                literal_dimension(inner.width) / 2,
            )
            if isinstance(inner, Rectangle2DIR)
            else (literal_dimension(inner.diameter) / 2,) * 2
        )
        return (
            dx + hx < literal_dimension(outer.length) / 2
            and dy + hy < literal_dimension(outer.width) / 2
        )
    if isinstance(inner, Rectangle2DIR):
        return (
            math.hypot(
                dx + literal_dimension(inner.length) / 2,
                dy + literal_dimension(inner.width) / 2,
            )
            < literal_dimension(outer.diameter) / 2
        )
    return (
        math.hypot(dx, dy) + literal_dimension(inner.diameter) / 2
        < literal_dimension(outer.diameter) / 2
    )


def _unsupported() -> ForgeError:
    return ForgeError(
        "BACKEND_UNSUPPORTED_OPERATION",
        "Extrusion requires a nonempty sketch, primitive or strictly nested profiles.",
        "backend_translation",
    )
