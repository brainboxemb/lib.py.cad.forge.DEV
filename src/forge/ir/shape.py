"""Immutable common geometry and placement contract."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Literal

from forge.ir.coordinates import (
    ScalarValue,
    ScalarXYZ,
    coordinate,
    scalar_coordinates,
    scalar_rotation_angles,
)
from forge.ir.dimensions import (
    dimension_dict,
    literal_dimension,
    positive_scalar_dimension,
)
from forge.ir.extrude import ExtrudeIR
from forge.ir.loft import LoftIR
from forge.ir.operations.origin import AuthoredOriginIR, SourceOperationIR
from forge.ir.presentation import MaterialIR, rgb_color
from forge.ir.primitives3d import BoxIR, ConeIR, CylinderIR, SphereIR, TorusIR
from forge.ir.primitives3d.hole import (
    CounterboreIR,
    CountersinkIR,
    Depth,
    HoleIR,
    HoleThreadIR,
)
from forge.ir.primitives3d.plastic import PlasticIR
from forge.ir.revolve import RevolveIR
from forge.ir.scalar import (
    FunctionIR,
    LiteralIR,
    ScalarIR,
    add_scalar,
    scalar_value,
    scale_scalar,
)
from forge.ir.sketch import (
    Circle2DIR,
    ContourIR,
    Rectangle2DIR,
    RoundedRectangle2DIR,
    SketchIR,
)
from forge.shared.diagnostics import ForgeError
from forge.shared.geometry import Anchor, Edges, Faces, Plane, Vector
from forge.shared.geometry.direction import Direction
from forge.shared.geometry.faces import CARDINAL_FACES
from forge.shared.geometry.frame import XYZ, Frame, add, cross, dot, scale, sub
from forge.shared.geometry.rotation import Matrix3, rotation_matrix

__all__ = [
    "AlignmentIR",
    "AttachmentIR",
    "BodyCopyIR",
    "BodyMirrorIR",
    "BodyMoveIR",
    "BodyPatternIR",
    "BodyRenameIR",
    "BodyRotateIR",
    "BooleanIR",
    "CounterboreIR",
    "CountersinkIR",
    "Depth",
    "EdgeModifierIR",
    "ShellIR",
    "Face",
    "HoleIR",
    "PlasticIR",
    "HoleThreadIR",
    "PrimitiveIR",
    "Reference",
    "ScalarValue",
    "ScalarXYZ",
    "ShapeIR",
    "body_label",
]

PrimitiveIR = BoxIR | ConeIR | CylinderIR | SphereIR | TorusIR


@dataclass(frozen=True)
class ShapeIR:
    """One primitive or composite geometry with local XYZ position."""

    geometry: (
        PrimitiveIR
        | ExtrudeIR
        | RevolveIR
        | LoftIR
        | BooleanIR
        | BodyMoveIR
        | BodyMirrorIR
        | BodyCopyIR
        | BodyRenameIR
        | BodyPatternIR
        | EdgeModifierIR
        | ShellIR
        | HoleIR
        | PlasticIR
        | BodyRotateIR
        | AttachmentIR
        | AlignmentIR
    )
    position: tuple[float, float, float] = (0, 0, 0)
    anchor: Anchor | str = Anchor.CENTER
    name: str | None = None
    feature_name: str | None = None
    operation_name: str | None = None
    material: MaterialIR | None = None
    appearance: str | None = None
    feature_suppressed: bool = False

    def __post_init__(self) -> None:
        """Validate geometry and normalize placement."""
        if not isinstance(
            self.geometry,
            (
                PrimitiveIR,
                ExtrudeIR,
                RevolveIR,
                LoftIR,
                BooleanIR,
                BodyMoveIR,
                BodyMirrorIR,
                BodyCopyIR,
                BodyRenameIR,
                BodyPatternIR,
                EdgeModifierIR,
                ShellIR,
                HoleIR,
                PlasticIR,
                BodyRotateIR,
                AttachmentIR,
                AlignmentIR,
            ),
        ):
            raise ForgeError(
                "INVALID_GEOMETRY", "Expected typed geometry.", "model_definition"
            )
        object.__setattr__(self, "name", body_label(self.name))
        if self.material is not None and not isinstance(self.material, MaterialIR):
            raise ForgeError(
                "INVALID_MATERIAL", "Expected typed material.", "model_definition"
            )
        if self.appearance is not None:
            object.__setattr__(self, "appearance", rgb_color(self.appearance))
        if self.feature_name is not None:
            if not isinstance(self.geometry, HoleIR) and (
                not isinstance(self.geometry, BooleanIR)
                or (
                    self.geometry.operation != "cut"
                    and not self.geometry.is_native_revolve_join()
                )
            ):
                raise ForgeError(
                    "INVALID_FEATURE",
                    "Expected one cut or native revolve join.",
                    "model_definition",
                )
            body_label(self.feature_name)
        if type(self.feature_suppressed) is not bool or (
            self.feature_suppressed
            and (
                self.feature_name is None
                or not (
                    isinstance(self.geometry, HoleIR)
                    or (
                        isinstance(self.geometry, BooleanIR)
                        and self.geometry.operation == "cut"
                    )
                )
            )
        ):
            raise ForgeError(
                "INVALID_FEATURE",
                "Initial suppression requires a named cut.",
                "model_definition",
            )
        if self.operation_name is not None:
            if (
                not isinstance(self.geometry, EdgeModifierIR)
                or not isinstance(self.operation_name, str)
                or not 1 <= len(self.operation_name) <= 128
                or self.operation_name != self.operation_name.strip()
            ):
                raise ForgeError(
                    "INVALID_OPERATION_NAME",
                    "Expected an exact nonempty modifier operation name.",
                    "model_definition",
                )
            if self.operation_name in self.geometry.source.operation_names():
                raise ForgeError(
                    "INVALID_OPERATION_NAME",
                    "Duplicate operation name in receiver history.",
                    "model_definition",
                )
        anchor = _anchor(self.anchor)
        if (
            isinstance(
                self.geometry,
                (
                    BooleanIR,
                    BodyMoveIR,
                    BodyMirrorIR,
                    BodyCopyIR,
                    BodyRenameIR,
                    BodyPatternIR,
                    EdgeModifierIR,
                    ShellIR,
                    HoleIR,
                    PlasticIR,
                    BodyRotateIR,
                    AttachmentIR,
                    AlignmentIR,
                    ExtrudeIR,
                    RevolveIR,
                    LoftIR,
                ),
            )
            and anchor is not Anchor.CENTER
        ):
            raise ForgeError(
                "INVALID_ANCHOR", "Composite anchors are deferred.", "model_definition"
            )
        object.__setattr__(self, "anchor", anchor)
        if not isinstance(self.position, tuple) or len(self.position) != 3:
            raise ForgeError(
                "INVALID_TRANSLATION", "Expected XYZ position.", "model_definition"
            )
        x, y, z = self.position
        object.__setattr__(
            self,
            "position",
            (coordinate(x, "x"), coordinate(y, "y"), coordinate(z, "z")),
        )

    def operation_names(self) -> tuple[str, ...]:
        """Return names on the supported ordered material history."""
        names: list[str] = []
        current = self
        while True:
            if current.operation_name is not None:
                names.append(current.operation_name)
            geometry = current.geometry
            if isinstance(
                geometry,
                (
                    EdgeModifierIR,
                    ShellIR,
                    HoleIR,
                    PlasticIR,
                    BodyMoveIR,
                    BodyRotateIR,
                    BodyRenameIR,
                ),
            ):
                current = geometry.source
            elif isinstance(geometry, BooleanIR) and geometry.operation == "cut":
                current = geometry.left
            else:
                return tuple(names)

    def join_operands(self) -> tuple[ShapeIR, ...]:
        """Return the original receiver and the tools of a pure join spine."""
        tools: list[ShapeIR] = []
        current = self
        while isinstance(current.geometry, BooleanIR):
            if current.geometry.operation != "join":
                break
            tools.append(current.geometry.right)
            current = current.geometry.left
        operands = (current, *reversed(tools))
        for operand in operands:
            geometry = operand.geometry
            while isinstance(
                geometry,
                (BodyCopyIR, BodyMirrorIR, BodyMoveIR, BodyRenameIR, BodyRotateIR),
            ):
                geometry = geometry.source.geometry
            if not isinstance(
                geometry,
                (
                    BoxIR,
                    ConeIR,
                    CylinderIR,
                    SphereIR,
                    TorusIR,
                    ExtrudeIR,
                    RevolveIR,
                    LoftIR,
                ),
            ):
                raise ForgeError(
                    "INVALID_EDGE_SELECTION",
                    "Expected independent operands in an uninterrupted join history.",
                    "model_definition",
                )
        if not tools:
            raise ForgeError(
                "INVALID_EDGE_SELECTION",
                "Expected an ordered join history.",
                "model_definition",
            )
        return operands

    def join_edge_index(self, selection: Edges) -> int:
        """Bind named source roles to one authored join, ignoring inherited names."""
        operands = self.join_operands()
        names = tuple(operand.name for operand in operands)
        first, second = selection.names
        if (
            not isinstance(first, str)
            or not isinstance(second, str)
            or None in names
            or len(set(names)) != len(names)
            or names[0] != first
            or second not in names[1:]
        ):
            raise ForgeError(
                "INVALID_EDGE_SELECTION",
                "Expected unique named receiver and tool in the join history.",
                "model_definition",
            )
        return names.index(second) - 1

    def cut_history(self) -> tuple[ShapeIR, ...]:
        """Return exact applied cut snapshots, newest first, on the receiver."""
        cuts: list[ShapeIR] = []
        current = self
        while True:
            geometry = current.geometry
            if isinstance(geometry, HoleIR):
                cuts.append(current)
                current = geometry.source
            elif isinstance(geometry, BooleanIR):
                if geometry.operation == "cut":
                    cuts.append(current)
                current = geometry.left
            else:
                return tuple(cuts)

    def pattern_history(self) -> tuple[ShapeIR, ...]:
        """Retain existing cut indices; append direct native revolve joins."""
        cuts = self.cut_history()
        joins: list[ShapeIR] = []
        current = self
        while isinstance(current.geometry, (BooleanIR, HoleIR)):
            geometry = current.geometry
            if isinstance(geometry, BooleanIR):
                if geometry.is_native_revolve_join():
                    joins.append(current)
                current = geometry.left
            else:
                current = geometry.source
        return (*cuts, *joins)

    def translated(self, x: ScalarValue, y: ScalarValue, z: ScalarValue) -> ShapeIR:
        """Return the same geometry at a relative displacement."""
        offset = scalar_coordinates(x, y, z)
        if any(isinstance(value, ScalarIR) for value in offset):
            return ShapeIR(BodyMoveIR(self, offset), name=self.name)
        if isinstance(
            self.geometry,
            (
                BooleanIR,
                BodyMoveIR,
                BodyMirrorIR,
                BodyCopyIR,
                BodyRenameIR,
                BodyPatternIR,
                EdgeModifierIR,
                ShellIR,
                HoleIR,
                PlasticIR,
                BodyRotateIR,
                ExtrudeIR,
                RevolveIR,
                LoftIR,
            ),
        ):
            if offset == (0, 0, 0):
                return self
            return ShapeIR(BodyMoveIR(self, offset), name=self.name)
        px, py, pz = self.position
        return replace(
            self,
            position=(
                px + literal_dimension(offset[0]),
                py + literal_dimension(offset[1]),
                pz + literal_dimension(offset[2]),
            ),
        )

    def rotated(self, x: ScalarValue, y: ScalarValue, z: ScalarValue) -> ShapeIR:
        """Rotate about the authored origin, preserving an ordered native feature."""
        angles = scalar_rotation_angles(x, y, z)
        if angles == (0, 0, 0):
            return self
        return ShapeIR(BodyRotateIR(self, angles), name=self.name)

    def positioned(
        self,
        x: ScalarValue,
        y: ScalarValue,
        z: ScalarValue,
        anchor: Anchor | str | None = None,
    ) -> ShapeIR:
        """Place the selected datum absolutely, retaining the constructor datum."""
        authored = scalar_coordinates(x, y, z)
        primitive = self
        while isinstance(primitive.geometry, BodyMoveIR):
            primitive = primitive.geometry.source
        if isinstance(primitive.geometry, PrimitiveIR):
            selected = primitive.anchor if anchor is None else _anchor(anchor)
            wanted = authored
            if selected is not primitive.anchor:
                own = primitive.geometry.anchor_offset(_anchor(primitive.anchor))
                chosen = primitive.geometry.anchor_offset(_anchor(selected))
                wanted = _sum_coordinates(
                    _sum_coordinates(authored, own), _negative_coordinates(chosen)
                )
            if primitive is self and not any(
                isinstance(value, ScalarIR) for value in wanted
            ):
                return replace(
                    self,
                    position=(
                        literal_dimension(wanted[0]),
                        literal_dimension(wanted[1]),
                        literal_dimension(wanted[2]),
                    ),
                )
            return self.translated(
                *_sum_coordinates(
                    wanted, _negative_coordinates(self.origin_coordinates())
                )
            )
        if anchor is not None:
            if not isinstance(self.geometry, (AttachmentIR, AlignmentIR)):
                raise ForgeError(
                    "UNSUPPORTED_PLACEMENT",
                    "Explicit composite anchors are deferred.",
                    "model_definition",
                )
            datum: ScalarXYZ = add(
                self.center_position(),
                _anchor_offset(self.primitive_geometry(), _anchor(anchor)),
            )
        else:
            datum = self.origin_coordinates()
        return self.translated(
            *_sum_coordinates(authored, _negative_coordinates(datum))
        )

    def origin_position(self) -> XYZ:
        """Resolve a numeric authored origin for operations requiring a rigid frame."""
        x, y, z = self.origin_coordinates()
        return (literal_dimension(x), literal_dimension(y), literal_dimension(z))

    def origin_coordinates(self) -> ScalarXYZ:
        """Preserve the authored origin through ordered symbolic body moves."""
        geometry = self.geometry
        if isinstance(geometry, (AttachmentIR, AlignmentIR)):
            return add(geometry.origin_position(), self.position)
        if isinstance(geometry, AuthoredOriginIR):
            return _sum_coordinates(geometry.origin_coordinates(), self.position)
        return self.position

    def center_position(self) -> tuple[float, float, float]:
        """Resolve the centered geometry position without backend knowledge."""
        if isinstance(self.geometry, (AttachmentIR, AlignmentIR)):
            return self.local_frame().point
        if (
            isinstance(
                self.geometry,
                (
                    BooleanIR,
                    BodyMoveIR,
                    BodyMirrorIR,
                    BodyCopyIR,
                    BodyRenameIR,
                    BodyPatternIR,
                    EdgeModifierIR,
                    ShellIR,
                    HoleIR,
                    PlasticIR,
                    BodyRotateIR,
                    ExtrudeIR,
                    RevolveIR,
                    LoftIR,
                ),
            )
            or self.anchor is Anchor.CENTER
        ):
            return self.position
        x, y, z = self.position
        dx, dy, dz = _anchor_offset(self.geometry, _anchor(self.anchor))
        return (x - dx, y - dy, z - dz)

    def primitive_center_coordinates(self) -> ScalarXYZ:
        """Resolve primitive center coordinates while retaining symbolic dimensions."""
        geometry = self.geometry
        if not isinstance(geometry, PrimitiveIR):
            return self.center_position()
        dx, dy, dz = geometry.anchor_offset(_anchor(self.anchor))
        x, y, z = self.position
        return (
            add_scalar(x, scale_scalar(dx, -1)),
            add_scalar(y, scale_scalar(dy, -1)),
            add_scalar(z, scale_scalar(dz, -1)),
        )

    def local_frame(self) -> Frame:
        """Return the primitive's numeric canonical center frame."""
        geometry = self.geometry
        if isinstance(geometry, (AttachmentIR, AlignmentIR)):
            return geometry.center_frame().translated(self.position)
        return self.orientation_frame().translated(self.center_position())

    def orientation_frame(self) -> Frame:
        """Resolve orientation without evaluating symbolic lengths or position."""
        geometry = self.geometry
        if isinstance(geometry, (AttachmentIR, AlignmentIR)):
            return geometry.orientation_frame()
        if isinstance(
            geometry,
            (
                BooleanIR,
                BodyMoveIR,
                BodyMirrorIR,
                BodyCopyIR,
                BodyRenameIR,
                BodyPatternIR,
                EdgeModifierIR,
                ShellIR,
                HoleIR,
                PlasticIR,
                BodyRotateIR,
                ExtrudeIR,
                RevolveIR,
                LoftIR,
            ),
        ):
            raise ForgeError(
                "UNSUPPORTED_REFERENCE",
                "Composite references are deferred.",
                "model_definition",
            )
        return geometry.orientation_frame()

    def primitive_geometry(self) -> PrimitiveIR:
        """Resolve the primitive dimensions and orientation for lowering."""
        geometry = self.geometry
        if isinstance(geometry, (AttachmentIR, AlignmentIR)):
            return geometry.effective_geometry()
        if isinstance(geometry, PrimitiveIR):
            return geometry
        raise ForgeError(
            "INVALID_GEOMETRY", "Expected a primitive.", "model_definition"
        )

    def to_dict(self) -> dict[str, object]:
        """Return inspectable geometry, datum and local placement."""
        result: dict[str, object] = {
            "geometry": self.geometry.to_dict(),
            "position": list(self.position),
        }
        if self.anchor is not Anchor.CENTER:
            result["anchor"] = _anchor(self.anchor).value
        if self.name is not None:
            result["name"] = self.name
        if self.feature_name is not None:
            result["feature"] = self.feature_name
        if self.feature_suppressed:
            result["feature_suppressed"] = True
        if self.operation_name is not None:
            result["operation_name"] = self.operation_name
        if self.material is not None:
            result["material"] = self.material.to_dict()
        if self.appearance is not None:
            result["appearance"] = self.appearance
        return result


