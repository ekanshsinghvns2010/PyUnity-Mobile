from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class Particle:
    x: float = 0.0
    y: float = 0.0
    vx: float = 0.0
    vy: float = 0.0
    life: float = 0.0
    max_life: float = 1.0
    alive: bool = False


@dataclass
class ParticleEmitter2D:
    x: float = 0.0
    y: float = 0.0
    gravity_y: float = -4.0
    pool_size: int = 128
    pool: List[Particle] = field(init=False)

    def __post_init__(self) -> None:
        self.pool = [Particle() for _ in range(self.pool_size)]

    def emit(self, count: int, speed: float = 3.0, lifetime: float = 0.8) -> int:
        spawned = 0
        for p in self.pool:
            if not p.alive:
                angle = random.uniform(0.0, 6.2831853)
                spd = random.uniform(0.2 * speed, speed)
                p.x = self.x
                p.y = self.y
                p.vx = spd * (angle ** 0.5) * 0.3
                p.vy = abs(spd)
                p.life = 0.0
                p.max_life = max(0.05, lifetime)
                p.alive = True
                spawned += 1
                if spawned >= count:
                    break
        return spawned

    def update(self, dt: float) -> int:
        alive_count = 0
        for p in self.pool:
            if not p.alive:
                continue
            p.life += dt
            if p.life >= p.max_life:
                p.alive = False
                continue
            p.vy += self.gravity_y * dt
            p.x += p.vx * dt
            p.y += p.vy * dt
            alive_count += 1
        return alive_count


@dataclass
class AudioChannel:
    name: str
    volume: float = 1.0
    muted: bool = False


class AudioMixer:
    def __init__(self) -> None:
        self.master_volume: float = 1.0
        self.channels: Dict[str, AudioChannel] = {
            "master": AudioChannel("master", 1.0, False),
            "sfx": AudioChannel("sfx", 1.0, False),
            "music": AudioChannel("music", 0.8, False),
            "voice": AudioChannel("voice", 1.0, False),
        }
        self.active_cues: List[str] = []

    def set_channel_volume(self, channel: str, volume: float) -> None:
        ch = self.channels.setdefault(channel, AudioChannel(channel))
        ch.volume = max(0.0, min(1.0, volume))

    def effective_volume(self, channel: str) -> float:
        ch = self.channels.get(channel)
        if not ch or ch.muted:
            return 0.0
        return self.master_volume * ch.volume

    def play_cue(self, cue_name: str, channel: str = "sfx", pitch: float = 1.0) -> float:
        vol = self.effective_volume(channel)
        self.active_cues.append(f"{cue_name}@{channel}(vol={vol:.2f},pitch={pitch:.2f})")
        return vol
