"""Scoped authoring of one native-independent sketch."""

from __future__ import annotations

from contextvars import ContextVar, Token
from dataclasses import dataclass, replace
from types import TracebackType
from typing import TYPE_CHECKING

from forge.frontend.authoring import register, require_owned
from forge.frontend.axis_line import AxisLine
from forge.frontend.parameters import Scalar, dimension_value
from forge.frontend.primitives3d.shape import Shape
from forge.ir.extrude import ExtrudeIR
from forge.ir.profile_selection import (
    PatternProfileSelectionIR,
    PointProfileSelectionIR,
    ProfileSelectionIR,
)
from forge.ir.revolve import RevolveIR
from forge.ir.scalar import ScalarIR, add_scalar
from forge.ir.shape import Face, Reference, ShapeIR
from forge.ir.sketch import SketchEntityIR, SketchIR
from forge.ir.sketch_pattern import (
    CircularPatternIR,
    PatternSourceIR,
    RectangularPatternIR,
    SketchMirrorIR,
    SketchOperationIR,
)
from forge.shared.diagnostics import ForgeError
from forge.shared.geometry.axis import Axis
from forge.shared.geometry.direction import Direction
from forge.shared.geometry.plane import Plane
from forge.shared.geometry.vector import Vector

if TYPE_CHECKING:
    from forge.frontend.primitives2d.shape import Shape2D


_ACTIVE: ContextVar[Sketch | None] = ContextVar("active_sketch", default=None)