@dataclass(frozen=True)
class BooleanIR(AuthoredOriginIR):
    """Composite geometry with an ordered target and tool Shape."""

    left: ShapeIR
    right: ShapeIR
    operation: Literal["join", "cut", "intersect"] = "join"

    def __post_init__(self) -> None:
        """Reject invalid direct IR input."""
        if (
            not isinstance(self.left, ShapeIR)
            or not isinstance(self.right, ShapeIR)
            or self.operation not in {"join", "cut", "intersect"}
        ):
            raise ForgeError(
                "INVALID_BOOLEAN",
                "Expected two ShapeIR operands and join, cut or intersect.",
                "model_definition",
            )

        right = self.right.geometry
        if (
            isinstance(right, ExtrudeIR)
            and right.through_all
            and (
                self.operation != "cut"
                or not isinstance(right.source, SketchIR)
                or not isinstance(right.source.plane, (Face, Reference))
                or right.source.plane.owner is not self.left
                or self.right.position != (0, 0, 0)
            )
        ):
            raise ForgeError(
                "INVALID_EXTRUDE",
                "Through-all requires subtraction from its exact support body.",
                "model_definition",
            )

    def is_native_revolve_join(self) -> bool:
        """Identify only the qualified direct native join form."""
        return (
            self.operation == "join"
            and isinstance(self.right.geometry, RevolveIR)
            and self.right.position == (0, 0, 0)
            and self.right.name is None
        )

    def origin_coordinates(self) -> ScalarXYZ:
        """Keep the authored origin of the Boolean's left operand."""
        return self.left.origin_coordinates()

    def to_dict(self) -> dict[str, object]:
        """Preserve the authored dependency tree."""
        return {
            "type": "boolean",
            "operation": self.operation,
            "left": self.left.to_dict(),
            "right": self.right.to_dict(),
        }


