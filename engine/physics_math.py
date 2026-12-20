from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass
class Vec2:
    x: float = 0.0
    y: float = 0.0

    def __add__(self, other: "Vec2") -> "Vec2":
        return Vec2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Vec2") -> "Vec2":
        return Vec2(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> "Vec2":
        return Vec2(self.x * scalar, self.y * scalar)

    def dot(self, other: "Vec2") -> float:
        return self.x * other.x + self.y * other.y

    def length(self) -> float:
        return math.hypot(self.x, self.y)

    def normalized(self) -> "Vec2":
        ln = self.length()
        return Vec2(self.x / ln, self.y / ln) if ln > 1e-8 else Vec2(0.0, 0.0)


@dataclass
class Vec3:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0

    def __add__(self, other: "Vec3") -> "Vec3":
        return Vec3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other: "Vec3") -> "Vec3":
        return Vec3(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, scalar: float) -> "Vec3":
        return Vec3(self.x * scalar, self.y * scalar, self.z * scalar)

    def dot(self, other: "Vec3") -> float:
        return self.x * other.x + self.y * other.y + self.z * other.z

    def cross(self, other: "Vec3") -> "Vec3":
        return Vec3(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x,
        )

    def length(self) -> float:
        return math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z)

    def normalized(self) -> "Vec3":
        ln = self.length()
        return Vec3(self.x / ln, self.y / ln, self.z / ln) if ln > 1e-8 else Vec3(0.0, 0.0, 0.0)


@dataclass
class AABB3D:
    min_pt: Vec3
    max_pt: Vec3

    def overlaps(self, other: "AABB3D") -> bool:
        return (
            self.min_pt.x <= other.max_pt.x and self.max_pt.x >= other.min_pt.x
            and self.min_pt.y <= other.max_pt.y and self.max_pt.y >= other.min_pt.y
            and self.min_pt.z <= other.max_pt.z and self.max_pt.z >= other.min_pt.z
        )


@dataclass
class Sphere3D:
    center: Vec3
    radius: float

    def overlaps(self, other: "Sphere3D") -> bool:
        dist = (self.center - other.center).length()
        return dist <= (self.radius + other.radius)


def circle_overlap_2d(c1: Vec2, r1: float, c2: Vec2, r2: float) -> bool:
    return (c1 - c2).length() <= (r1 + r2)


def ray_intersect_sphere(
    origin: Vec3, direction: Vec3, sphere: Sphere3D, max_dist: float = 1000.0
) -> Optional[Tuple[float, Vec3]]:
    """Returns (distance, hit_point) or None if no hit within max_dist."""
    d = direction.normalized()
    oc = origin - sphere.center
    b = oc.dot(d)
    c = oc.dot(oc) - sphere.radius * sphere.radius
    discriminant = b * b - c
    if discriminant < 0.0:
        return None
    t = -b - math.sqrt(discriminant)
    if t < 0.0:
        t = -b + math.sqrt(discriminant)
    if 0.0 <= t <= max_dist:
        return (t, origin + d * t)
    return None
