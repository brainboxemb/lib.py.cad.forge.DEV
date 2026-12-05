"""Plan ordered solid Booleans and body moves without executing CAD."""

import math
from dataclasses import dataclass, field, replace
from typing import Any

from forge.backend.references import local_owner_orientation
from forge.backend.solidcraft.commands import CombineCommand, Command, MoveCommand
from forge.backend.solidcraft.commands.align import AlignCommand
from forge.backend.solidcraft.commands.edge_modifier import EdgeModifierCommand
from forge.backend.solidcraft.commands.hole import HoleCommand
from forge.backend.solidcraft.commands.mirror import MirrorCommand, RemoveCommand
from forge.backend.solidcraft.commands.naming import CopyBodyCommand, RenameBodyCommand
from forge.backend.solidcraft.commands.pattern import PatternCommand
from forge.backend.solidcraft.commands.rotate import RotateCommand
from forge.backend.solidcraft.commands.shell import ShellCommand
from forge.backend.solidcraft.named_edges import NamedPick, plan_named_member
from forge.backend.solidcraft.pattern_alignment import native_alignment
from forge.backend.solidcraft.presentation import presentation_owners
from forge.backend.solidcraft.translators.extrude import ExtrudePlan, ExtrudeTranslator
from forge.backend.solidcraft.translators.loft import LoftPlan, translate_loft
from forge.backend.solidcraft.translators.parameters import native_scalar
from forge.backend.solidcraft.translators.plastic import translate_plastic
from forge.backend.solidcraft.translators.primitives3d.box import BoxTranslator
from forge.backend.solidcraft.translators.primitives3d.cone import ConeTranslator
from forge.backend.solidcraft.translators.primitives3d.cylinder import (
    CylinderTranslator,
)
from forge.backend.solidcraft.translators.primitives3d.primitive import (
    PrimitiveTranslator,
)
from forge.backend.solidcraft.translators.primitives3d.sphere import SphereTranslator
from forge.backend.solidcraft.translators.primitives3d.torus import TorusTranslator
from forge.backend.solidcraft.translators.revolve import RevolvePlan, translate_revolve
from forge.ir.component import ComponentIR
from forge.ir.dimensions import literal_dimension
from forge.ir.extrude import ExtrudeIR
from forge.ir.loft import LoftIR
from forge.ir.model import ModelIR
from forge.ir.presentation import MaterialIR
from forge.ir.primitives3d import BoxIR, ConeIR, CylinderIR
from forge.ir.revolve import RevolveIR
from forge.ir.scalar import ScalarIR, add_scalar, scalar_value
from forge.ir.shape import (
    AlignmentIR,
    AttachmentIR,
    BodyCopyIR,
    BodyMirrorIR,
    BodyMoveIR,
    BodyPatternIR,
    BodyRenameIR,
    BodyRotateIR,
    BooleanIR,
    CounterboreIR,
    CountersinkIR,
    Depth,
    EdgeModifierIR,
    Face,
    HoleIR,
    HoleThreadIR,
    PlasticIR,
    Reference,
    ScalarXYZ,
    ShapeIR,
    ShellIR,
)
from forge.ir.sketch import SketchIR
from forge.shared.diagnostics import ForgeError
from forge.shared.geometry import Edges, Faces, Plane
from forge.shared.geometry.frame import Frame
from forge.shared.geometry.rotation import Matrix4, about_point


@dataclass(frozen=True)
class AttachmentPlan:
    """Nonconsuming support dependency and exact authored face selectors."""

    support: int
    child_face: Face
    target_face: Face


@dataclass(frozen=True)
class JoinEdgePlan:
    """One demanded cross-operand edge on an exact native join spine."""

    joins: tuple[int, ...]
    join: int
    faces: tuple[Faces, ...]


@dataclass(frozen=True)
class PlannedCommand:
    """One native command with indices of prior observed body results."""

    command: Command
    target: int | None = None
    tool: int | None = None
    extrusion: ExtrudePlan | None = None
    expected_name: str | None = None
    named_feature: str | None = None
    feature_suppressed: bool = False
    feature_target: ShapeIR | None = None
    operation_sources: tuple[int | None, ...] = ()
    face_pairs: tuple[tuple[int | str, int | str] | None, ...] = ()
    pattern_source: bool = False
    pattern_path: SketchIR | None = None
    named_picks: tuple[NamedPick, ...] = ()
    named_groups: tuple[tuple[NamedPick, ...], ...] = ()
    named_source: int | None = None
    named_transforms: tuple[Matrix4, ...] = ()
    hole_face: Face | None = None
    plastic_face: Face | None = None
    attachment: AttachmentPlan | None = None
    material: MaterialIR | None = None
    appearance: str | None = None
    presentation_owner: int | None = None
    revolution: RevolvePlan | None = None
    loft: LoftPlan | None = None
    shell: ShellIR | None = None
    edge_owner: ShapeIR | None = None
    join_edges: tuple[JoinEdgePlan | None, ...] = ()

    def bind(self, results: list[str]) -> Command:
        """Resolve dependency indices against preceding observed body results.

        Args:
            results: Actual native body identities in command order.

        Returns:
            The command with its required native inputs bound.
        """
        target = results[self.target] if self.target is not None else None
        tool = results[self.tool] if self.tool is not None else None
        return self.command.bind(target, tool)