@dataclass(frozen=True)
class BodyMoveIR(SourceOperationIR):
    """An ordered relative translation of a previously constructed body."""

    source: ShapeIR
    offset: ScalarXYZ

    def __post_init__(self) -> None:
        """Validate source and preserve an ordered symbolic or literal displacement."""
        if not isinstance(self.offset, tuple) or len(self.offset) != 3:
            raise ForgeError(
                "INVALID_TRANSLATION", "Expected XYZ offset.", "model_definition"
            )
        if not isinstance(self.source, ShapeIR) or (
            not any(isinstance(value, ScalarIR) for value in self.offset)
            and not isinstance(
                self.source.geometry,
                (
                    BooleanIR,
                    BodyMoveIR,
                    BodyMirrorIR,
                    BodyCopyIR,
                    BodyRenameIR,
                    BodyPatternIR,
                    EdgeModifierIR,
                    ShellIR,
                    HoleIR,
                    PlasticIR,
                    BodyRotateIR,
                    ExtrudeIR,
                    RevolveIR,
                    LoftIR,
                ),
            )
        ):
            raise ForgeError(
                "INVALID_TRANSLATION", "Expected a composite body.", "model_definition"
            )
        x, y, z = self.offset
        offset = scalar_coordinates(x, y, z)
        if offset == (0, 0, 0):
            raise ForgeError(
                "INVALID_TRANSLATION", "Expected nonzero offset.", "model_definition"
            )
        object.__setattr__(self, "offset", offset)

    def origin_coordinates(self) -> ScalarXYZ:
        """Translate the authored source datum without evaluating expressions."""
        return _sum_coordinates(self.source.origin_coordinates(), self.offset)

    def to_dict(self) -> dict[str, object]:
        """Retain the source history and relative displacement."""
        return {
            "type": "body_move",
            "source": self.source.to_dict(),
            "offset": [dimension_dict(value) for value in self.offset],
        }