class Sketch:
    """Collect ordered 2D entities in a single authoring context."""

    def __init__(
        self,
        name: str = "Sketch",
        plane: Plane | Reference | Face = Plane.XY,
        *,
        offset: Scalar = 0,
        origin: tuple[Scalar, Scalar, Scalar] | None = None,
        rotation: tuple[float, float, float] | None = None,
    ) -> None:
        """Create a named sketch on a plane, object datum or native face.

        Args:
            name: User-facing sketch name.
            plane: Local coordinate plane.
            offset: Signed length along a standard plane normal.
            origin: Explicit owner-local XYZ coordinates in mm.
            rotation: Fixed owner-axis XYZ rotation in degrees, applied X, Y, Z.
        """
        self._offset = dimension_value(offset)
        self._origin: (
            tuple[float | ScalarIR, float | ScalarIR, float | ScalarIR] | None
        ) = None
        if origin is not None:
            if not isinstance(origin, tuple) or len(origin) != 3:
                raise ForgeError(
                    "INVALID_SKETCH", "Expected an XYZ origin.", "model_definition"
                )
            x, y, z = origin
            self._origin = (dimension_value(x), dimension_value(y), dimension_value(z))
        self._rotation = rotation
        SketchIR(
            name, plane, (), offset=self._offset, origin=self._origin, rotation=rotation
        )
        if isinstance(plane, (Reference, Face)):
            require_owned(plane.owner)
        self._name = name
        self._plane = plane
        self._entities: list[SketchEntityIR] = []
        self._patterns: list[SketchOperationIR] = []
        self._intent: SketchIR | None = None
        self._token: Token[Sketch | None] | None = None
        self._used = False

    def __enter__(self) -> Sketch:
        """Start the single authoring scope."""
        if self._used or _ACTIVE.get() is not None:
            raise _scope_error("Nested or reused Sketch context.")
        if isinstance(self._plane, (Reference, Face)):
            require_owned(self._plane.owner)
        self._used = True
        self._token = _ACTIVE.set(self)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Freeze only a successfully completed sketch; restore scope."""
        assert self._token is not None
        try:
            if exc_type is None:
                self._intent = SketchIR(
                    self._name,
                    self._plane,
                    tuple(self._entities),
                    tuple(self._patterns),
                    self._offset,
                    self._origin,
                    self._rotation,
                )
                register(self)
        finally:
            _ACTIVE.reset(self._token)
            self._token = None

    def to_ir(self) -> SketchIR:
        """Return the completed immutable sketch.

        Raises:
            ForgeError: The context has not successfully completed.
        """
        if self._intent is None:
            raise _scope_error("Complete the Sketch context first.")
        return self._intent

    def extrude(
        self,
        distance: Scalar | tuple[float, float] | None = None,
        *,
        through_all: bool = False,
        dir: Direction | None = None,
        name: str | None = None,
        profiles: list[tuple[float, float]] | SketchProfileSelection | None = None,
        taper_deg: Scalar = 0,
    ) -> Shape:
        """Extrude this completed planar source into a solid.

        Args:
            distance: Signed length or independent signed extent bounds in mm.
            through_all: Deferred through extent for a same-source subtraction.
            dir: Optional explicit direction; BOTH means total thickness.
            name: Optional authored body name.
            profiles: Exact closed regions containing local XY points, or an
                owner-local grid selection.
            taper_deg: Signed draft angle in degrees; positive expands away
                from the start plane. Nonzero taper requires a finite one-sided
                rectangle or circle without pattern or region selection.

        Returns:
            An extrusion Shape, or a deferred through-all tool for subtraction.
        """
        require_owned(self)
        if through_all and name is not None:
            raise ForgeError(
                "INVALID_EXTRUDE",
                "A through-all tool cannot have a name.",
                "model_definition",
            )
        extent = (
            distance
            if distance is None or isinstance(distance, tuple)
            else dimension_value(distance)
        )
        selection: ProfileSelectionIR | None = None
        if isinstance(profiles, SketchProfileSelection):
            if profiles._owner is not self:
                raise _scope_error("Profile selection belongs to another Sketch.")
            selection = profiles._intent
        elif profiles is not None:
            if not isinstance(profiles, list):
                raise _scope_error(
                    "Expected a list of profile points or grid selection."
                )
            selection = PointProfileSelectionIR(tuple(profiles))
        result = Shape(
            ShapeIR(
                ExtrudeIR(
                    self.to_ir(),
                    extent,
                    dir,
                    through_all,
                    selection,
                    dimension_value(taper_deg),
                ),
                name=name,
            )
        )
        register(result, self)
        return result

    def revolve(
        self,
        *,
        axis: Axis | AxisLine,
        angle: Scalar = 360,
        sym: bool = False,
        name: str | None = None,
    ) -> Shape:
        """Create an exact native revolve from a completed closed profile.

        Args:
            axis: Coplanar principal axis or explicit owner-local AxisLine.
            angle: Positive sweep in degrees, at most 360; may be symbolic.
            sym: Split the total sweep equally either side of the sketch.
            name: Optional name of a new standalone body.

        Returns:
            A Shape, usable directly in an explicit join or cut.
        """
        require_owned(self)
        line = AxisLine(axis) if isinstance(axis, Axis) else axis
        if not isinstance(line, AxisLine):
            raise ForgeError(
                "INVALID_REVOLVE", "Expected Axis or AxisLine.", "model_definition"
            )
        result = Shape(
            ShapeIR(
                RevolveIR(self.to_ir(), line._intent, dimension_value(angle), sym),
                name=name,
            )
        )
        register(result, self)
        return result

    def linear_pattern(
        self,
        source: Shape2D | SketchPattern,
        *,
        count: Scalar,
        spacing: Scalar,
        direction: Axis | Vector = Axis.X,
        alignment: str = "start",
        reversed: bool = False,
    ) -> SketchPattern:
        """Repeat sketch geometry along one local in-plane direction.

        Args:
            source: Earlier geometry in this Sketch.
            count: Original-inclusive number of instances.
            spacing: Distance between adjacent instances in mm.
            direction: Local Axis.X, Axis.Y or nonzero planar Vector.
            alignment: Start, center or end position of the original.
            reversed: Reverse the direction.

        Returns:
            Handle to the associative row and its original source.
        """
        operation = RectangularPatternIR(
            self._pattern_source(source),
            dimension_value(count),
            dimension_value(spacing),
            1,
            None,
            _pattern_direction(direction),
            None,
            alignment,
            "start",
            reversed,
            False,
        )
        return self._add_pattern(operation)

    def rectangular_pattern(
        self,
        source: Shape2D | SketchPattern,
        *,
        count: tuple[Scalar, Scalar],
        spacing: Scalar | tuple[Scalar, Scalar],
        alignment: str | tuple[str, str] = "start",
        reversed: bool | tuple[bool, bool] = False,
        suppress: list[tuple[int, int]] | None = None,
    ) -> SketchPattern:
        """Repeat geometry along the two orthogonal local sketch axes.

        Args:
            source: Earlier geometry in this Sketch.
            count: Original-inclusive counts along local X and Y.
            spacing: Shared pitch or (X pitch, Y pitch) in mm.
            alignment: Shared alignment or (X alignment, Y alignment).
            reversed: Shared reversal or (X reversal, Y reversal).
            suppress: Initial generated circle positions to omit, by (i, j).

        Returns:
            Handle to the associative grid and its original source.
        """
        if not isinstance(count, tuple) or len(count) != 2:
            raise _scope_error("Expected count=(nx, ny); use linear_pattern for a row.")
        pitch = spacing if isinstance(spacing, tuple) else (spacing, None)
        align = alignment if isinstance(alignment, tuple) else (alignment, alignment)
        reverse = reversed if isinstance(reversed, tuple) else (reversed, reversed)
        if (
            len(pitch) != 2
            or len(align) != 2
            or len(reverse) != 2
            or (isinstance(spacing, tuple) and spacing[1] is None)
        ):
            raise _scope_error("Expected two values for each rectangular pattern pair.")
        operation = RectangularPatternIR(
            self._pattern_source(source),
            dimension_value(count[0]),
            dimension_value(pitch[0]),
            dimension_value(count[1]),
            None if pitch[1] is None else dimension_value(pitch[1]),
            (1, 0),
            None,
            align[0],
            align[1],
            reverse[0],
            reverse[1],
            () if suppress is None else tuple(suppress),
        )
        return self._add_pattern(operation)

    def circular_pattern(
        self,
        source: Shape2D | SketchPattern,
        *,
        count: Scalar,
        center: tuple[float, float] | None = None,
        angle: Scalar = 360,
        alignment: str = "start",
        reversed: bool = False,
    ) -> SketchPattern:
        """Repeat sketch geometry around a fixed local center."""
        operation = CircularPatternIR(
            self._pattern_source(source),
            dimension_value(count),
            (0, 0) if center is None else center,
            dimension_value(angle),
            alignment,
            reversed,
        )
        return self._add_pattern(operation)

    def mirror(self, source: Shape2D | SketchPattern, axis: Axis) -> SketchPattern:
        """Return only native reflected copies across a local X or Y axis."""
        if not isinstance(axis, Axis):
            raise _scope_error("Sketch mirror requires Axis.X or Axis.Y.")
        return self._add_pattern(
            SketchMirrorIR(self._pattern_source(source), axis.value)
        )

    def _pattern_source(self, source: Shape2D | SketchPattern) -> PatternSourceIR:
        from forge.frontend.primitives2d.shape import Shape2D

        if _ACTIVE.get() is not self:
            raise _scope_error("Patterns must be authored inside the owning Sketch.")
        if isinstance(source, SketchPattern):
            if source._owner is self and 0 <= source._index < len(self._patterns):
                return PatternSourceIR(source._index, True)
        elif isinstance(source, Shape2D) and source._owner is self:
            assert source._index is not None
            return PatternSourceIR(source._index)
        raise _scope_error("Pattern source must belong to this Sketch.")

    def _add_pattern(self, operation: SketchOperationIR) -> SketchPattern:
        self._patterns.append(operation)
        return SketchPattern(self, len(self._patterns) - 1)

    def _append(self, entity: SketchEntityIR) -> int:
        self._entities.append(entity)
        return len(self._entities) - 1

    def _replace_entity(self, index: int, entity: SketchEntityIR) -> None:
        if _ACTIVE.get() is not self:
            raise _scope_error("Entity can only change in its active owner Sketch.")
        self._entities[index] = entity

    def _move(
        self, index: int, x: float | ScalarIR, y: float | ScalarIR
    ) -> SketchEntityIR:
        if _ACTIVE.get() is not self:
            raise _scope_error("Entity can only move in its active owner Sketch.")
        if (
            isinstance(x, bool)
            or isinstance(y, bool)
            or not isinstance(x, (int, float, ScalarIR))
            or not isinstance(y, (int, float, ScalarIR))
        ):
            raise ForgeError(
                "INVALID_TRANSLATION",
                "Expected numeric XY offsets.",
                "model_definition",
            )
        entity = self._entities[index]
        px, py = entity.position
        self._entities[index] = replace(
            entity, position=(add_scalar(px, x), add_scalar(py, y))
        )
        return self._entities[index]


@dataclass(frozen=True, eq=False)
class SketchPattern:
    """Handle for repeated source-inclusive or mirror-copy sketch curves."""

    _owner: Sketch
    _index: int

    def select(self, indices: list[tuple[int, int]]) -> SketchProfileSelection:
        """Select initial normal grid positions for extrusion."""
        return SketchProfileSelection(
            self._owner, PatternProfileSelectionIR(self._index, tuple(indices))
        )

    def exclude(self, indices: list[tuple[int, int]]) -> SketchProfileSelection:
        """Select remaining initial normal grid positions for extrusion."""
        return SketchProfileSelection(
            self._owner, PatternProfileSelectionIR(self._index, tuple(indices), True)
        )


@dataclass(frozen=True, eq=False)
class SketchProfileSelection:
    """Owner-local selection for a subsequent sketch extrusion."""

    _owner: Sketch
    _intent: PatternProfileSelectionIR


def active_sketch() -> Sketch | None:
    """Return the current sketch scope, if any."""
    return _ACTIVE.get()


def _pattern_direction(direction: Axis | Vector) -> tuple[float, float]:
    if direction is Axis.X:
        return (1, 0)
    if direction is Axis.Y:
        return (0, 1)
    if isinstance(direction, Vector) and direction.z == 0:
        x, y, _ = direction.unit_vector()
        return (x, y)
    raise _scope_error("Pattern direction must lie in the sketch plane.")


def _scope_error(message: str) -> ForgeError:
    return ForgeError("INVALID_SKETCH_CONTEXT", message, "model_definition")
