"""Native extrusion with explicit observed sketch and curve inputs."""

from dataclasses import dataclass, replace

from forge.backend.solidcraft.commands.command import Command


@dataclass(frozen=True)
class ExtrudeCommand(Command):
    """Extrude selected authored profiles in one native feature."""

    distance: float | str | None
    direction: str
    distance2: float | None = None
    sketch: int | None = None
    profiles: tuple[tuple[str, ...], ...] = ()
    body_name: str | None = None
    operation: str = "new"
    target: str | None = None
    through_all: bool = False
    all_profiles: bool = False
    points: tuple[tuple[float, float], ...] = ()
    taper: float | str = 0

    def bind(self, target: str | None, tool: str | None) -> "ExtrudeCommand":
        """Bind an explicit observed target for an attached Boolean."""
        if tool is not None or (self.operation == "new") != (target is None):
            raise ValueError("Invalid native extrusion target.")
        return replace(self, target=target)

    def bind_sketch(
        self, identity: int, profiles: tuple[tuple[str, ...], ...]
    ) -> "ExtrudeCommand":
        """Bind the sketch ID and observed boundary identities."""
        return replace(self, sketch=identity, profiles=profiles)

    def to_dict(self) -> dict[str, object]:
        """Emit native extent and actual sketch reference."""
        if self.sketch is None:
            raise ValueError("Native sketch has not been bound.")
        params: dict[str, object] = {
            "sketch": self.sketch,
            "direction": self.direction,
            "operation": self.operation,
        }
        if self.distance is not None:
            params["distance"] = self.distance
        if self.through_all:
            params["through_all"] = True
        if self.target is not None:
            params["targets"] = [self.target]
        if self.body_name is not None:
            params["body_name"] = self.body_name
        if self.distance2 is not None:
            params["distance2"] = self.distance2
        if self.taper != 0:
            params["taper"] = self.taper
        if (
            sum(
                bool(value) for value in (self.all_profiles, self.profiles, self.points)
            )
            > 1
        ):
            raise ValueError("Profile selection modes are mutually exclusive.")
        if self.all_profiles:
            params["profiles"] = "all"
        elif self.points:
            params["profiles"] = [{"point": list(point)} for point in self.points]
        elif self.profiles:
            params["profiles"] = [
                {"curves": list(boundary)} for boundary in self.profiles
            ]
        return {"command": "solid.extrude", "params": params}