@dataclass(frozen=True)
class BodyMirrorIR(SourceOperationIR):
    """An ordered reflection of one previously constructed body."""

    source: ShapeIR
    plane: Plane

    def __post_init__(self) -> None:
        """Validate one shape and an explicit named plane."""
        if not isinstance(self.source, ShapeIR) or not isinstance(self.plane, Plane):
            raise ForgeError(
                "INVALID_MIRROR",
                "Expected a shape and named Plane.",
                "model_definition",
            )

    def origin_position(self) -> XYZ:
        """Read a numeric reflected datum for numeric inspection."""
        x, y, z = self.origin_coordinates()
        return (literal_dimension(x), literal_dimension(y), literal_dimension(z))

    def origin_coordinates(self) -> ScalarXYZ:
        """Reflect the authored datum without evaluating symbolic coordinates."""
        x, y, z = self.source.origin_coordinates()
        if self.plane is Plane.XY:
            return (x, y, scale_scalar(z, -1))
        if self.plane is Plane.XZ:
            return (x, scale_scalar(y, -1), z)
        return (scale_scalar(x, -1), y, z)

    def to_dict(self) -> dict[str, object]:
        """Retain the native reflection dependency."""
        return {
            "type": "body_mirror",
            "source": self.source.to_dict(),
            "plane": self.plane.value,
        }


@dataclass(frozen=True)
class BodyCopyIR(SourceOperationIR):
    """An independent native copy of an authored source body."""

    source: ShapeIR

    def __post_init__(self) -> None:
        """Validate the source reference."""
        if not isinstance(self.source, ShapeIR):
            raise ForgeError(
                "INVALID_BODY_COPY", "Expected a source shape.", "model_definition"
            )

    def to_dict(self) -> dict[str, object]:
        """Retain the source dependency for inspection."""
        return {"type": "body_copy", "source": self.source.to_dict()}


@dataclass(frozen=True)
class BodyRenameIR(SourceOperationIR):
    """A native body rename retaining its source geometry."""

    source: ShapeIR
    name: str

    def __post_init__(self) -> None:
        """Require one source and an explicit nonempty label."""
        if not isinstance(self.source, ShapeIR) or body_label(self.name) is None:
            raise ForgeError(
                "INVALID_BODY_NAME", "Expected a source and name.", "model_definition"
            )
        object.__setattr__(self, "name", body_label(self.name))

    def to_dict(self) -> dict[str, object]:
        """Retain the source dependency and requested label."""
        return {
            "type": "body_rename",
            "source": self.source.to_dict(),
            "name": self.name,
        }


@dataclass(frozen=True)
class BodyRotateIR(SourceOperationIR):
    """Ordered rigid body rotation about the source's authored origin."""

    source: ShapeIR
    angles: ScalarXYZ

    def __post_init__(self) -> None:
        """Validate a typed source and finite nonzero XYZ degrees."""
        if not isinstance(self.source, ShapeIR) or (
            not isinstance(self.angles, tuple) or len(self.angles) != 3
        ):
            raise ForgeError(
                "INVALID_ROTATION",
                "Expected a shape and XYZ degrees.",
                "model_definition",
            )
        x, y, z = self.angles
        angles = scalar_rotation_angles(x, y, z)
        if angles == (0, 0, 0):
            raise ForgeError(
                "INVALID_ROTATION", "Expected nonzero rotation.", "model_definition"
            )
        object.__setattr__(self, "angles", angles)

    def to_dict(self) -> dict[str, object]:
        """Retain the source and degrees, not native identities."""
        return {
            "type": "body_rotate",
            "source": self.source.to_dict(),
            "angles": [dimension_dict(value) for value in self.angles],
        }


