from __future__ import annotations

from dataclasses import dataclass

from engine.ai_behavior import StateMachine
from engine.animation_profiler import AnimationClip, FrameProfiler
from engine.app import GameEngine
from engine.core import EngineConfig, EngineContext
from engine.ecs import RigidBody, Scene, System, Transform3D
from engine.particles_audio import AudioMixer, ParticleEmitter2D
from engine.runtime_systems import CameraState, InputState, InputSystem, SaveSlotManager
from engine.tools_plugins import PluginRegistry, validate_scene
from engine.ui_economy import Inventory, WalletAndShop
from engine.world_ai import Tilemap2D


class BasicPhysicsSystem(System):
    def __init__(self, gravity: float = -9.81) -> None:
        self.gravity = gravity

    def on_update(self, ctx: EngineContext, scene: Scene, dt: float) -> None:
        for ent in scene.entities:
            if not ent.active:
                continue
            rb = ent.get_component(RigidBody)
            tr = ent.get_component(Transform3D)
            if rb and tr and not rb.is_static:
                if rb.use_gravity:
                    rb.vy += self.gravity * dt
                tr.px += rb.vx * dt
                tr.py += rb.vy * dt
                tr.pz += rb.vz * dt
                if tr.py < 0.0:
                    tr.py = 0.0
                    rb.vy = 0.0


@dataclass
class EngineSuite:
    engine: GameEngine
    input_state: InputState
    camera: CameraState
    saves: SaveSlotManager
    audio: AudioMixer
    particles: ParticleEmitter2D
    profiler: FrameProfiler
    plugins: PluginRegistry
    inventory: Inventory
    shop: WalletAndShop
    ai_fsm: StateMachine
    clips: dict[str, AnimationClip]
    grid: Tilemap2D


def build_default_engine(name: str = "MyEngineSuite", mode: str = "3D") -> EngineSuite:
    cfg = EngineConfig(name=name, mode=mode, target_fps=60)
    engine = GameEngine(cfg)
    input_state = InputState()
    engine.add_system(InputSystem(input_state))
    engine.add_system(BasicPhysicsSystem())

    return EngineSuite(
        engine=engine,
        input_state=input_state,
        camera=CameraState(mode=mode),
        saves=SaveSlotManager("saves"),
        audio=AudioMixer(),
        particles=ParticleEmitter2D(),
        profiler=FrameProfiler(),
        plugins=PluginRegistry(),
        inventory=Inventory(20),
        shop=WalletAndShop(100),
        ai_fsm=StateMachine("idle"),
        clips={},
        grid=Tilemap2D(16, 16),
    )
