from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Tuple

Vec3Tuple = Tuple[float, float, float]
TriIndices = Tuple[int, int, int]


@dataclass
class MeshData:
    name: str
    vertices: List[Vec3Tuple] = field(default_factory=list)
    indices: List[TriIndices] = field(default_factory=list)

    @property
    def vertex_count(self) -> int:
        return len(self.vertices)

    @property
    def triangle_count(self) -> int:
        return len(self.indices)


def parse_obj(filepath: str, name: str | None = None) -> MeshData:
    path = Path(filepath)
    mesh = MeshData(name=name or path.stem)
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()

    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        tag = parts[0]
        if tag == "v" and len(parts) >= 4:
            mesh.vertices.append((float(parts[1]), float(parts[2]), float(parts[3])))
        elif tag == "f" and len(parts) >= 4:
            face_verts: List[int] = []
            for token in parts[1:]:
                idx_str = token.split("/")[0]
                if not idx_str:
                    continue
                idx = int(idx_str)
                if idx < 0:
                    idx = len(mesh.vertices) + idx
                else:
                    idx -= 1
                if 0 <= idx < len(mesh.vertices):
                    face_verts.append(idx)
            # Triangulate polygon / quad via fan triangulation
            for i in range(1, len(face_verts) - 1):
                mesh.indices.append((face_verts[0], face_verts[i], face_verts[i + 1]))

    return mesh


def build_plane(width: float = 2.0, depth: float = 2.0, name: str = "Plane") -> MeshData:
    hw = width * 0.5
    hd = depth * 0.5
    verts = [
        (-hw, 0.0, -hd),
        (hw, 0.0, -hd),
        (hw, 0.0, hd),
        (-hw, 0.0, hd),
    ]
    tris = [(0, 2, 1), (0, 3, 2)]
    return MeshData(name=name, vertices=verts, indices=tris)


def build_grid(
    cols: int = 4,
    rows: int = 4,
    cell_size: float = 1.0,
    name: str = "Grid",
) -> MeshData:
    c = max(1, cols)
    r = max(1, rows)
    verts: List[Vec3Tuple] = []
    tris: List[TriIndices] = []

    for z_i in range(r + 1):
        for x_i in range(c + 1):
            verts.append((x_i * cell_size, 0.0, z_i * cell_size))

    stride = c + 1
    for z_i in range(r):
        for x_i in range(c):
            v0 = z_i * stride + x_i
            v1 = v0 + 1
            v2 = (z_i + 1) * stride + x_i
            v3 = v2 + 1
            tris.append((v0, v2, v1))
            tris.append((v1, v2, v3))

    return MeshData(name=name, vertices=verts, indices=tris)


def build_box(
    width: float = 1.0,
    height: float = 1.0,
    depth: float = 1.0,
    name: str = "Box",
) -> MeshData:
    hx = width * 0.5
    hy = height * 0.5
    hz = depth * 0.5
    verts = [
        (-hx, -hy, hz),   # 0: front-bottom-left
        (hx, -hy, hz),    # 1: front-bottom-right
        (hx, hy, hz),     # 2: front-top-right
        (-hx, hy, hz),    # 3: front-top-left
        (-hx, -hy, -hz),  # 4: back-bottom-left
        (hx, -hy, -hz),   # 5: back-bottom-right
        (hx, hy, -hz),    # 6: back-top-right
        (-hx, hy, -hz),   # 7: back-top-left
    ]
    tris: List[TriIndices] = [
        (0, 1, 2), (0, 2, 3),  # front
        (5, 4, 7), (5, 7, 6),  # back
        (4, 0, 3), (4, 3, 7),  # left
        (1, 5, 6), (1, 6, 2),  # right
        (3, 2, 6), (3, 6, 7),  # top
        (4, 5, 1), (4, 1, 0),  # bottom
    ]
    return MeshData(name=name, vertices=verts, indices=tris)


@dataclass
class LODLevel:
    level: int
    max_distance: float
    mesh: MeshData


@dataclass
class LODGroup:
    name: str
    levels: List[LODLevel] = field(default_factory=list)

    def add_level(self, level: int, max_distance: float, mesh: MeshData) -> None:
        self.levels.append(LODLevel(level=level, max_distance=max_distance, mesh=mesh))
        self.levels.sort(key=lambda item: item.max_distance)

    def select_lod(self, distance: float) -> LODLevel | None:
        if not self.levels:
            return None
        d = max(0.0, distance)
        for item in self.levels:
            if d <= item.max_distance:
                return item
        return self.levels[-1]