class ShapeTranslator:
    """Preserve dependencies and local placements in a pure command plan."""

    def __init__(self) -> None:
        """Install supported 3D primitive translators for this instance."""
        translators: list[PrimitiveTranslator[Any]] = [
            BoxTranslator(),
            ConeTranslator(),
            CylinderTranslator(),
            SphereTranslator(),
            TorusTranslator(),
        ]
        self._extrude = ExtrudeTranslator()
        self._translators = {item.geometry_type: item for item in translators}

    def translate(self, model: ModelIR) -> list[PlannedCommand]:
        """Plan independent solid roots in declaration order."""
        return self.plan_model(model)[0]

    def plan_model(
        self, model: ModelIR, *, owner: ComponentIR | None = None
    ) -> tuple[list[PlannedCommand], tuple[int, ...]]:
        """Return ordered commands and the final result index of each root."""
        commands: list[PlannedCommand] = []
        roots: list[int] = []
        copies = _CopyPlan()
        names = set()
        for obj in model.objects:
            if isinstance(obj, ShapeIR):
                if obj.name is not None:
                    if obj.name in names:
                        raise ForgeError(
                            "DUPLICATE_BODY_NAME",
                            f"Duplicate final body name: {obj.name}.",
                            "model_definition",
                        )
                    names.add(obj.name)
                copies.collect(obj)
        if not model.objects:
            raise ForgeError(
                "BACKEND_UNSUPPORTED_OPERATION",
                "Expected at least one solid root.",
                "backend_translation",
            )
        realized: dict[int, int] = {}
        root_ids = {id(obj) for obj in model.objects}
        for obj in model.objects:
            if not isinstance(obj, ShapeIR):
                raise ForgeError(
                    "BACKEND_UNSUPPORTED_OPERATION",
                    "Mixed or multiple planar roots are not supported.",
                    "backend_translation",
                )
            attached = self._native_root_attachment(
                obj, realized, root_ids, commands, copies
            )
            index = (
                self._realize(obj, (0, 0, 0), commands, copies)
                if attached is None
                else attached
            )
            if attached is not None:
                commands[index] = _presentation(commands[index], obj)
            roots.append(index)
            realized[id(obj)] = index
        for index in dict.fromkeys(copies.results.values()):
            if index not in roots and _available(index, commands):
                commands.append(PlannedCommand(RemoveCommand(), index))
        for step in commands:
            for dependency in (step.target, step.tool):
                if dependency is None:
                    continue
                source = commands[dependency]
                if source.presentation_owner is not None and not isinstance(
                    step.command, (CopyBodyCommand, RemoveCommand)
                ):
                    raise _copy_error(
                        "Apply material and appearance after geometry operations."
                    )
                command = source.command
                if isinstance(command, PatternCommand) and not command.feature_sources:
                    raise _copy_error(
                        "Body pattern results are terminal; multi-body operations are deferred."
                    )
        if any(not _available(index, commands) for index in roots):
            raise _copy_error("A final body was consumed by a later operation.")
        expected = {
            id(shape)
            for shape in presentation_owners(model)
            if isinstance(shape, ShapeIR)
        }
        assigned = {
            step.presentation_owner
            for step in commands
            if step.presentation_owner is not None
        }
        if assigned != expected:
            raise _copy_error(
                "Presentation must belong to an exact final body or copy source."
            )
        if owner is not None and (
            owner.material is not None or owner.appearance is not None
        ):
            _component_presentation(commands, roots, owner)
        return commands, tuple(roots)

    def validate_copy_groups(self, groups: list[ModelIR]) -> None:
        """Reject shared copy dependencies across separately executed groups."""
        seen: set[int] = set()
        tracked: set[int] = set()
        for group in groups:
            copies = _CopyPlan()
            for obj in group.objects:
                if isinstance(obj, ShapeIR):
                    copies.collect(obj)
            current = set(copies.dependencies)
            current.update(
                id(copy)
                for dependents in copies.dependencies.values()
                for copy in dependents
            )
            if current.intersection(seen) or tracked.intersection(copies.seen):
                raise _copy_error(
                    "Copy dependencies across component or placement boundaries "
                    "are not supported."
                )
            seen.update(copies.seen)
            tracked.update(current)

    def translate_shape(self, shape: ShapeIR) -> list[PlannedCommand]:
        """Plan one root, including any source cleanup operations."""
        return self.translate(ModelIR((shape,)))

    def _native_root_attachment(
        self,
        shape: ShapeIR,
        realized: dict[int, int],
        root_ids: set[int],
        commands: list[PlannedCommand],
        copies: "_CopyPlan",
    ) -> int | None:
        """Use native history for the qualified same-owner cardinal Box case."""
        geometry = shape.geometry
        if not isinstance(geometry, AttachmentIR):
            return None
        support, child = geometry.target.owner, geometry.child.owner
        support_index = realized.get(id(support))
        if geometry.requires_observed_support:
            if support_index is None or id(child) in root_ids:
                raise _copy_error("Composite attachment needs its exact live support.")
            return self._native_attachment(shape, support_index, commands, copies)
        if (
            support_index is None
            or not isinstance(support.geometry, BoxIR)
            or not isinstance(child.geometry, BoxIR)
            or geometry.target.name != "top"
            or geometry.child.name != "bottom"
            or shape.position != (0, 0, 0)
            or shape.name != child.name
            or id(child) in root_ids
            or id(child) in copies.dependencies
            or id(shape) in copies.dependencies
        ):
            return None
        return self._native_attachment(shape, support_index, commands, copies)

    def _native_attachment(
        self,
        shape: ShapeIR,
        support_index: int,
        commands: list[PlannedCommand],
        copies: "_CopyPlan",
    ) -> int:
        """Schedule one child against the already realized support identity."""
        geometry = shape.geometry
        assert isinstance(geometry, AttachmentIR)
        support, child = geometry.target.owner, geometry.child.owner
        child_face = Face(child, Faces.BOTTOM, local=geometry.requires_observed_support)
        support_face = Face(
            support, Faces.TOP, local=geometry.requires_observed_support
        )
        if geometry.requires_observed_support and (
            not isinstance(child.geometry, (BoxIR, CylinderIR))
            or shape.position != (0, 0, 0)
            or shape.name != child.name
            or id(child) in copies.dependencies
            or id(shape) in copies.dependencies
            or not _available(support_index, commands)
            or local_owner_orientation(support_face) != Frame()
            or child.orientation_frame() != Frame()
        ):
            raise _copy_error(
                "Composite TOP placement requires an unshifted Cartesian "
                "Box or Cylinder child and exact live support."
            )
        source = self._realize(child, (0, 0, 0), commands, copies)
        commands.append(
            PlannedCommand(
                AlignCommand(),
                source,
                attachment=AttachmentPlan(support_index, child_face, support_face),
            )
        )
        offset = geometry.surface_offset
        if offset is not None and offset != (0, 0):
            x, y = offset
            commands.append(
                PlannedCommand(
                    MoveCommand((native_scalar(x), native_scalar(y), 0), None),
                    len(commands) - 1,
                )
            )
        return len(commands) - 1

    def _realize(
        self,
        shape: ShapeIR,
        parent: tuple[float, float, float],
        commands: list[PlannedCommand],
        copies: "_CopyPlan",
    ) -> int:
        """Schedule native copies immediately after their exact source exists."""
        key = id(shape)
        tracked = key in copies.dependencies or isinstance(shape.geometry, BodyCopyIR)
        if tracked and parent != (0, 0, 0):
            raise _copy_error(
                "Copy dependencies require unshifted owner-local sources."
            )
        if key in copies.results:
            index = copies.results[key]
            if not _available(index, commands):
                raise _copy_error("A copied source handle has already been consumed.")
            return index
        if isinstance(shape.geometry, BodyCopyIR):
            self._realize(shape.geometry.source, (0, 0, 0), commands, copies)
            return copies.results[key]
        try:
            index = self._realize_geometry(shape, parent, commands, copies)
        except ForgeError as error:
            if error.code != "SYMBOLIC_GEOMETRY_UNSUPPORTED":
                raise
            raise ForgeError(
                "BACKEND_UNSUPPORTED_OPERATION",
                f"Numeric-only native lowering for {type(shape.geometry).__name__}.",
                "backend_translation",
                details={
                    "cause": error.code,
                    "operation": type(shape.geometry).__name__,
                },
            ) from error
        commands[index] = _presentation(commands[index], shape)
        if shape.feature_name is not None:
            if shape.feature_name in copies.named_features:
                raise _copy_error("Duplicate named feature in owner.")
            copies.named_features[shape.feature_name] = index
            commands[index] = replace(
                commands[index],
                named_feature=shape.feature_name,
                feature_suppressed=shape.feature_suppressed,
                feature_target=shape,
            )
        if key in copies.pattern_sources:
            indices = copies.applied_results.setdefault(key, (index,))
            for feature_index in indices:
                commands[feature_index] = replace(
                    commands[feature_index], pattern_source=True
                )
        if tracked:
            copies.results[key] = index
            self._emit_copies(shape, index, commands, copies)
        return index

    def _emit_copies(
        self,
        source: ShapeIR,
        index: int,
        commands: list[PlannedCommand],
        copies: "_CopyPlan",
    ) -> None:
        for copy in copies.dependencies.get(id(source), []):
            if copy.position != (0, 0, 0):
                raise _copy_error(
                    "Move a copied body using an explicit move operation."
                )
            commands.append(
                _presentation(PlannedCommand(CopyBodyCommand(copy.name), index), copy)
            )
            result = len(commands) - 1
            copies.results[id(copy)] = result
            self._emit_copies(copy, result, commands, copies)

    def _realize_geometry(
        self,
        shape: ShapeIR,
        parent: tuple[float, float, float],
        commands: list[PlannedCommand],
        copies: "_CopyPlan",
    ) -> int:
        """Append a subtree's commands and return its final result index.

        The parent offset is accumulated once. Composite moves are native
        operations on an already realized body, not flattened transforms.
        """
        geometry = shape.geometry
        if isinstance(geometry, AttachmentIR) and geometry.requires_observed_support:
            raise _copy_error("Composite attachment needs its exact live support.")
        if type(geometry) in self._translators or isinstance(
            geometry, (AttachmentIR, AlignmentIR)
        ):
            primitive = shape.primitive_geometry()
            translator = self._primitive_translator(primitive)
            name = shape.name
            if name is None:
                name = translator.name
                if commands:
                    name += str(len(commands) + 1)
            commands.append(
                PlannedCommand(
                    translator.translate(
                        primitive, _primitive_position(shape, parent), "new", name
                    ),
                    expected_name=shape.name,
                )
            )
            return len(commands) - 1
        position = _position(shape, parent)
        if isinstance(geometry, BodyPatternIR):
            if parent != (0, 0, 0) or shape.position != (0, 0, 0):
                raise _copy_error("Pattern requires an unshifted owner-local source.")
            source = self._realize(geometry.source, parent, commands, copies)
            feature_indices: tuple[int, ...] = ()
            if geometry.source_step is not None:
                feature_indices = copies.applied_results.get(
                    id(geometry.feature_source()), ()
                )
                ancestors: set[int] = set()
                ancestor: int | None = source
                while ancestor is not None:
                    ancestors.add(ancestor)
                    ancestor = commands[ancestor].target
                if not feature_indices or not set(feature_indices) <= ancestors:
                    raise _copy_error(
                        "Missing exact applied operation in native history."
                    )
                if len(feature_indices) > 1 and geometry.kind != "rectangular":
                    raise _copy_error(
                        "Composed cut patterns require a rectangular pattern."
                    )
            elif geometry.feature is not None:
                feature_index = copies.named_features.get(geometry.feature)
                if feature_index is None:
                    raise _copy_error("Missing named feature in source history.")
                feature_indices = (feature_index,)
            params: dict[str, object] = {
                "alignment": native_alignment(geometry.alignment[0]),
                "reversed": geometry.reversed[0],
            }
            if geometry.kind == "path":
                params = {
                    "count": native_scalar(geometry.counts[0], ""),
                    "spacing": native_scalar(geometry.spacing[0]),
                    "orientation": "identical",
                }
                kind = "path"
            elif geometry.kind == "circular":
                params.update(
                    count=native_scalar(geometry.counts[0], ""),
                    angle=native_scalar(geometry.angle, "deg"),
                    axis={"dir": list(geometry.direction)},
                )
                kind = "circular"
            else:
                params.update(
                    count1=native_scalar(geometry.counts[0], ""),
                    spacing1=native_scalar(geometry.spacing[0]),
                    dir1=list(geometry.direction),
                )
                kind = "rectangular"
                if geometry.kind == "rectangular":
                    assert geometry.direction2 is not None
                    params.update(
                        count2=native_scalar(geometry.counts[1], ""),
                        spacing2=native_scalar(geometry.spacing[1]),
                        dir2=list(geometry.direction2),
                        alignment2=native_alignment(geometry.alignment[1]),
                        reversed2=geometry.reversed[1],
                    )
            count = math.prod(int(scalar_value(v)) for v in geometry.counts)
            commands.append(
                PlannedCommand(
                    PatternCommand(kind, params, count, feature_indices),
                    source,
                    pattern_path=geometry.path,
                )
            )
            return len(commands) - 1
        if isinstance(geometry, BodyRotateIR):
            source = self._realize(geometry.source, (0, 0, 0), commands, copies)
            pivot = geometry.source.origin_coordinates()
            if any(isinstance(value, ScalarIR) for value in (*geometry.angles, *pivot)):
                native_pivot = (
                    native_scalar(pivot[0]),
                    native_scalar(pivot[1]),
                    native_scalar(pivot[2]),
                )
                result = source
                axes = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
                for axis, angle in zip(axes, geometry.angles, strict=True):
                    if angle != 0:
                        rotation = RotateCommand(
                            None,
                            axis=axis,
                            angle=native_scalar(angle, "deg"),
                            origin=native_pivot,
                        )
                        commands.append(PlannedCommand(rotation, result))
                        result = len(commands) - 1
            else:
                x, y, z = geometry.angles
                matrix = about_point(
                    (literal_dimension(x), literal_dimension(y), literal_dimension(z)),
                    (
                        literal_dimension(pivot[0]),
                        literal_dimension(pivot[1]),
                        literal_dimension(pivot[2]),
                    ),
                )
                commands.append(PlannedCommand(RotateCommand(matrix), source))
                result = len(commands) - 1
            if position != (0, 0, 0):
                commands.append(PlannedCommand(MoveCommand(position, None), result))
                result = len(commands) - 1
            return result
        if isinstance(geometry, BodyRenameIR):
            source = self._realize(geometry.source, position, commands, copies)
            if geometry.source.name == geometry.name:
                return source
            commands.append(PlannedCommand(RenameBodyCommand(geometry.name), source))
            return len(commands) - 1
        if isinstance(geometry, BodyMirrorIR):
            source = self._realize(geometry.source, (0, 0, 0), commands, copies)
            if shape.name is not None:
                # A removed body's name remains reserved by its history.
                # Rename the source before reflecting it, then create the
                # native mirror directly under the released authored name.
                temporary = copies.mirror_source_name(shape.name, len(commands))
                commands.append(PlannedCommand(RenameBodyCommand(temporary), source))
                source = len(commands) - 1
            commands.append(
                PlannedCommand(
                    MirrorCommand(geometry.plane, result_name=shape.name),
                    source,
                    expected_name=shape.name,
                )
            )
            mirrored = len(commands) - 1
            commands.append(PlannedCommand(RemoveCommand(), source))
            if position != (0, 0, 0):
                commands.append(PlannedCommand(MoveCommand(position, None), mirrored))
                return len(commands) - 1
            return mirrored
        if isinstance(geometry, PlasticIR):
            if position != (0, 0, 0):
                raise _copy_error("Plastic features require an unshifted receiver.")
            source = self._realize(geometry.source, position, commands, copies)
            commands.append(
                PlannedCommand(
                    translate_plastic(geometry, geometry.position),
                    source,
                    expected_name=shape.name,
                    plastic_face=geometry.face,
                )
            )
            return len(commands) - 1
        if isinstance(geometry, HoleIR):
            if geometry.face is not None and position != (0, 0, 0):
                raise _copy_error("Attached holes require an unshifted receiver.")
            source = self._realize(geometry.source, position, commands, copies)
            x, y, z = geometry.entry
            px, py, pz = position
            commands.append(
                PlannedCommand(
                    HoleCommand(
                        (
                            native_scalar(add_scalar(x, px)),
                            native_scalar(add_scalar(y, py)),
                            native_scalar(add_scalar(z, pz)),
                        ),
                        geometry.direction,
                        None
                        if geometry.diameter is None
                        else native_scalar(geometry.diameter),
                        None
                        if isinstance(geometry.depth, Depth)
                        else native_scalar(geometry.depth),
                        options=_hole_options(geometry),
                    ),
                    source,
                    expected_name=shape.name,
                    hole_face=geometry.face,
                )
            )
            return len(commands) - 1
        if isinstance(geometry, ShellIR):
            source = self._realize(geometry.source, position, commands, copies)
            commands.append(
                PlannedCommand(
                    ShellCommand(
                        native_scalar(geometry.thickness),
                        tuple(
                            Face(geometry.source, face) for face in geometry.open_faces
                        ),
                    ),
                    source,
                    expected_name=shape.name,
                    shell=geometry,
                )
            )
            return len(commands) - 1
        if isinstance(geometry, EdgeModifierIR):
            if geometry.flip:
                raise ForgeError(
                    "BACKEND_UNSUPPORTED_OPERATION",
                    "Chamfer flip is not qualified on SolidCraft 0.50.0 (#184).",
                    "backend_translation",
                )
            members = geometry.edges.constituents()
            if geometry.edges.kind == "union" and any(
                member.kind == "points" for member in members
            ):
                raise ForgeError(
                    "BACKEND_UNSUPPORTED_OPERATION",
                    "Compose semantic edge selections, not fixed point picks.",
                    "backend_translation",
                )
            named_members = tuple(
                plan_named_member(
                    geometry.source, member, position, self._extrude.translate
                )
                for member in members
            )
            groups = tuple(group for group, _ in named_members)
            picks = tuple(dict.fromkeys(pick for group in groups for pick in group))
            source = self._realize(geometry.source, position, commands, copies)
            provenance, transforms = (
                _named_origin(commands, source) if picks else (None, ())
            )
            commands.append(
                PlannedCommand(
                    EdgeModifierCommand(
                        native_scalar(geometry.size),
                        geometry.edges,
                        kind=geometry.kind,
                        distance2=(
                            None
                            if geometry.distance2 is None
                            else native_scalar(geometry.distance2)
                        ),
                        flip=geometry.flip,
                        tangent_chain=geometry.tangent_chain,
                        name=shape.operation_name,
                    ),
                    source,
                    expected_name=shape.name,
                    named_picks=picks,
                    named_groups=groups,
                    operation_sources=tuple(
                        _operation_source(commands, source, str(member.names[0]))
                        if member.kind == "operation"
                        else None
                        for member in members
                    ),
                    face_pairs=tuple(
                        _face_pair(commands, source, member.names, operations)
                        if operations
                        else None
                        for member, (_, operations) in zip(
                            members, named_members, strict=True
                        )
                    ),
                    named_source=provenance,
                    named_transforms=transforms,
                    edge_owner=geometry.source,
                    join_edges=(
                        tuple(
                            _join_edge_plan(commands, source, geometry.source, member)
                            if member.kind == "join_between"
                            else None
                            for member in members
                        )
                        if any(member.kind == "join_between" for member in members)
                        else ()
                    ),
                )
            )
            return len(commands) - 1
        if isinstance(geometry, BodyMoveIR):
            source = self._realize(geometry.source, position, commands, copies)
            dx, dy, dz = geometry.offset
            move = MoveCommand(
                (native_scalar(dx), native_scalar(dy), native_scalar(dz)), None
            )
            commands.append(PlannedCommand(move, source))
            return len(commands) - 1
        if isinstance(geometry, RevolveIR):
            revolution = translate_revolve(geometry)
            revolve_command = replace(revolution.command, body_name=shape.name)
            commands.append(
                PlannedCommand(
                    revolve_command, revolution=revolution, expected_name=shape.name
                )
            )
            if position != (0, 0, 0):
                commands.append(
                    PlannedCommand(MoveCommand(position, None), len(commands) - 1)
                )
            return len(commands) - 1
        if isinstance(geometry, LoftIR):
            loft = translate_loft(geometry)
            loft_command = replace(loft.command, body_name=shape.name)
            commands.append(
                PlannedCommand(loft_command, loft=loft, expected_name=shape.name)
            )
            if position != (0, 0, 0):
                commands.append(
                    PlannedCommand(MoveCommand(position, None), len(commands) - 1)
                )
            return len(commands) - 1
        if isinstance(geometry, ExtrudeIR):
            if geometry.through_all or (
                isinstance(geometry.source, SketchIR)
                and isinstance(geometry.source.plane, Face)
            ):
                raise ForgeError(
                    "BACKEND_UNSUPPORTED_OPERATION",
                    "Use a native face extrusion on its exact Boolean source.",
                    "backend_translation",
                )
            extrusion = self._extrude.translate(geometry, f"Profile{len(commands) + 1}")
            command = replace(extrusion.command, body_name=shape.name)
            commands.append(
                PlannedCommand(command, extrusion=extrusion, expected_name=shape.name)
            )
            if position != (0, 0, 0):
                commands.append(
                    PlannedCommand(MoveCommand(position, None), len(commands) - 1)
                )
            return len(commands) - 1
        if not isinstance(geometry, BooleanIR):
            raise ForgeError(
                "BACKEND_UNSUPPORTED_OPERATION",
                f"No solid translator for {type(geometry).__name__}.",
                "backend_translation",
            )
        right_geometry = geometry.right.geometry
        if geometry.operation == "cut" and id(shape) in copies.pattern_sources:
            tool = geometry.right
            while isinstance(tool.geometry, BodyMoveIR):
                tool = tool.geometry.source
            if isinstance(tool.geometry, BooleanIR):
                leaves = _composed_cut_leaves(geometry.right, position, copies)
                if leaves is None or len(leaves) < 2 or shape.feature_name is not None:
                    raise _copy_error(
                        "Patterned composite cuts require an unnamed union of "
                        "placed cylinder or cone tools."
                    )
                target = self._realize(geometry.left, position, commands, copies)
                indices = []
                for leaf, center in leaves:
                    primitive = leaf.primitive_geometry()
                    translator = self._primitive_translator(primitive)
                    commands.append(
                        PlannedCommand(
                            translator.translate(primitive, center, "cut", None),
                            target,
                        )
                    )
                    target = len(commands) - 1
                    indices.append(target)
                copies.applied_results[id(shape)] = tuple(indices)
                return target
        if isinstance(right_geometry, RevolveIR):
            if (
                geometry.operation not in {"join", "cut"}
                or position != (0, 0, 0)
                or geometry.right.position != (0, 0, 0)
                or geometry.right.name is not None
                or id(geometry.right) in copies.dependencies
            ):
                raise ForgeError(
                    "BACKEND_UNSUPPORTED_OPERATION",
                    "Direct revolve requires an unshifted unnamed join or cut tool.",
                    "backend_translation",
                )
            left = self._realize(geometry.left, position, commands, copies)
            revolution = translate_revolve(right_geometry)
            revolve_command = replace(revolution.command, operation=geometry.operation)
            commands.append(
                PlannedCommand(
                    revolve_command,
                    left,
                    revolution=revolution,
                    expected_name=shape.name,
                )
            )
            return len(commands) - 1
        if isinstance(right_geometry, LoftIR):
            if (
                geometry.operation not in {"join", "cut"}
                or position != (0, 0, 0)
                or geometry.right.position != (0, 0, 0)
                or geometry.right.name is not None
                or id(geometry.right) in copies.dependencies
            ):
                raise ForgeError(
                    "BACKEND_UNSUPPORTED_OPERATION",
                    "Direct loft requires an unshifted unnamed join or cut tool.",
                    "backend_translation",
                )
            left = self._realize(geometry.left, position, commands, copies)
            loft = translate_loft(right_geometry)
            loft_command = replace(loft.command, operation=geometry.operation)
            commands.append(
                PlannedCommand(
                    loft_command,
                    left,
                    loft=loft,
                    expected_name=shape.name,
                )
            )
            return len(commands) - 1
        if (
            isinstance(right_geometry, AttachmentIR)
            and right_geometry.requires_observed_support
        ):
            if (
                right_geometry.target.owner is not geometry.left
                or geometry.operation != "join"
                or position != (0, 0, 0)
            ):
                raise _copy_error(
                    "Composite attachment requires its exact join receiver."
                )
            left = self._realize(geometry.left, position, commands, copies)
            right = self._native_attachment(geometry.right, left, commands, copies)
            commands.append(PlannedCommand(CombineCommand("join"), left, right))
            return len(commands) - 1
        if (
            isinstance(right_geometry, ExtrudeIR)
            and isinstance(right_geometry.source, SketchIR)
            and isinstance(right_geometry.source.plane, (Face, Reference))
            and (
                right_geometry.through_all
                or isinstance(right_geometry.source.plane, Face)
                or right_geometry.source.plane.is_extrusion_datum
            )
        ):
            plane = right_geometry.source.plane
            historical_cap = (
                isinstance(plane, Reference)
                and plane.is_extrusion_datum
                and not right_geometry.through_all
                and _has_material_owner(geometry.left, plane.owner)
            )
            if (
                (plane.owner is not geometry.left and not historical_cap)
                or geometry.operation not in {"join", "cut"}
                or position != (0, 0, 0)
                or geometry.right.position != (0, 0, 0)
                or geometry.right.name is not None
                or id(geometry.right) in copies.dependencies
            ):
                raise ForgeError(
                    "BACKEND_UNSUPPORTED_OPERATION",
                    "Face extrusion requires the exact unshifted Boolean source.",
                    "backend_translation",
                )
            left = self._realize(geometry.left, position, commands, copies)
            extrusion = self._extrude.translate(right_geometry)
            command = replace(extrusion.command, operation=geometry.operation)
            commands.append(
                PlannedCommand(
                    command, left, extrusion=extrusion, expected_name=shape.name
                )
            )
            return len(commands) - 1
        if (
            geometry.operation == "cut"
            and isinstance(right_geometry, ExtrudeIR)
            and isinstance(right_geometry.source, SketchIR)
            and isinstance(right_geometry.source.plane, Plane)
            and len(right_geometry.source.entities) > 1
            and not right_geometry.source.patterns
            and not right_geometry.through_all
            and position == (0, 0, 0)
            and geometry.right.position == (0, 0, 0)
            and geometry.right.name is None
            and geometry.right.feature_name is None
            and geometry.right.operation_name is None
            and geometry.right.material is None
            and geometry.right.appearance is None
            and id(geometry.right) not in copies.dependencies
        ):
            # A detached multi-region tool need not create separate bodies.
            # Bind its native extrusion directly to the material receiver.
            left = self._realize(geometry.left, position, commands, copies)
            extrusion = self._extrude.translate(right_geometry)
            command = replace(extrusion.command, operation="cut")
            commands.append(
                PlannedCommand(
                    command, left, extrusion=extrusion, expected_name=shape.name
                )
            )
            return len(commands) - 1
        # A union can use its completed right subtree as the native target.
        # This preserves the authored grouping without a temporary primitive body.
        if (
            geometry.operation == "join"
            and shape.name is None
            and id(geometry.left) not in copies.dependencies
            and not isinstance(
                geometry.left.geometry,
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
            and isinstance(geometry.right.geometry, BooleanIR)
        ):
            right = self._realize(geometry.right, position, commands, copies)
            return self._apply(geometry.left, position, "join", right, commands, copies)
        left = self._realize(geometry.left, position, commands, copies)
        return self._apply(
            geometry.right, position, geometry.operation, left, commands, copies
        )

    def _apply(
        self,
        shape: ShapeIR,
        parent: tuple[float, float, float],
        operation: str,
        target: int,
        commands: list[PlannedCommand],
        copies: "_CopyPlan",
    ) -> int:
        """Apply a primitive directly or realize a composite tool then combine.

        The returned index identifies the operation's observed result.
        """
        geometry = shape.geometry
        if isinstance(geometry, AttachmentIR) and geometry.requires_observed_support:
            raise _copy_error("Composite attachment needs its exact live support.")
        if id(shape) not in copies.dependencies and not isinstance(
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
            primitive = shape.primitive_geometry()
            translator = self._primitive_translator(primitive)
            commands.append(
                PlannedCommand(
                    translator.translate(
                        primitive, _primitive_position(shape, parent), operation, None
                    ),
                    target,
                )
            )
        else:
            tool = self._realize(shape, parent, commands, copies)
            commands.append(PlannedCommand(CombineCommand(operation), target, tool))
        return len(commands) - 1

    def _primitive_translator(self, geometry: object) -> PrimitiveTranslator[Any]:
        """Select a registered translator or fail before executing commands."""
        translator = self._translators.get(type(geometry))
        if translator is None:
            raise ForgeError(
                "BACKEND_UNSUPPORTED_OPERATION",
                f"No solid translator for {type(geometry).__name__}.",
                "backend_translation",
            )
        return translator


@dataclass
class _CopyPlan:
    """Track only explicit copy dependencies by authored object identity."""

    dependencies: dict[int, list[ShapeIR]] = field(default_factory=dict)
    results: dict[int, int] = field(default_factory=dict)
    seen: set[int] = field(default_factory=set)
    names: set[str] = field(default_factory=set)
    named_features: dict[str, int] = field(default_factory=dict)
    pattern_sources: set[int] = field(default_factory=set)
    applied_results: dict[int, tuple[int, ...]] = field(default_factory=dict)

    def collect(self, shape: ShapeIR) -> None:
        if id(shape) in self.seen:
            return
        self.seen.add(id(shape))
        if shape.name is not None:
            self.names.add(shape.name)
        geometry = shape.geometry
        if isinstance(geometry, BodyPatternIR) and geometry.source_step is not None:
            self.pattern_sources.add(id(geometry.feature_source()))
        if isinstance(geometry, BodyCopyIR):
            self.dependencies.setdefault(id(geometry.source), []).append(shape)
        if isinstance(
            geometry,
            (
                BodyCopyIR,
                BodyRenameIR,
                BodyMoveIR,
                BodyMirrorIR,
                BodyRotateIR,
                BodyPatternIR,
                EdgeModifierIR,
                ShellIR,
                HoleIR,
                PlasticIR,
            ),
        ):
            self.collect(geometry.source)
        elif isinstance(geometry, BooleanIR):
            self.collect(geometry.left)
            self.collect(geometry.right)

    def mirror_source_name(self, name: str, index: int) -> str:
        """Reserve a deterministic temporary historical source label."""
        while True:
            candidate = f"__forge_mirror_{index}_{name[:80]}"
            if candidate not in self.names:
                self.names.add(candidate)
                return candidate
            index += 1


def _composed_cut_leaves(
    shape: ShapeIR, offset: ScalarXYZ, copies: _CopyPlan
) -> list[tuple[ShapeIR, ScalarXYZ]] | None:
    """Distribute relative moves over an unnamed primitive union only."""
    if (
        id(shape) in copies.dependencies
        or shape.name is not None
        or shape.feature_name is not None
        or shape.operation_name is not None
        or shape.material is not None
        or shape.appearance is not None
    ):
        return None
    geometry = shape.geometry
    x, y, z = offset
    if isinstance(geometry, (CylinderIR, ConeIR)):
        px, py, pz = shape.primitive_center_coordinates()
        return [(shape, (add_scalar(x, px), add_scalar(y, py), add_scalar(z, pz)))]
    px, py, pz = shape.position
    offset = (add_scalar(x, px), add_scalar(y, py), add_scalar(z, pz))
    if isinstance(geometry, BodyMoveIR):
        dx, dy, dz = geometry.offset
        x, y, z = offset
        return _composed_cut_leaves(
            geometry.source,
            (add_scalar(x, dx), add_scalar(y, dy), add_scalar(z, dz)),
            copies,
        )
    if isinstance(geometry, BooleanIR) and geometry.operation == "join":
        left = _composed_cut_leaves(geometry.left, offset, copies)
        right = _composed_cut_leaves(geometry.right, offset, copies)
        if left is not None and right is not None:
            return left + right
    return None


def _component_presentation(
    commands: list[PlannedCommand], roots: list[int], owner: ComponentIR
) -> None:
    """Resolve explicit inherited annotations before applying owner defaults."""
    explicit: list[tuple[MaterialIR | None, str | None]] = []
    for index, step in enumerate(commands):
        inherited = explicit[step.target] if step.target is not None else (None, None)
        material = step.material or inherited[0]
        appearance = step.appearance or inherited[1]
        explicit.append((material, appearance))
        if index not in roots:
            continue
        if (
            isinstance(step.command, PatternCommand)
            and not step.command.feature_sources
        ):
            raise _copy_error("Component presentation requires single-body roots.")
        commands[index] = replace(
            step,
            material=material or owner.material,
            appearance=appearance or owner.appearance,
        )


def _presentation(step: PlannedCommand, shape: ShapeIR) -> PlannedCommand:
    if shape.material is None and shape.appearance is None:
        return step
    if isinstance(step.command, PatternCommand) and not step.command.feature_sources:
        raise _copy_error("Presentation requires exactly one final body.")
    return replace(
        step,
        material=shape.material,
        appearance=shape.appearance,
        presentation_owner=id(shape),
    )


def _join_edge_plan(
    commands: list[PlannedCommand], source: int, owner: ShapeIR, selection: Edges
) -> JoinEdgePlan:
    """Map the authored join ordinal to independently realized native bodies."""
    selected = owner.join_edge_index(selection)
    joins: list[int] = []
    for _ in owner.join_operands()[1:]:
        step = commands[source]
        if (
            not isinstance(step.command, CombineCommand)
            or step.command.operation != "join"
            or step.target is None
            or step.tool is None
        ):
            raise _named_history_error(
                "Join edge provenance requires separately realized join operands."
            )
        joins.append(source)
        source = step.target
    joins.reverse()
    return JoinEdgePlan(tuple(joins), joins[selected], selection.faces)


def _operation_source(commands: list[PlannedCommand], source: int, name: str) -> int:
    """Bind the exact earlier operation on this receiver's command history."""
    matches: list[int] = []
    while True:
        step = commands[source]
        command = step.command
        if isinstance(command, EdgeModifierCommand) and command.name == name:
            matches.append(source)
        if (
            not isinstance(
                command,
                (
                    EdgeModifierCommand,
                    HoleCommand,
                    MoveCommand,
                    RotateCommand,
                    RenameBodyCommand,
                ),
            )
            and getattr(command, "operation", None) != "cut"
        ):
            break
        if step.target is None:
            break
        source = step.target
    if len(matches) != 1:
        raise _named_history_error("Expected one exact named operation on receiver.")
    return matches[0]


def _face_pair(
    commands: list[PlannedCommand],
    source: int,
    names: tuple[object, ...],
    operations: tuple[str, ...],
) -> tuple[int | str, int | str]:
    """Bind operation operands to prior command indices and keep profile names."""
    first, second = names
    if not isinstance(first, str) or not isinstance(second, str):
        raise _named_history_error("Expected exact face provenance names.")
    return (
        _operation_source(commands, source, first) if first in operations else first,
        _operation_source(commands, source, second) if second in operations else second,
    )


def _named_origin(
    commands: list[PlannedCommand], source: int
) -> tuple[int, tuple[Matrix4, ...]]:
    """Trace exact target history and retain only supported rigid transforms."""
    transforms: list[Matrix4] = []
    while True:
        step = commands[source]
        command = step.command
        if step.extrusion is not None and step.target is None:
            return source, tuple(reversed(transforms))
        if isinstance(command, MoveCommand):
            x, y, z = command.offset
            if not all(isinstance(value, (int, float)) for value in (x, y, z)):
                raise _named_history_error("Symbolic body moves are not qualified.")
            assert isinstance(x, (int, float))
            assert isinstance(y, (int, float))
            assert isinstance(z, (int, float))
            transforms.append(((1, 0, 0, x), (0, 1, 0, y), (0, 0, 1, z), (0, 0, 0, 1)))
        elif isinstance(command, RotateCommand):
            if command.matrix is None:
                raise _named_history_error("Symbolic body rotations are not qualified.")
            transforms.append(command.matrix)
        elif not isinstance(
            command, (EdgeModifierCommand, HoleCommand, RenameBodyCommand)
        ) and (getattr(command, "operation", None) != "cut"):
            raise _named_history_error("Unsupported named material history.")
        if step.target is None:
            raise _named_history_error("Missing observed extrusion source.")
        source = step.target


def _named_history_error(message: str) -> ForgeError:
    return ForgeError("BACKEND_UNSUPPORTED_OPERATION", message, "backend_translation")


def _available(index: int, commands: list[PlannedCommand]) -> bool:
    return not any(
        step.tool == index
        or (
            step.target == index
            and not isinstance(step.command, (CopyBodyCommand, MirrorCommand))
        )
        for step in commands[index + 1 :]
    )


def _copy_error(message: str) -> ForgeError:
    return ForgeError("INVALID_BODY_COPY", message, "backend_translation")


def _position(
    shape: ShapeIR, parent: tuple[float, float, float]
) -> tuple[float, float, float]:
    if not isinstance(shape, ShapeIR):
        raise ForgeError(
            "BACKEND_UNSUPPORTED_OPERATION",
            "Expected a typed ShapeIR.",
            "backend_translation",
        )
    x, y, z = parent
    try:
        px, py, pz = shape.center_position()
    except ForgeError as error:
        if error.code != "SYMBOLIC_GEOMETRY_UNSUPPORTED":
            raise
        raise ForgeError(
            "BACKEND_UNSUPPORTED_OPERATION",
            "Native placement requires a numeric relative reference frame.",
            "backend_translation",
            details={"geometry": type(shape.geometry).__name__},
        ) from error
    return (x + px, y + py, z + pz)


def _primitive_position(
    shape: ShapeIR, parent: tuple[float, float, float]
) -> ScalarXYZ:
    x, y, z = parent
    if isinstance(shape.geometry, (AttachmentIR, AlignmentIR)):
        return _position(shape, parent)
    px, py, pz = shape.primitive_center_coordinates()
    return (add_scalar(x, px), add_scalar(y, py), add_scalar(z, pz))


def _hole_options(geometry: HoleIR) -> tuple[tuple[str, object], ...]:
    options = geometry.options
    params: dict[str, object] = {}
    if isinstance(options, CounterboreIR):
        params.update(
            type="counterbore",
            cb_diameter=native_scalar(options.diameter),
            cb_depth=native_scalar(options.depth),
        )
    elif isinstance(options, CountersinkIR):
        params.update(
            type="countersink",
            cs_diameter=native_scalar(options.diameter),
            cs_angle=native_scalar(options.angle, "deg"),
        )
    elif isinstance(options, HoleThreadIR):
        params.update(thread=options.thread, hand=options.hand, modeled=options.modeled)
        if options.depth is not None:
            params["thread_depth"] = native_scalar(options.depth)
        if options.ease_out is not None:
            params["ease_out"] = (
                options.ease_out
                if isinstance(options.ease_out, str)
                else native_scalar(options.ease_out)
            )
    return tuple(params.items())


def _has_material_owner(current: ShapeIR, owner: ShapeIR) -> bool:
    """Find an exact historical receiver before any later rigid transformation."""
    while current is not owner:
        if current.position != (0, 0, 0):
            return False
        geometry = current.geometry
        if isinstance(geometry, BooleanIR) and geometry.operation in {"join", "cut"}:
            current = geometry.left
        elif isinstance(
            geometry,
            (HoleIR, PlasticIR, ShellIR, EdgeModifierIR, BodyPatternIR, BodyRenameIR),
        ):
            current = geometry.source
        else:
            return False
    return True
