from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Type, TypeVar

from engine.core import EngineContext

C = TypeVar("C")


@dataclass
class Component:
    enabled: bool = True

    def to_dict(self) -> Dict[str, Any]:
        data: Dict[str, Any] = {"type": self.__class__.__name__, "enabled": self.enabled}
        for k, v in self.__dict__.items():
            if k != "enabled":
                data[k] = v
        return data


@dataclass
class Transform2D(Component):
    x: float = 0.0
    y: float = 0.0
    rotation: float = 0.0
    scale_x: float = 1.0
    scale_y: float = 1.0


@dataclass
class Transform3D(Component):
    px: float = 0.0
    py: float = 0.0
    pz: float = 0.0
    rx: float = 0.0
    ry: float = 0.0
    rz: float = 0.0
    sx: float = 1.0
    sy: float = 1.0
    sz: float = 1.0


@dataclass
class RigidBody(Component):
    vx: float = 0.0
    vy: float = 0.0
    vz: float = 0.0
    mass: float = 1.0
    use_gravity: bool = False
    is_static: bool = False


@dataclass
class Renderable(Component):
    mesh_or_sprite: str = "cube"
    color: str = "#4CAF50"
    layer: int = 0


@dataclass
class ScriptComponent(Component):
    code: str = ""
    _compiled: Optional[Dict[str, Any]] = field(default=None, repr=False, compare=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "ScriptComponent",
            "enabled": self.enabled,
            "code": self.code,
        }


class Entity:
    def __init__(self, entity_id: str, name: str, tag: str = "Untagged") -> None:
        self.id = entity_id
        self.name = name
        self.tag = tag
        self.active = True
        self._components: Dict[Type[Component], Component] = {}

    def add_component(self, comp: Component) -> Component:
        self._components[type(comp)] = comp
        return comp

    def get_component(self, comp_type: Type[C]) -> Optional[C]:
        comp = self._components.get(comp_type)
        return comp if isinstance(comp, comp_type) else None

    def has_component(self, comp_type: Type[Component]) -> bool:
        return comp_type in self._components

    def all_components(self) -> List[Component]:
        return list(self._components.values())


class System:
    def on_init(self, ctx: EngineContext, scene: "Scene") -> None:
        pass

    def on_update(self, ctx: EngineContext, scene: "Scene", dt: float) -> None:
        pass

    def on_shutdown(self, ctx: EngineContext, scene: "Scene") -> None:
        pass


class Scene:
    def __init__(self, name: str) -> None:
        self.name = name
        self.entities: List[Entity] = []
        self._counter = 0

    def create_entity(self, name: str, tag: str = "Untagged") -> Entity:
        self._counter += 1
        ent = Entity(f"ent_{self._counter}", name, tag)
        self.entities.append(ent)
        return ent

    def find_by_name(self, name: str) -> Optional[Entity]:
        for ent in self.entities:
            if ent.name == name:
                return ent
        return None


class SceneManager:
    def __init__(self, ctx: EngineContext) -> None:
        self.ctx = ctx
        self.scenes: Dict[str, Scene] = {}
        self.active_scene: Optional[Scene] = None

    def register_scene(self, scene: Scene) -> None:
        self.scenes[scene.name] = scene
        if self.active_scene is None:
            self.active_scene = scene

    def load_scene(self, name: str) -> bool:
        if name not in self.scenes:
            self.ctx.logger.error(f"Scene '{name}' not found.")
            return False
        prev = self.active_scene.name if self.active_scene else None
        self.active_scene = self.scenes[name]
        self.ctx.events.emit("scene_loaded", prev, name)
        self.ctx.logger.info(f"Loaded scene '{name}'.")
        return True
