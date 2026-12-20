from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from engine.core import EngineContext
from engine.ecs import Scene, System


@dataclass
class InputState:
    axes: Dict[str, float] = field(default_factory=lambda: {"move_x": 0.0, "move_y": 0.0})
    pressed_keys: set[str] = field(default_factory=set)
    just_pressed: set[str] = field(default_factory=set)
    bindings: Dict[str, str] = field(default_factory=lambda: {"jump": "space", "fire": "f"})

    def press(self, key: str) -> None:
        k = key.lower()
        if k not in self.pressed_keys:
            self.just_pressed.add(k)
        self.pressed_keys.add(k)

    def release(self, key: str) -> None:
        self.pressed_keys.discard(key.lower())

    def is_down(self, key: str) -> bool:
        return key.lower() in self.pressed_keys

    def was_just_pressed(self, action_or_key: str) -> bool:
        key = self.bindings.get(action_or_key.lower(), action_or_key.lower())
        return key in self.just_pressed

    def clear_frame_edges(self) -> None:
        self.just_pressed.clear()


class InputSystem(System):
    def __init__(self, state: Optional[InputState] = None) -> None:
        self.state = state or InputState()

    def on_update(self, ctx: EngineContext, scene: Scene, dt: float) -> None:
        ctx.events.emit("input_tick", self.state, dt)

    def on_shutdown(self, ctx: EngineContext, scene: Scene) -> None:
        self.state.clear_frame_edges()


@dataclass
class CameraState:
    mode: str = "3D"  # "2D" or "3D"
    x: float = 0.0
    y: float = 2.0
    z: float = -6.0
    yaw: float = 0.0
    pitch: float = -10.0
    zoom: float = 1.0
    shake_trauma: float = 0.0

    def add_shake(self, amount: float) -> None:
        self.shake_trauma = min(1.0, self.shake_trauma + max(0.0, amount))

    def tick_shake(self, dt: float, decay: float = 1.8) -> Tuple[float, float]:
        if self.shake_trauma <= 0.0:
            return (0.0, 0.0)
        mag = self.shake_trauma * self.shake_trauma * 0.25
        self.shake_trauma = max(0.0, self.shake_trauma - decay * dt)
        return (mag, -mag)


class SaveSlotManager:
    def __init__(self, save_dir: str = "saves") -> None:
        self.root = Path(save_dir)
        self.root.mkdir(parents=True, exist_ok=True)

    def _slot_path(self, slot: int) -> Path:
        return self.root / f"slot_{slot}.json"

    def write_slot(self, slot: int, data: Dict[str, Any], version: int = 1) -> Path:
        payload = {"version": version, "data": data}
        path = self._slot_path(slot)
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return path

    def read_slot(self, slot: int) -> Optional[Dict[str, Any]]:
        path = self._slot_path(slot)
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def list_slots(self) -> List[int]:
        found: List[int] = []
        for p in sorted(self.root.glob("slot_*.json")):
            stem = p.stem.replace("slot_", "")
            if stem.isdigit():
                found.append(int(stem))
        return found
