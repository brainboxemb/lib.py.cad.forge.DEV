"""Common planar shape operations and sketch-owned entity handles."""

from __future__ import annotations

from copy import copy
from typing import Self

from forge.frontend.authoring import register, require_owned
from forge.frontend.parameters import Scalar, dimension_value
from forge.frontend.primitives3d.shape import Shape
from forge.frontend.sketch import _ACTIVE, _scope_error
from forge.ir.extrude import ExtrudeIR
from forge.ir.shape import ShapeIR
from forge.ir.sketch import (
    Boolean2DIR,
    ProfileIR,
    ProfileMoveIR,
    SketchEntityIR,
)
from forge.shared.diagnostics import ForgeError
from forge.shared.geometry.direction import Direction


class Shape2D:
    """Independent planar value or handle owned by an explicit sketch.

    Outside a sketch, transformations return new values. Inside an active
    sketch, movement updates the registered entity in place.
    """

    def __init__(self, entity: ProfileIR) -> None:
        """Register a primitive only when an explicit sketch is active."""
        self._owner = _ACTIVE.get()
        self._index: int | None = None
        self._entity = entity
        if self._owner is not None:
            if not isinstance(entity, SketchEntityIR):
                raise _scope_error("Use planar Boolean expressions outside Sketch.")
            self._index = self._owner._append(entity)
        else:
            register(self)

    def to_ir(self) -> ProfileIR:
        """Return the immutable value or successfully completed sketch entity."""
        if self._owner is None:
            return self._entity
        assert self._index is not None
        return self._owner.to_ir().entities[self._index]

    def move(self, x: Scalar = 0, y: Scalar = 0) -> Self:
        """Translate locally; return a new value unless owned by a sketch."""
        dx, dy = dimension_value(x), dimension_value(y)
        if self._owner is not None:
            assert self._index is not None
            self._entity = self._owner._move(self._index, dx, dy)
            return self
        require_owned(self)
        moved = ProfileMoveIR(self._entity, (dx, dy))
        result = copy(self)
        result._entity = moved
        register(result, self)
        return result

    def __add__(self, other: Shape2D) -> Shape2D:
        """Return the planar material union."""
        return self._boolean("join", other)

    def __or__(self, other: Shape2D) -> Shape2D:
        """Return the planar material union."""
        return self + other

    def __sub__(self, other: Shape2D) -> Shape2D:
        """Remove the right profile's material from the left."""
        return self._boolean("cut", other)

    def __and__(self, other: Shape2D) -> Shape2D:
        """Retain only material shared by both profiles."""
        return self._boolean("intersect", other)

    def extrude(
        self,
        distance: Scalar | tuple[float, float],
        *,
        dir: Direction | None = None,
        name: str | None = None,
        taper_deg: Scalar = 0,
    ) -> Shape:
        """Extrude this completed planar source into a solid.

        Args:
            distance: Signed length or independent signed extent bounds in mm.
            dir: Optional explicit direction; BOTH means total thickness.
            name: Optional authored body name.
            taper_deg: Signed one-sided draft angle in degrees for a rectangle
                or circle; positive expands away from the starting plane.

        Returns:
            A new solid preserving the authored extrusion intent.
        """
        require_owned(self)
        extent = distance if isinstance(distance, tuple) else dimension_value(distance)
        result = Shape(
            ShapeIR(
                ExtrudeIR(
                    self.to_ir(), extent, dir, taper_deg=dimension_value(taper_deg)
                ),
                name=name,
            )
        )
        register(result, self)
        return result

    def _boolean(self, operation: str, other: Shape2D) -> Shape2D:
        """Keep material expressions separate from contour collection."""
        if _ACTIVE.get() is not None:
            raise _scope_error("Use planar Boolean expressions outside Sketch.")
        if not isinstance(other, Shape2D):
            raise ForgeError(
                "INVALID_BOOLEAN", "Expected a 2D operand.", "model_definition"
            )
        require_owned(self, other)
        result = Shape2D(Boolean2DIR(operation, self.to_ir(), other.to_ir()))
        register(result, self, other)
        return result
