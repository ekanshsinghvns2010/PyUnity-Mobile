from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Optional, Tuple

from engine.mesh_assets import MeshData, Vec3Tuple


@dataclass
class SoftCamera3D:
    x: float = 0.0
    y: float = 0.0
    z: float = -3.8
    yaw_deg: float = 0.0
    pitch_deg: float = 0.0
    fov_deg: float = 65.0
    near_plane: float = 0.2


def rotate_point_euler(
    pt: Vec3Tuple, rx_deg: float = 0.0, ry_deg: float = 0.0, rz_deg: float = 0.0
) -> Vec3Tuple:
    x, y, z = pt
    rx = math.radians(rx_deg)
    ry = math.radians(ry_deg)
    rz = math.radians(rz_deg)

    # Rotate around X
    cy, sy = math.cos(rx), math.sin(rx)
    y, z = y * cy - z * sy, y * sy + z * cy

    # Rotate around Y
    cx, sx = math.cos(ry), math.sin(ry)
    x, z = x * cx + z * sx, -x * sx + z * cx

    # Rotate around Z
    cz, sz = math.cos(rz), math.sin(rz)
    x, y = x * cz - y * sz, x * sz + y * cz

    return (x, y, z)


def project_point(
    pt: Vec3Tuple,
    cam: SoftCamera3D,
    width: int = 44,
    height: int = 20,
) -> Optional[Tuple[int, int, float]]:
    # Translate relative to camera
    tx = pt[0] - cam.x
    ty = pt[1] - cam.y
    tz = pt[2] - cam.z

    # Apply inverse camera rotation
    vx, vy, vz = rotate_point_euler((tx, ty, tz), -cam.pitch_deg, -cam.yaw_deg, 0.0)
    if vz <= cam.near_plane:
        return None

    scale = 1.0 / math.tan(math.radians(cam.fov_deg) * 0.5)
    # Compensate for terminal characters being roughly twice as tall as wide
    aspect_char = 2.0
    ndc_x = (vx * scale) / vz
    ndc_y = (vy * scale * aspect_char) / vz

    sx = int((ndc_x * 0.5 + 0.5) * (width - 1))
    sy = int((-ndc_y * 0.5 + 0.5) * (height - 1))

    if 0 <= sx < width and 0 <= sy < height:
        return (sx, sy, vz)
    return None


def _draw_line(
    canvas: List[List[str]],
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    char: str = ".",
) -> None:
    height = len(canvas)
    width = len(canvas[0])
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy

    while True:
        if 0 <= x0 < width and 0 <= y0 < height:
            if canvas[y0][x0] == " ":
                canvas[y0][x0] = char
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def render_mesh_ascii(
    mesh: MeshData,
    cam: SoftCamera3D,
    obj_pos: Vec3Tuple = (0.0, 0.0, 0.0),
    obj_rot_deg: Vec3Tuple = (0.0, 0.0, 0.0),
    width: int = 44,
    height: int = 20,
    edge_char: str = "+",
    vert_char: str = "@",
) -> str:
    canvas = [[" " for _ in range(width)] for _ in range(height)]
    projected: List[Optional[Tuple[int, int, float]]] = []

    for v in mesh.vertices:
        rv = rotate_point_euler(v, obj_rot_deg[0], obj_rot_deg[1], obj_rot_deg[2])
        wv = (rv[0] + obj_pos[0], rv[1] + obj_pos[1], rv[2] + obj_pos[2])
        projected.append(project_point(wv, cam, width, height))

    # Draw triangle edges
    for i0, i1, i2 in mesh.indices:
        p0, p1, p2 = projected[i0], projected[i1], projected[i2]
        if p0 and p1:
            _draw_line(canvas, p0[0], p0[1], p1[0], p1[1], edge_char)
        if p1 and p2:
            _draw_line(canvas, p1[0], p1[1], p2[0], p2[1], edge_char)
        if p2 and p0:
            _draw_line(canvas, p2[0], p2[1], p0[0], p0[1], edge_char)

    # Draw vertices on top
    for p in projected:
        if p:
            canvas[p[1]][p[0]] = vert_char

    border = "+" + "-" * width + "+"
    rows = [border] + ["|" + "".join(r) + "|" for r in canvas] + [border]
    return "\n".join(rows)
