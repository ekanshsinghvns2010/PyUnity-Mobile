from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


@dataclass
class Keyframe:
    time: float
    value: float


@dataclass
class AnimationClip:
    name: str
    duration: float
    loop: bool = True
    keyframes: List[Keyframe] = field(default_factory=list)

    def sample(self, t: float) -> float:
        if not self.keyframes:
            return 0.0
        if self.duration > 0.0:
            t = (t % self.duration) if self.loop else min(max(t, 0.0), self.duration)
        pts = sorted(self.keyframes, key=lambda k: k.time)
        if t <= pts[0].time:
            return pts[0].value
        if t >= pts[-1].time:
            return pts[-1].value
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            if a.time <= t <= b.time:
                span = max(1e-6, b.time - a.time)
                alpha = (t - a.time) / span
                return a.value + (b.value - a.value) * alpha
        return pts[-1].value


def blend_values(val_a: float, val_b: float, weight_b: float) -> float:
    w = max(0.0, min(1.0, weight_b))
    return val_a * (1.0 - w) + val_b * w


class FrameProfiler:
    def __init__(self, max_samples: int = 120) -> None:
        self.max_samples = max_samples
        self.frame_ms_history: List[float] = []
        self.section_ms: Dict[str, float] = {}
        self._open_timers: Dict[str, float] = {}

    def begin_section(self, name: str) -> None:
        self._open_timers[name] = time.perf_counter()

    def end_section(self, name: str) -> float:
        start = self._open_timers.pop(name, None)
        if start is None:
            return 0.0
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        self.section_ms[name] = elapsed_ms
        return elapsed_ms

    def record_frame(self, dt_sec: float) -> None:
        ms = dt_sec * 1000.0
        self.frame_ms_history.append(ms)
        if len(self.frame_ms_history) > self.max_samples:
            self.frame_ms_history.pop(0)

    def summary(self) -> Tuple[float, float]:
        if not self.frame_ms_history:
            return (0.0, 0.0)
        avg_ms = sum(self.frame_ms_history) / len(self.frame_ms_history)
        fps = 1000.0 / avg_ms if avg_ms > 1e-6 else 0.0
        return (avg_ms, fps)