@dataclass(frozen=True)
class BodyPatternIR(SourceOperationIR):
    """Repeat one body or one exact applied cut in its history."""

    source: ShapeIR
    kind: Literal["linear", "rectangular", "circular", "path"]
    counts: tuple[ScalarValue, ...]
    spacing: tuple[ScalarValue, ...]
    direction: XYZ
    direction2: XYZ | None = None
    angle: ScalarValue = 360
    alignment: tuple[str, ...] = ("start",)
    reversed: tuple[bool, ...] = (False,)
    feature: str | None = None
    path: SketchIR | None = None
    source_step: int | None = None

    def __post_init__(self) -> None:
        """Validate original-inclusive quantities and one source history."""
        axes = 2 if self.kind == "rectangular" else 1
        if (
            self.kind not in ("linear", "rectangular", "circular", "path")
            or len(self.counts) != axes
            or len(self.spacing) != (0 if self.kind == "circular" else axes)
            or len(self.alignment) != axes
            or len(self.reversed) != axes
            or any(a not in ("start", "center", "end") for a in self.alignment)
            or any(type(v) is not bool for v in self.reversed)
        ):
            raise ForgeError(
                "INVALID_SHAPE_PATTERN",
                "Invalid pattern arguments.",
                "model_definition",
            )
        if any(isinstance(v, bool) for v in (*self.counts, *self.spacing, self.angle)):
            raise ForgeError(
                "INVALID_SHAPE_PATTERN",
                "Expected numeric quantities.",
                "model_definition",
            )
        counts = [float(scalar_value(v)) for v in self.counts]
        if (
            any(not math.isfinite(v) or not v.is_integer() or v < 1 for v in counts)
            or not 2 <= math.prod(counts) <= 500
            or any(
                not math.isfinite(scalar_value(v)) or scalar_value(v) <= 0
                for v in self.spacing
            )
            or not 0 < abs(scalar_value(self.angle)) <= 360
        ):
            raise ForgeError(
                "INVALID_SHAPE_PATTERN",
                "Invalid count, pitch or angle.",
                "model_definition",
            )
        if self.kind == "path":
            path = self.path
            if (
                not isinstance(path, SketchIR)
                or not isinstance(path.plane, Plane)
                or path.origin is not None
                or path.rotation is not None
                or len(path.entities) != 1
                or not isinstance(path.entities[0], ContourIR)
                or path.patterns
                or any(
                    vertex.radius is not None for vertex in path.entities[0].vertices
                )
            ):
                raise ForgeError(
                    "INVALID_SHAPE_PATTERN",
                    "Path requires one unrounded closed contour on a principal sketch plane.",
                    "model_definition",
                )
        elif self.path is not None:
            raise ForgeError(
                "INVALID_SHAPE_PATTERN", "Unexpected path.", "model_definition"
            )
        if self.feature is not None or self.source_step is not None:
            self.feature_source()

    def feature_source(self) -> ShapeIR:
        """Resolve the exact cut using a neutral history index or legacy label."""
        cuts = self.source.pattern_history()
        if self.source_step is not None:
            if (
                self.feature is None
                and type(self.source_step) is int
                and 0 <= self.source_step < len(cuts)
            ):
                return cuts[self.source_step]
        elif self.feature is not None:
            matches = [cut for cut in cuts if cut.feature_name == self.feature]
            if len(matches) == 1:
                return matches[0]
        raise ForgeError(
            "INVALID_FEATURE",
            "Expected one applied cut or native revolve join.",
            "model_definition",
        )

    def to_dict(self) -> dict[str, object]:
        """Serialize authored pattern quantities, never native IDs."""
        result: dict[str, object] = {
            "type": "body_pattern",
            "source": self.source.to_dict(),
            "kind": self.kind,
            "counts": [dimension_dict(v) for v in self.counts],
            "spacing": [dimension_dict(v) for v in self.spacing],
            "direction": list(self.direction),
            "direction2": None if self.direction2 is None else list(self.direction2),
            "angle": dimension_dict(self.angle),
            "alignment": list(self.alignment),
            "reversed": list(self.reversed),
            "feature": self.feature,
        }
        if self.source_step is not None:
            result["source_step"] = self.source_step
        if self.path is not None:
            result["path"] = self.path.to_dict()
        return result


@dataclass(frozen=True)
class Face:
    """An unresolved native planar face on an exact authored Shape snapshot."""

    owner: ShapeIR
    selector: Faces
    local: bool = False

    def __post_init__(self) -> None:
        """Reject invalid face intent without consulting a kernel."""
        if (
            not isinstance(self.owner, ShapeIR)
            or not isinstance(self.selector, Faces)
            or type(self.local) is not bool
        ):
            raise ForgeError(
                "INVALID_FACE_REFERENCE",
                "Expected a Shape and a cardinal Faces or shell-relative value.",
                "model_definition",
            )


@dataclass(frozen=True)
class Reference:
    """An object-owned named datum; its frame follows the owner snapshot."""

    owner: ShapeIR
    name: Literal["origin", "center", "top", "bottom", "left", "right", "front", "back"]

    def __post_init__(self) -> None:
        """Validate owner and authored reference name without resolving geometry."""
        if not isinstance(self.owner, ShapeIR) or self.name not in {
            "origin",
            "center",
            "top",
            "bottom",
            "left",
            "right",
            "front",
            "back",
        }:
            raise ForgeError(
                "INVALID_REFERENCE",
                "Expected a named object datum.",
                "model_definition",
            )

    @property
    def is_extrusion_datum(self) -> bool:
        """Identify a cardinal datum on the supported extrusion history."""
        owner = self.owner
        while isinstance(
            owner.geometry, (BodyMoveIR, BodyRenameIR, BodyRotateIR, BooleanIR)
        ):
            if isinstance(owner.geometry, BooleanIR):
                if owner.geometry.operation != "join":
                    return False
                owner = owner.geometry.left
            else:
                owner = owner.geometry.source
        return isinstance(owner.geometry, ExtrudeIR) and self.name not in {
            "origin",
            "center",
        }

    def extrusion_datum(self) -> tuple[ScalarXYZ, Frame]:
        """Resolve an authored extrusion datum with its scalar dependencies."""
        normal = {
            "top": (0, 0, 1),
            "bottom": (0, 0, -1),
            "left": (-1, 0, 0),
            "right": (1, 0, 0),
            "front": (0, -1, 0),
            "back": (0, 1, 0),
        }.get(self.name)
        if normal is None:
            raise ForgeError(
                "UNSUPPORTED_REFERENCE",
                "Expected a cardinal extrusion datum.",
                "model_definition",
            )
        return _extrusion_datum(self.owner, normal)

    def orientation_frame(self) -> Frame:
        """Resolve only the orientation of a named datum."""
        if self.is_extrusion_datum:
            return self.extrusion_datum()[1]
        center = self.owner.orientation_frame()
        if self.name in {"origin", "center"}:
            return center
        normal = {
            "top": (0, 0, 1),
            "bottom": (0, 0, -1),
            "left": (-1, 0, 0),
            "right": (1, 0, 0),
            "front": (0, -1, 0),
            "back": (0, 1, 0),
        }[self.name]
        tangent = center.y if normal[0] else center.x
        z = center.vector(normal)
        return Frame((0, 0, 0), tangent, cross(z, tangent), z)

    def frame(self) -> Frame:
        """Resolve the point and outward-facing frame from the owner."""
        if self.is_extrusion_datum:
            origin, basis = self.extrusion_datum()
            px, py, pz = (scalar_value(value) for value in origin)
            return basis.translated((px, py, pz))
        center = self.owner.local_frame()
        if self.name == "origin":
            return Frame(self.owner.origin_position(), center.x, center.y, center.z)
        if self.name == "center":
            return center
        geometry = self.owner.geometry
        if isinstance(geometry, (AttachmentIR, AlignmentIR)):
            geometry = geometry.child.owner.geometry
        if isinstance(geometry, BoxIR):
            half = (
                literal_dimension(geometry.length) / 2,
                literal_dimension(geometry.width) / 2,
                literal_dimension(geometry.height) / 2,
            )
        elif isinstance(geometry, CylinderIR):
            half = (
                literal_dimension(geometry.diameter) / 2,
                literal_dimension(geometry.diameter) / 2,
                literal_dimension(geometry.height) / 2,
            )
        elif isinstance(geometry, SphereIR):
            half = (literal_dimension(geometry.radius),) * 3
        else:
            raise ForgeError(
                "UNSUPPORTED_REFERENCE",
                "Expected a primitive datum.",
                "model_definition",
            )
        normal = {
            "top": (0, 0, 1),
            "bottom": (0, 0, -1),
            "left": (-1, 0, 0),
            "right": (1, 0, 0),
            "front": (0, -1, 0),
            "back": (0, 1, 0),
        }[self.name]
        point = add(
            center.point,
            center.vector(
                (normal[0] * half[0], normal[1] * half[1], normal[2] * half[2])
            ),
        )
        tangent = center.y if normal[0] else center.x
        z = center.vector(normal)
        return Frame(point, tangent, cross(z, tangent), z)

    def to_dict(self) -> dict[str, object]:
        """Serialize the semantic reference and its immutable owner."""
        return {"owner": self.owner.to_dict(), "name": self.name}


