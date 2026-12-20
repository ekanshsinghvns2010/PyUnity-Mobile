from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple

from engine.ecs import Renderable, Scene, Transform3D
from engine.mesh_assets import MeshData, Vec3Tuple, build_box, build_grid, build_plane
from engine.software_3d_view import SoftCamera3D


class MeshRegistry:
    def __init__(self) -> None:
        self._meshes: Dict[str, MeshData] = {
            "box": build_box(1.4, 1.4, 1.4, "Box"),
            "cube": build_box(1.4, 1.4, 1.4, "Cube"),
            "capsule": build_box(0.9, 1.8, 0.9, "Capsule"),
            "sphere": build_box(1.4, 1.4, 1.4, "SphereMesh"),
            "plane": build_plane(4.0, 4.0, "Plane"),
            "grid": build_grid(6, 6, 0.8, "Grid"),
        }

    def register(self, key: str, mesh: MeshData) -> None:
        self._meshes[key] = mesh

    def get(self, key: str) -> Optional[MeshData]:
        return self._meshes.get(key.lower())


def _transform_local_to_world(pt: Vec3Tuple, tr: Transform3D) -> Vec3Tuple:
    x = pt[0] * tr.sx
    y = pt[1] * tr.sy
    z = pt[2] * tr.sz

    rx = math.radians(tr.rx)
    ry = math.radians(tr.ry)
    rz = math.radians(tr.rz)

    # Pitch (X)
    cx, sx = math.cos(rx), math.sin(rx)
    y, z = y * cx - z * sx, y * sx + z * cx

    # Yaw (Y)
    cy, sy = math.cos(ry), math.sin(ry)
    x, z = x * cy + z * sy, -x * sy + z * cy

    # Roll (Z)
    cz, sz = math.cos(rz), math.sin(rz)
    x, y = x * cz - y * sz, x * sz + y * cz

    return (x + tr.px, y + tr.py, z + tr.pz)


def _world_to_view(pt: Vec3Tuple, cam: SoftCamera3D) -> Vec3Tuple:
    # Camera sits at (cam.x, cam.y, cam.z) looking along +Z when yaw=0, pitch=0
    dx = pt[0] - cam.x
    dy = pt[1] - cam.y
    dz = pt[2] - cam.z

    yaw = math.radians(-cam.yaw_deg)
    pitch = math.radians(-cam.pitch_deg)

    cy, sy = math.cos(yaw), math.sin(yaw)
    x1 = dx * cy + dz * sy
    z1 = -dx * sy + dz * cy

    cp, sp = math.cos(pitch), math.sin(pitch)
    y2 = dy * cp - z1 * sp
    z2 = dy * sp + z1 * cp

    return (x1, y2, z2)


def _project_view_point(
    vpt: Vec3Tuple,
    cam: SoftCamera3D,
    width: int,
    height: int,
) -> Optional[Tuple[int, int, float]]:
    vx, vy, vz = vpt
    if vz <= cam.near_plane:
        return None

    fov_tan = math.tan(math.radians(cam.fov_deg) * 0.5)
    aspect_term = (width / max(1, height)) * 0.52  # terminal chars are taller than wide
    px_ndc = (vx / (vz * fov_tan)) * aspect_term
    py_ndc = vy / (vz * fov_tan)

    sx = int((0.5 + px_ndc * 0.5) * (width - 1))
    sy = int((0.5 - py_ndc * 0.5) * (height - 1))

    if 0 <= sx < width and 0 <= sy < height:
        return (sx, sy, vz)
    return None


def _depth_char(z_avg: float) -> str:
    if z_avg < 4.5:
        return "#"
    if z_avg < 8.5:
        return "+"
    return "."


def _draw_segment(
    canvas: List[List[str]],
    zbuf: List[List[float]],
    p0: Tuple[int, int, float],
    p1: Tuple[int, int, float],
    force_char: Optional[str] = None,
) -> None:
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    h = len(canvas)
    w = len(canvas[0])

    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        t = i / steps
        x = int(round(x0 + (x1 - x0) * t))
        y = int(round(y0 + (y1 - y0) * t))
        z = z0 + (z1 - z0) * t
        if 0 <= x < w and 0 <= y < h:
            if z < zbuf[y][x]:
                zbuf[y][x] = z
                canvas[y][x] = force_char or _depth_char(z)


def render_scene_perspective(
    scene: Scene,
    cam: SoftCamera3D,
    registry: Optional[MeshRegistry] = None,
    width: int = 56,
    height: int = 22,
    show_floor_grid: bool = True,
) -> str:
    reg = registry or MeshRegistry()
    w = max(20, width)
    h = max(10, height)
    canvas = [[" " for _ in range(w)] for _ in range(h)]
    zbuf = [[1e9 for _ in range(w)] for _ in range(h)]

    if show_floor_grid:
        # Perspective ground grid stretching into depth (+Z)
        floor_y = -1.3
        for gx in range(-4, 5):
            pa = _project_view_point(_world_to_view((gx * 1.2, floor_y, 1.0), cam), cam, w, h)
            pb = _project_view_point(_world_to_view((gx * 1.2, floor_y, 14.0), cam), cam, w, h)
            if pa and pb:
                _draw_segment(canvas, zbuf, pa, pb, ".")
        for gz in range(2, 15, 2):
            pa = _project_view_point(_world_to_view((-4.8, floor_y, float(gz)), cam), cam, w, h)
            pb = _project_view_point(_world_to_view((4.8, floor_y, float(gz)), cam), cam, w, h)
            if pa and pb:
                _draw_segment(canvas, zbuf, pa, pb, ".")

    for ent in scene.entities:
        if not ent.active:
            continue
        tr = ent.get_component(Transform3D)
        rend = ent.get_component(Renderable)
        if tr is None or rend is None or not rend.enabled:
            continue

        mesh = reg.get(rend.mesh_or_sprite)
        if mesh is None:
            continue

        projected: List[Optional[Tuple[int, int, float]]] = []
        for v in mesh.vertices:
            wpt = _transform_local_to_world(v, tr)
            vpt = _world_to_view(wpt, cam)
            projected.append(_project_view_point(vpt, cam, w, h))

        for i0, i1, i2 in mesh.indices:
            for a, b in ((i0, i1), (i1, i2), (i2, i0)):
                pa, pb = projected[a], projected[b]
                if pa and pb:
                    _draw_segment(canvas, zbuf, pa, pb)

        for p in projected:
            if p:
                sx, sy, sz = p
                if sz <= zbuf[sy][sx] + 0.25:
                    zbuf[sy][sx] = sz
                    canvas[sy][sx] = "@"

    border = "+" + "-" * w + "+"
    lines = [border] + ["|" + "".join(row[:w]).ljust(w) + "|" for row in canvas] + [border]
    return "\n".join(lines)
