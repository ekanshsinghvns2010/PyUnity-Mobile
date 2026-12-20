from engine.app import GameEngine
from engine.core import EngineConfig, EngineContext
from engine.ecs import (
    Renderable,
    RigidBody,
    Scene,
    ScriptComponent,
    System,
    Transform3D,
)
from engine.scene_io import load_scene, save_scene


class PhysicsSystem(System):
    def on_update(self, ctx: EngineContext, scene: Scene, dt: float) -> None:
        gravity = -9.81
        for ent in scene.entities:
            if not ent.active:
                continue
            rb = ent.get_component(RigidBody)
            tr = ent.get_component(Transform3D)
            if rb and tr and not rb.is_static:
                if rb.use_gravity:
                    rb.vy += gravity * dt
                tr.px += rb.vx * dt
                tr.py += rb.vy * dt
                tr.pz += rb.vz * dt
                if tr.py < 0.0:
                    tr.py = 0.0
                    rb.vy = 0.0


class ScriptSystem(System):
    def on_update(self, ctx: EngineContext, scene: Scene, dt: float) -> None:
        for ent in scene.entities:
            if not ent.active:
                continue
            sc = ent.get_component(ScriptComponent)
            if sc and sc.enabled and sc.code.strip():
                if sc._compiled is None:
                    env = {"ctx": ctx, "entity": ent, "scene": scene}
                    exec(sc.code, env)
                    sc._compiled = env
                update_fn = sc._compiled.get("on_update")
                if callable(update_fn):
                    update_fn(ent, dt)


def main() -> None:
    cfg = EngineConfig(name="TermuxEngine", mode="3D", target_fps=60)
    engine = GameEngine(cfg)
    engine.add_system(PhysicsSystem())
    engine.add_system(ScriptSystem())

    scene = Scene("TestLevel")
    player = scene.create_entity("Player", tag="Player")
    player.add_component(Transform3D(px=0.0, py=5.0, pz=0.0))
    player.add_component(RigidBody(use_gravity=True))
    player.add_component(Renderable(mesh_or_sprite="capsule", color="#2196F3"))
    player.add_component(
        ScriptComponent(
            code="def on_update(entity, dt):\n    t = entity.get_component(__import__('engine.ecs', fromlist=['Transform3D']).Transform3D)\n    if t: t.ry = (t.ry + 90.0 * dt) % 360.0"
        )
    )

    engine.scenes.register_scene(scene)
    saved_path = save_scene(scene, "scenes/test_level.json")
    reloaded = load_scene(str(saved_path))
    engine.scenes.register_scene(reloaded)
    engine.scenes.load_scene("TestLevel")

    engine.run_frames(30)
    p_tr = engine.scenes.active_scene.find_by_name("Player").get_component(Transform3D)
    print(f"After 30 frames -> pos=({p_tr.px:.2f}, {p_tr.py:.2f}, {p_tr.pz:.2f}), yaw={p_tr.ry:.1f} deg")


if __name__ == "__main__":
    main()