@dataclass(frozen=True)
class AttachmentIR:
    """Position and orient a child primitive using two owned references."""

    target: Reference
    child: Reference
    surface_offset: tuple[ScalarValue, ScalarValue] | None = None

    def __post_init__(self) -> None:
        """Reject self-attachment and unsupported repeated attachment."""
        if not isinstance(self.target, Reference) or not isinstance(
            self.child, Reference
        ):
            raise ForgeError(
                "INVALID_REFERENCE",
                "Expected two object references.",
                "model_definition",
            )
        if self.target.owner is self.child.owner:
            raise ForgeError(
                "INVALID_REFERENCE",
                "Cannot attach an object to itself.",
                "model_definition",
            )
        if isinstance(self.child.owner.geometry, (AttachmentIR, AlignmentIR)):
            raise ForgeError(
                "UNSUPPORTED_ATTACHMENT",
                "Reattachment is deferred.",
                "model_definition",
            )
        if self.surface_offset is not None:
            if self.target.name in {"origin", "center"} or self.child.name != "bottom":
                raise ForgeError(
                    "INVALID_SURFACE",
                    "On requires a cardinal target and the local bottom.",
                    "model_definition",
                )
            if (
                not isinstance(self.surface_offset, tuple)
                or len(self.surface_offset) != 2
            ):
                raise ForgeError(
                    "INVALID_TRANSLATION",
                    "Expected a local XY offset.",
                    "model_definition",
                )
            x, y = self.surface_offset
            sx, sy, _ = scalar_coordinates(x, y, 0)
            object.__setattr__(self, "surface_offset", (sx, sy))
        if not self.requires_observed_support:
            self.effective_geometry()

    @property
    def requires_observed_support(self) -> bool:
        """Keep composite TOP placement unresolved until topology is observed."""
        return (
            self.surface_offset is not None
            and self.target.name == "top"
            and isinstance(
                self.target.owner.geometry,
                (
                    BooleanIR,
                    HoleIR,
                    PlasticIR,
                    BodyPatternIR,
                    EdgeModifierIR,
                    ShellIR,
                    BodyMoveIR,
                    BodyRenameIR,
                    BodyCopyIR,
                ),
            )
            and isinstance(self.child.owner.geometry, (BoxIR, CylinderIR))
        )

    def center_frame(self) -> Frame:
        """Map the canonical child frame to the mating target frame."""
        return self.child.owner.local_frame().mapped(
            self.child.frame(), self._target_frame()
        )

    def origin_position(self) -> XYZ:
        """Move the child's authored constructor origin with its geometry."""
        origin = Frame(self.child.owner.origin_position())
        return origin.mapped(self.child.frame(), self._target_frame()).point

    def orientation_frame(self) -> Frame:
        """Resolve attachment orientation independently of reference coordinates."""
        return self.child.owner.orientation_frame().mapped(
            self.child.orientation_frame(), self.target.orientation_frame().mated()
        )

    def effective_geometry(self) -> PrimitiveIR:
        """Return the transformed primitive supported by the current proof."""
        geometry = self.child.owner.primitive_geometry()
        frame = self.orientation_frame()
        if isinstance(geometry, (ConeIR, TorusIR)):
            raise ForgeError(
                "UNSUPPORTED_ATTACHMENT",
                "Relative attachment of cone and torus datums is not qualified.",
                "model_definition",
            )
        if isinstance(geometry, CylinderIR):
            return CylinderIR(geometry.diameter, geometry.height, Vector(*frame.z))
        if isinstance(geometry, SphereIR):
            return geometry
        axes = (frame.x, frame.y, frame.z)
        if any(
            not math.isclose(max(map(abs, axis)), 1, abs_tol=1e-12) for axis in axes
        ):
            raise ForgeError(
                "UNSUPPORTED_ATTACHMENT",
                "Non-Cartesian box rotation is deferred.",
                "model_definition",
            )
        sizes = (geometry.length, geometry.width, geometry.height)
        # Exact Cartesian permutations: do not introduce dimension rounding.
        world_sizes = tuple(
            sizes[max(range(3), key=lambda j: abs(axes[j][i]))] for i in range(3)
        )
        return BoxIR(*world_sizes)

    def to_dict(self) -> dict[str, object]:
        """Preserve both reference dependencies, not just resolved coordinates."""
        result: dict[str, object] = {
            "type": "attachment",
            "target": self.target.to_dict(),
            "child": self.child.to_dict(),
        }
        if self.surface_offset is not None:
            result["surface_offset"] = [
                dimension_dict(value) for value in self.surface_offset
            ]
        return result

    def _target_frame(self) -> Frame:
        frame = self.target.frame()
        if self.surface_offset is not None:
            x, y = self.surface_offset
            frame = frame.translated(
                frame.vector((literal_dimension(x), literal_dimension(y), 0))
            )
        return frame.mated()


