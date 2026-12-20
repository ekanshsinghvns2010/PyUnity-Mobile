from __future__ import annotations

import math
import time

from engine.ecs import Renderable, Scene, Transform3D
from engine.scene_3d_renderer import MeshRegistry, render_scene_perspective
from engine.software_3d_view import SoftCamera3D


def build_perspective_scene() -> Scene:
    scene = Scene("Perspective3D")

    # Near cube on left
    near_cube = scene.create_entity("NearCube", tag="Player")
    near_cube.add_component(Transform3D(px=-1.3, py=0.0, pz=3.6, rx=22.0, ry=35.0, rz=0.0))
    near_cube.add_component(Renderable(mesh_or_sprite="box"))

    # Mid cube on right
    mid_cube = scene.create_entity("MidCube", tag="Prop")
    mid_cube.add_component(Transform3D(px=1.4, py=0.1, pz=6.2, rx=15.0, ry=-25.0, rz=0.0))
    mid_cube.add_component(Renderable(mesh_or_sprite="cube"))

    # Far cube deeper along +Z to show perspective foreshortening
    far_cube = scene.create_entity("FarCube", tag="Prop")
    far_cube.add_component(Transform3D(px=0.0, py=0.3, pz=9.5, rx=10.0, ry=45.0, rz=0.0))
    far_cube.add_component(Renderable(mesh_or_sprite="box"))

    return scene


def run_viewer(frames: int = 120, delay: float = 0.07) -> None:
    scene = build_perspective_scene()
    registry = MeshRegistry()
    cam = SoftCamera3D(x=0.0, y=0.6, z=-1.5, yaw_deg=0.0, pitch_deg=-8.0, fov_deg=60.0, near_plane=0.3)

    near_tr = scene.find_by_name("NearCube").get_component(Transform3D)
    mid_tr = scene.find_by_name("MidCube").get_component(Transform3D)
    far_tr = scene.find_by_name("FarCube").get_component(Transform3D)

    try:
        for i in range(frames):
            t = i * delay
            if near_tr:
                near_tr.ry = (near_tr.ry + 4.0) % 360.0
                near_tr.py = 0.25 * math.sin(t * 2.2)
            if mid_tr:
                mid_tr.ry = (mid_tr.ry - 3.0) % 360.0
            if far_tr:
                far_tr.ry = (far_tr.ry + 2.5) % 360.0

            cam.x = 1.4 * math.sin(t * 0.8)
            cam.yaw_deg = -10.0 * math.sin(t * 0.8)

            out = render_scene_perspective(
                scene,
                cam,
                registry=registry,
                width=52,
                height=20,
                show_floor_grid=True,
            )
            print("\033[H\033[J" + out, flush=True)
            print(
                f"Frame {i+1}/{frames} | # near | + mid | . far | "
                f"CamX={cam.x:+.1f} Yaw={cam.yaw_deg:+.1f}"
            )
            time.sleep(delay)
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    run_viewer()
