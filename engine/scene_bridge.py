from __future__ import annotations

import json
from pathlib import Path

from engine.ecs import Renderable, RigidBody, Scene, Transform3D


def import_android_scene(filepath: str) -> Scene:
    path = Path(filepath)
    raw = json.loads(path.read_text(encoding="utf-8"))
    scene = Scene(raw.get("scene_name", "ImportedScene"))

    for item in raw.get("entities", []):
        name = item.get("name", "Entity")
        ent = scene.create_entity(name, tag=item.get("tag", "Untagged"))
        if "id" in item:
            ent.id = str(item["id"])

        px = float(item.get("px", item.get("x", 0.0)))
        py = float(item.get("py", item.get("y", 0.0)))
        pz = float(item.get("pz", item.get("z", 0.0)))
        vx = float(item.get("vx", 0.0))
        vy = float(item.get("vy", 0.0))
        vz = float(item.get("vz", 0.0))
        use_gravity = bool(item.get("use_gravity", False))

        ent.add_component(Transform3D(px=px, py=py, pz=pz))
        ent.add_component(RigidBody(vx=vx, vy=vy, vz=vz, use_gravity=use_gravity))
        ent.add_component(Renderable(mesh_or_sprite="sphere"))

    return scene