@dataclass(frozen=True)
class AlignmentIR:
    """Align two parallel datum planes without rotating the child."""

    target: Reference
    child: Reference

    def __post_init__(self) -> None:
        """Validate ownership, primitive scope and parallel normals."""
        if (
            not isinstance(self.target, Reference)
            or not isinstance(self.child, Reference)
            or self.target.owner is self.child.owner
            or self.target.name in {"origin", "center"}
            or self.child.name in {"origin", "center"}
        ):
            raise ForgeError(
                "INVALID_REFERENCE",
                "Alignment requires two cardinal datums on distinct objects.",
                "model_definition",
            )
        if isinstance(self.child.owner.geometry, (AttachmentIR, AlignmentIR)):
            raise ForgeError(
                "UNSUPPORTED_ALIGNMENT",
                "Repeated relative placement is deferred.",
                "model_definition",
            )
        if not math.isclose(
            abs(
                dot(self.target.orientation_frame().z, self.child.orientation_frame().z)
            ),
            1.0,
            rel_tol=0.0,
            abs_tol=1e-12,
        ):
            raise ForgeError(
                "INVALID_ALIGNMENT",
                "Alignment requires parallel datum normals.",
                "model_definition",
            )

    def center_frame(self) -> Frame:
        """Translate the canonical child frame along the target normal."""
        return self.child.owner.local_frame().translated(self.displacement())

    def origin_position(self) -> XYZ:
        """Preserve the authored origin relative to the child."""
        return add(self.child.owner.origin_position(), self.displacement())

    def effective_geometry(self) -> PrimitiveIR:
        """Retain the original primitive geometry and orientation."""
        return self.child.owner.primitive_geometry()

    def orientation_frame(self) -> Frame:
        """Retain the child's orientation without resolving its translation."""
        return self.child.owner.orientation_frame()

    def displacement(self) -> XYZ:
        """Project the reference-point difference onto the target normal."""
        target, child = self.target.frame(), self.child.frame()
        return scale(target.z, dot(sub(target.point, child.point), target.z))

    def to_dict(self) -> dict[str, object]:
        """Retain both authored reference snapshots."""
        return {
            "type": "alignment",
            "target": self.target.to_dict(),
            "child": self.child.to_dict(),
        }


@dataclass(frozen=True)
class EdgeModifierIR(SourceOperationIR):
    """One native edge modification and its authored selection."""

    source: ShapeIR
    size: ScalarValue
    edges: Edges
    kind: Literal["fillet", "chamfer"] = "fillet"
    distance2: ScalarValue | None = None
    flip: bool = False
    tangent_chain: bool = False

    def __post_init__(self) -> None:
        """Validate the source, dimensions and asymmetric chamfer intent."""
        if (
            not isinstance(self.source, ShapeIR)
            or not isinstance(self.edges, Edges)
            or self.kind not in ("fillet", "chamfer")
            or type(self.flip) is not bool
            or type(self.tangent_chain) is not bool
            or (self.kind == "fillet" and self.distance2 is not None)
            or (self.flip and self.distance2 is None)
        ):
            raise ForgeError(
                "INVALID_EDGE_MODIFIER",
                "Expected a shape, selector and valid modifier options.",
                "model_definition",
            )
        for selection in self.edges.constituents():
            if selection.kind == "join_between":
                self.source.join_edge_index(selection)
            if selection.kind == "operation" and (
                self.source.operation_names().count(str(selection.names[0])) != 1
            ):
                raise ForgeError(
                    "INVALID_OPERATION_REFERENCE",
                    "Expected one named operation in receiver history.",
                    "model_definition",
                )
        dimension = "radius" if self.kind == "fillet" else "distance"
        object.__setattr__(
            self, "size", positive_scalar_dimension(self.size, dimension)
        )
        if self.distance2 is not None:
            object.__setattr__(
                self,
                "distance2",
                positive_scalar_dimension(self.distance2, "distance2"),
            )

    def to_dict(self) -> dict[str, object]:
        """Retain modifier intent rather than transient native edge indices."""
        result: dict[str, object] = {
            "type": "edge_modifier",
            "kind": self.kind,
            "source": self.source.to_dict(),
            "size": dimension_dict(self.size),
            "edges": self.edges.to_dict(),
        }
        if self.distance2 is not None:
            result["distance2"] = dimension_dict(self.distance2)
            result["flip"] = self.flip
        if self.tangent_chain:
            result["tangent_chain"] = True
        return result


@dataclass(frozen=True)
class ShellIR(SourceOperationIR):
    """One native inward shell with exact authored cardinal openings."""

    source: ShapeIR
    thickness: ScalarValue
    open_faces: tuple[Faces, ...]

    def __post_init__(self) -> None:
        """Validate positive wall thickness and distinct typed openings."""
        if (
            not isinstance(self.source, ShapeIR)
            or not isinstance(self.open_faces, tuple)
            or not self.open_faces
            or not all(face in CARDINAL_FACES for face in self.open_faces)
            or len(set(self.open_faces)) != len(self.open_faces)
        ):
            raise ForgeError(
                "INVALID_SHELL",
                "Expected a shape and distinct nonempty Faces selectors.",
                "model_definition",
            )
        object.__setattr__(
            self, "thickness", positive_scalar_dimension(self.thickness, "thickness")
        )

    def to_dict(self) -> dict[str, object]:
        """Retain the source history, positive length and cardinal openings."""
        return {
            "type": "shell",
            "source": self.source.to_dict(),
            "thickness": dimension_dict(self.thickness),
            "open": [face.value for face in self.open_faces],
        }


def body_label(name: str | None) -> str | None:
    """Normalize an authored body label, independently of native identity."""
    if name is None:
        return None
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 128:
        raise ForgeError(
            "INVALID_BODY_NAME",
            "Expected a body name of 1 to 128 characters.",
            "model_definition",
        )
    return name.strip()


def _anchor(value: Anchor | str) -> Anchor:
    try:
        return Anchor(value)
    except (TypeError, ValueError) as error:
        raise ForgeError(
            "INVALID_ANCHOR", "Expected a named bounds anchor.", "model_definition"
        ) from error


def _anchor_offset(geometry: PrimitiveIR, anchor: Anchor) -> XYZ:
    """Resolve a numeric-only frame offset, not a native placement expression."""
    x, y, z = geometry.anchor_offset(anchor)
    return (literal_dimension(x), literal_dimension(y), literal_dimension(z))


def _sum_coordinates(a: ScalarXYZ, b: ScalarXYZ) -> ScalarXYZ:
    return (
        add_scalar(a[0], b[0]),
        add_scalar(a[1], b[1]),
        add_scalar(a[2], b[2]),
    )


def _negative_coordinates(a: ScalarXYZ) -> ScalarXYZ:
    return (
        scale_scalar(a[0], -1),
        scale_scalar(a[1], -1),
        scale_scalar(a[2], -1),
    )


