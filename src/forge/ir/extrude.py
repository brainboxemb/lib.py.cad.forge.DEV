"""Backend-neutral extrusion and independently authored extent."""

import math
from dataclasses import dataclass

from forge.ir.dimensions import dimension_dict
from forge.ir.profile_selection import (
    PatternProfileSelectionIR,
    PointProfileSelectionIR,
    ProfileSelectionIR,
)
from forge.ir.scalar import ScalarIR
from forge.ir.sketch import Circle2DIR, ProfileIR, Rectangle2DIR, SketchIR
from forge.shared.diagnostics import ForgeError
from forge.shared.geometry.direction import Direction


@dataclass(frozen=True)
class ExtrudeIR:
    """One solid extrusion from an immutable sketch or planar expression."""

    source: SketchIR | ProfileIR
    distance: float | ScalarIR | tuple[float, float] | None
    direction: Direction | None = None
    through_all: bool = False
    profiles: ProfileSelectionIR | None = None
    taper_deg: float | ScalarIR = 0

    def __post_init__(self) -> None:
        """Validate source and preserve scalar, symmetric or interval intent."""
        if not isinstance(self.source, (SketchIR, ProfileIR)):
            raise ForgeError(
                "INVALID_EXTRUDE", "Expected planar source.", "model_definition"
            )
        if self.profiles is not None:
            if not isinstance(self.source, SketchIR) or not isinstance(
                self.profiles, (PointProfileSelectionIR, PatternProfileSelectionIR)
            ):
                raise ForgeError(
                    "INVALID_PROFILE_SELECTION",
                    "Selection requires an explicit Sketch.",
                    "model_definition",
                )
            if isinstance(self.profiles, PatternProfileSelectionIR):
                self.profiles.selected_indices(self.source)
        taper = self.taper_deg
        angle = taper.evaluate() if isinstance(taper, ScalarIR) else taper
        if not _finite(angle) or abs(angle) >= 90:
            raise _invalid_taper()
        if isinstance(taper, ScalarIR) or angle != 0:
            profile = self.source
            if isinstance(profile, SketchIR):
                if profile.patterns or len(profile.entities) != 1:
                    raise _invalid_taper()
                profile = profile.entities[0]
            if (
                not isinstance(profile, (Rectangle2DIR, Circle2DIR))
                or self.profiles is not None
                or self.through_all
                or self.direction is Direction.BOTH
                or isinstance(self.distance, tuple)
                or (
                    isinstance(self.distance, ScalarIR) and self.distance.evaluate() < 0
                )
            ):
                raise _invalid_taper()
        if type(self.through_all) is not bool:
            raise _invalid()
        if self.through_all:
            from forge.ir.shape import Face, Reference

            if (
                self.distance is not None
                or self.direction is not None
                or not isinstance(self.source, SketchIR)
                or not isinstance(self.source.plane, (Face, Reference))
                or (
                    isinstance(self.source.plane, Reference)
                    and self.source.plane.name in {"origin", "center"}
                )
            ):
                raise ForgeError(
                    "INVALID_EXTRUDE",
                    "Through-all requires a Face or cardinal datum sketch "
                    "without distance or dir.",
                    "model_definition",
                )
            return
        if self.direction is not None and not isinstance(self.direction, Direction):
            raise _invalid()
        if isinstance(self.distance, tuple):
            if (
                len(self.distance) != 2
                or self.direction is not None
                or not all(_finite(value) for value in self.distance)
            ):
                raise _invalid()
            lower, upper = self.distance
            if not lower <= 0 <= upper or lower >= upper:
                raise _invalid()
        elif isinstance(self.distance, ScalarIR):
            value = self.distance.evaluate()
            if (
                not _finite(value)
                or value == 0
                or (self.direction is not None and value < 0)
            ):
                raise _invalid()
        elif (
            self.distance is None
            or not _finite(self.distance)
            or self.distance == 0
            or (self.direction is not None and self.distance < 0)
        ):
            raise _invalid()

    def bounds(self) -> tuple[float, float]:
        """Resolve signed extent along the sketch normal."""
        if self.through_all or self.distance is None:
            raise _invalid()
        if isinstance(self.distance, tuple):
            return self.distance
        value = (
            self.distance.evaluate()
            if isinstance(self.distance, ScalarIR)
            else self.distance
        )
        if self.direction is Direction.BOTH:
            return (-value / 2, value / 2)
        if self.direction is Direction.NEGATIVE or value < 0:
            return (-abs(value), 0)
        return (0, value)

    def to_dict(self) -> dict[str, object]:
        """Retain authored distance convention and source dependency."""
        result: dict[str, object] = {
            "type": "extrude",
            "source": self.source.to_dict(),
            "distance": (
                list(self.distance)
                if isinstance(self.distance, tuple)
                else dimension_dict(self.distance)
                if isinstance(self.distance, ScalarIR)
                else self.distance
            ),
            "direction": self.direction.value if self.direction is not None else None,
        }
        if self.through_all:
            result["through_all"] = True
        if self.profiles is not None:
            result["profiles"] = self.profiles.to_dict()
        if self.taper_deg != 0:
            result["taper_deg"] = dimension_dict(self.taper_deg)
        return result


def _finite(value: object) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _invalid() -> ForgeError:
    return ForgeError(
        "INVALID_EXTRUDE",
        "Expected nonzero finite distance or ordered bounds spanning zero.",
        "model_definition",
    )


def _invalid_taper() -> ForgeError:
    return ForgeError(
        "INVALID_TAPER",
        "Expected finite taper strictly between -90 and 90 degrees on a "
        "single finite one-sided rectangle or circle extrusion.",
        "model_definition",
    )
