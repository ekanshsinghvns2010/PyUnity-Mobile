import time
import traceback
from typing import List

from engine.core import EngineConfig, EngineContext
from engine.ecs import SceneManager, System


class GameEngine:
    def __init__(self, config: EngineConfig | None = None) -> None:
        self.ctx = EngineContext(config=config or EngineConfig())
        self.ctx.logger = type(self.ctx.logger)(self.ctx.config.log_level)
        self.scenes = SceneManager(self.ctx)
        self.systems: List[System] = []

    def add_system(self, system: System) -> None:
        self.systems.append(system)

    def start(self) -> None:
        self.ctx.running = True
        self.ctx.logger.info(
            f"Starting {self.ctx.config.name} v{self.ctx.config.version} [{self.ctx.config.mode}]"
        )
        self.ctx.events.emit("engine_start", self.ctx)
        scene = self.scenes.active_scene
        if scene is not None:
            for sys in self.systems:
                sys.on_init(self.ctx, scene)

    def step(self, dt: float) -> None:
        if not self.ctx.running or self.ctx.paused:
            return
        scene = self.scenes.active_scene
        if scene is None:
            return
        clamped_dt = min(dt, 0.05)
        self.ctx.frame_count += 1
        self.ctx.elapsed_time += clamped_dt

        for sys in self.systems:
            try:
                sys.on_update(self.ctx, scene, clamped_dt)
            except Exception as exc:
                self.ctx.logger.error(f"System error in {sys.__class__.__name__}: {exc}")
                self.ctx.logger.debug(traceback.format_exc())

    def run_frames(self, count: int, fixed_dt: float = 1.0 / 60.0) -> None:
        self.start()
        for _ in range(count):
            self.step(fixed_dt)
        self.stop()

    def run_realtime(self, duration_sec: float = 2.0) -> None:
        self.start()
        target_step = 1.0 / max(1, self.ctx.config.target_fps)
        last = time.perf_counter()
        end_at = last + duration_sec
        while time.perf_counter() < end_at and self.ctx.running:
            now = time.perf_counter()
            dt = now - last
            last = now
            self.step(dt)
            sleep_for = target_step - (time.perf_counter() - now)
            if sleep_for > 0:
                time.sleep(sleep_for)
        self.stop()

    def stop(self) -> None:
        self.ctx.running = False
        scene = self.scenes.active_scene
        if scene is not None:
            for sys in self.systems:
                sys.on_shutdown(self.ctx, scene)
        self.ctx.events.emit("engine_stop", self.ctx)
        self.ctx.logger.info("Engine stopped.")