def _extrusion_datum(owner: ShapeIR, normal: XYZ) -> tuple[ScalarXYZ, Frame]:
    """Resolve the authored frame through supported rigid body history."""
    geometry = owner.geometry
    if isinstance(geometry, (BodyMoveIR, BodyRenameIR, BodyRotateIR)):
        origin, basis = _extrusion_datum(geometry.source, normal)
        if isinstance(geometry, BodyMoveIR):
            origin = _sum_coordinates(origin, geometry.offset)
        elif isinstance(geometry, BodyRotateIR):
            if any(isinstance(angle, ScalarIR) for angle in geometry.angles):
                raise ForgeError(
                    "UNSUPPORTED_REFERENCE",
                    "Symbolic angular datum orientation is not qualified.",
                    "model_definition",
                )
            x, y, z = geometry.angles
            matrix = rotation_matrix(
                (literal_dimension(x), literal_dimension(y), literal_dimension(z))
            )
            pivot = geometry.source.origin_coordinates()
            relative = _sum_coordinates(origin, _negative_coordinates(pivot))
            origin = _sum_coordinates(pivot, _rotate_coordinates(matrix, relative))
            basis = Frame(
                x=_rotate_vector(matrix, basis.x),
                y=_rotate_vector(matrix, basis.y),
                z=_rotate_vector(matrix, basis.z),
            )
        return _sum_coordinates(origin, owner.position), basis
    if isinstance(geometry, BooleanIR) and geometry.operation == "join":
        left, basis = _extrusion_datum(geometry.left, normal)
        right, right_basis = _extrusion_datum(geometry.right, normal)
        if basis.z != right_basis.z:
            raise ForgeError(
                "UNSUPPORTED_REFERENCE",
                "Joined datum operands require matching support normals.",
                "model_definition",
            )
        a = _project_coordinates(left, basis.z)
        b = _project_coordinates(right, basis.z)
        if isinstance(a, ScalarIR) or isinstance(b, ScalarIR):
            support: ScalarValue = FunctionIR(
                "max",
                (
                    a if isinstance(a, ScalarIR) else LiteralIR(a),
                    b if isinstance(b, ScalarIR) else LiteralIR(b),
                ),
            )
        else:
            support = max(a, b)
        delta = add_scalar(support, scale_scalar(a, -1))
        origin = _sum_coordinates(left, _scale_vector(delta, basis.z))
        return _sum_coordinates(origin, owner.position), basis
    tangent: XYZ = (0, 1, 0) if normal[0] else (1, 0, 0)
    basis = Frame(x=tangent, y=cross(normal, tangent), z=normal)
    if isinstance(geometry, BoxIR):
        size = (
            geometry.length
            if normal[0]
            else geometry.width
            if normal[1]
            else geometry.height
        )
        point = _sum_coordinates(
            owner.primitive_center_coordinates(),
            _scale_vector(scale_scalar(size, 0.5), normal),
        )
        return point, basis
    if not isinstance(geometry, ExtrudeIR) or geometry.through_all:
        raise ForgeError(
            "UNSUPPORTED_REFERENCE", "Expected a finite extrusion.", "model_definition"
        )
    source = geometry.source
    origin = owner.position
    if isinstance(source, SketchIR):
        if isinstance(source.plane, Plane):
            sketch_frame = source.standard_basis()
            origin = _sum_coordinates(origin, source.standard_origin())
        elif isinstance(source.plane, Reference) and source.plane.is_extrusion_datum:
            support_origin, sketch_frame = source.plane.extrusion_datum()
            origin = _sum_coordinates(origin, support_origin)
        else:
            raise ForgeError(
                "UNSUPPORTED_REFERENCE",
                "Expected a standard plane or a supported authored extrusion datum.",
                "model_definition",
            )
    else:
        sketch_frame = Frame()
    axis = sketch_frame.z
    projection = dot(normal, axis)
    if abs(projection) == 1:
        lower, upper = _extrusion_interval(geometry)
        extent = upper if projection > 0 else lower
        point = _sum_coordinates(origin, _scale_vector(extent, axis))
    elif projection == 0 and (
        abs(dot(normal, sketch_frame.x)) == 1 or abs(dot(normal, sketch_frame.y)) == 1
    ):
        extent = _profile_side_extent(geometry, sketch_frame, normal)
        point = _sum_coordinates(origin, _scale_vector(extent, normal))
    else:
        raise ForgeError(
            "UNSUPPORTED_REFERENCE",
            "Oblique profile support is not qualified.",
            "model_definition",
        )
    return point, basis


def _extrusion_interval(geometry: ExtrudeIR) -> tuple[ScalarValue, ScalarValue]:
    """Retain the signed authored extrusion interval."""
    distance = geometry.distance
    assert distance is not None
    if isinstance(distance, tuple):
        return distance
    if geometry.direction is Direction.BOTH:
        return scale_scalar(distance, -0.5), scale_scalar(distance, 0.5)
    if geometry.direction is Direction.NEGATIVE:
        return scale_scalar(distance, -1), 0
    if scalar_value(distance) < 0:
        return distance, 0
    return 0, distance


def _profile_side_extent(
    geometry: ExtrudeIR, sketch_frame: Frame, normal: XYZ
) -> ScalarValue:
    """Resolve only exact side extrema of a single supported profile."""
    if geometry.taper_deg != 0:
        raise _unsupported_side_datum()
    source = geometry.source
    profile: object
    if isinstance(source, SketchIR):
        if (
            source.patterns
            or geometry.profiles is not None
            or len(source.entities) != 1
        ):
            raise _unsupported_side_datum()
        profile = source.entities[0]
    else:
        profile = source
    if isinstance(profile, (Rectangle2DIR, RoundedRectangle2DIR)):
        dimension = profile.length if dot(normal, sketch_frame.x) else profile.width
    elif isinstance(profile, Circle2DIR):
        dimension = profile.diameter
    else:
        raise _unsupported_side_datum()
    u, v = profile.position
    position = add_scalar(
        scale_scalar(u, dot(normal, sketch_frame.x)),
        scale_scalar(v, dot(normal, sketch_frame.y)),
    )
    return add_scalar(position, scale_scalar(dimension, 0.5))


def _unsupported_side_datum() -> ForgeError:
    return ForgeError(
        "UNSUPPORTED_REFERENCE",
        "Side datums require exact unpatterned rectangle, rounded rectangle or circle extents.",
        "model_definition",
    )


def _scale_vector(value: ScalarValue, vector: XYZ) -> ScalarXYZ:
    x, y, z = vector
    return scale_scalar(value, x), scale_scalar(value, y), scale_scalar(value, z)


def _project_coordinates(point: ScalarXYZ, direction: tuple[float, ...]) -> ScalarValue:
    """Project scalar coordinates without evaluating their dependencies."""
    a, b, c = (
        scale_scalar(value, factor)
        for value, factor in zip(point, direction, strict=True)
    )
    return add_scalar(add_scalar(a, b), c)


def _rotate_coordinates(matrix: Matrix3, point: ScalarXYZ) -> ScalarXYZ:
    """Apply a literal rotation without evaluating symbolic coordinates."""
    return (
        _project_coordinates(point, matrix[0]),
        _project_coordinates(point, matrix[1]),
        _project_coordinates(point, matrix[2]),
    )


def _rotate_vector(matrix: Matrix3, vector: XYZ) -> XYZ:
    """Rotate literal orthonormal basis vectors."""
    return (
        sum(a * b for a, b in zip(matrix[0], vector, strict=True)),
        sum(a * b for a, b in zip(matrix[1], vector, strict=True)),
        sum(a * b for a, b in zip(matrix[2], vector, strict=True)),
    )
