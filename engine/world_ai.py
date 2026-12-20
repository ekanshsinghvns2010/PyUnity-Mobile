from __future__ import annotations

import heapq
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

GridPos = Tuple[int, int]


@dataclass
class Tilemap2D:
    width: int
    height: int
    tile_size: float = 1.0
    blocked: set[GridPos] = field(default_factory=set)
    costs: Dict[GridPos, float] = field(default_factory=dict)

    def in_bounds(self, pos: GridPos) -> bool:
        x, y = pos
        return 0 <= x < self.width and 0 <= y < self.height

    def is_walkable(self, pos: GridPos) -> bool:
        return self.in_bounds(pos) and pos not in self.blocked

    def set_blocked(self, pos: GridPos, is_blocked: bool = True) -> None:
        if is_blocked:
            self.blocked.add(pos)
        else:
            self.blocked.discard(pos)

    def move_cost(self, pos: GridPos) -> float:
        return self.costs.get(pos, 1.0)

    def neighbors(self, pos: GridPos) -> List[GridPos]:
        x, y = pos
        candidates = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        return [c for c in candidates if self.is_walkable(c)]


def _heuristic(a: GridPos, b: GridPos) -> float:
    return float(abs(a[0] - b[0]) + abs(a[1] - b[1]))


def find_path_astar(grid: Tilemap2D, start: GridPos, goal: GridPos) -> Optional[List[GridPos]]:
    if not grid.is_walkable(start) or not grid.is_walkable(goal):
        return None
    if start == goal:
        return [start]

    frontier: List[Tuple[float, GridPos]] = [(0.0, start)]
    came_from: Dict[GridPos, Optional[GridPos]] = {start: None}
    cost_so_far: Dict[GridPos, float] = {start: 0.0}

    while frontier:
        _, current = heapq.heappop(frontier)
        if current == goal:
            break

        for nxt in grid.neighbors(current):
            new_cost = cost_so_far[current] + grid.move_cost(nxt)
            if nxt not in cost_so_far or new_cost < cost_so_far[nxt]:
                cost_so_far[nxt] = new_cost
                priority = new_cost + _heuristic(nxt, goal)
                heapq.heappush(frontier, (priority, nxt))
                came_from[nxt] = current

    if goal not in came_from:
        return None

    path: List[GridPos] = []
    cur: Optional[GridPos] = goal
    while cur is not None:
        path.append(cur)
        cur = came_from[cur]
    path.reverse()
    return path
