import json
from pathlib import Path
from typing import Any, Dict

from engine.ecs import (
    Component,
    Renderable,
    RigidBody,
    Scene,
    ScriptComponent,
    Transform2D,
    Transform3D,
)

COMPONENT_MAP = {
    "Transform2D": Transform2D,
    "Transform3D": Transform3D,
    "RigidBody": RigidBody,
    "Renderable": Renderable,
    "ScriptComponent": ScriptComponent,
}


def _component_from_dict(data: Dict[str, Any]) -> Component:
    ctype = data.get("type", "")
    cls = COMPONENT_MAP.get(ctype)
    if cls is None:
        raise ValueError(f"Unknown component type: {ctype}")
    kwargs = {k: v for k, v in data.items() if k != "type"}
    return cls(**kwargs)  # type: ignore[arg-type]


def save_scene(scene: Scene, filepath: str) -> Path:
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "scene_name": scene.name,
        "entities": [
            {
                "id": ent.id,
                "name": ent.name,
                "tag": ent.tag,
                "active": ent.active,
                "components": [comp.to_dict() for comp in ent.all_components()],
            }
            for ent in scene.entities
        ],
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


def load_scene(filepath: str) -> Scene:
    path = Path(filepath)
    raw = json.loads(path.read_text(encoding="utf-8"))
    scene = Scene(raw.get("scene_name", "Untitled"))
    for item in raw.get("entities", []):
        ent = scene.create_entity(item["name"], item.get("tag", "Untagged"))
        ent.id = item.get("id", ent.id)
        ent.active = item.get("active", True)
        for comp_data in item.get("components", []):
            ent.add_component(_component_from_dict(comp_data))
    return scene
