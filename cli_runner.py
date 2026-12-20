from __future__ import annotations

from engine.app import GameEngine
from engine.core import EngineConfig, EngineContext
from engine.ecs import Renderable, RigidBody, Scene, System, Transform3D
from engine.scene_io import load_scene, save_scene


class GravitySystem(System):
    def on_update(self, ctx: EngineContext, scene: Scene, dt: float) -> None:
        gravity = -9.81
        for ent in scene.entities:
            if not ent.active:
                continue
            rb = ent.get_component(RigidBody)
            tr = ent.get_component(Transform3D)
            if rb and tr and not rb.is_static and rb.use_gravity:
                rb.vy += gravity * dt
                tr.px += rb.vx * dt
                tr.py += rb.vy * dt
                tr.pz += rb.vz * dt
                if tr.py < 0.0:
                    tr.py = 0.0
                    rb.vy = 0.0


def print_help() -> None:
    print(
        "\nCommands:\n"
        "  new <Name> [y] [gravity]  - Create entity with Transform3D & RigidBody (e.g. new Ball 5 true)\n"
        "  step <frames> [fps]       - Run simulation frames (e.g. step 30 60)\n"
        "  list                      - Inspect active scene entities & transforms\n"
        "  save <file.json>          - Save active scene to scenes/<file.json>\n"
        "  load <file.json>          - Load scene from scenes/<file.json>\n"
        "  help                      - Show this command list\n"
        "  quit                      - Exit CLI runner\n"
    )


def inspect_scene(engine: GameEngine) -> None:
    scene = engine.scenes.active_scene
    if scene is None:
        print("No active scene.")
        return
    print(f"\nScene '{scene.name}' (frame={engine.ctx.frame_count}, t={engine.ctx.elapsed_time:.2f}s):")
    if not scene.entities:
        print("  (no entities)")
        return
    for ent in scene.entities:
        tr = ent.get_component(Transform3D)
        rb = ent.get_component(RigidBody)
        pos_str = f"({tr.px:.2f}, {tr.py:.2f}, {tr.pz:.2f})" if tr else "none"
        grav_str = f"grav={rb.use_gravity}, vy={rb.vy:.2f}" if rb else "no-rb"
        print(f"  - {ent.name} [{ent.id}] pos={pos_str} {grav_str}")


def run_cli() -> None:
    engine = GameEngine(EngineConfig(name="TermuxCLI", mode="3D", target_fps=60))
    engine.add_system(GravitySystem())
    scene = Scene("MainScene")
    engine.scenes.register_scene(scene)
    engine.scenes.load_scene("MainScene")
    engine.start()

    print("Termux Engine CLI ready. Type 'help' for commands.")
    while True:
        try:
            raw = input("\nengine> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting...")
            break

        if not raw:
            continue

        parts = raw.split()
        cmd = parts[0].lower()

        if cmd in ("quit", "exit"):
            break
        elif cmd == "help":
            print_help()
        elif cmd == "list":
            inspect_scene(engine)
        elif cmd == "new":
            if len(parts) < 2:
                print("Usage: new <Name> [y] [gravity]")
                continue
            name = parts[1]
            y_val = float(parts[2]) if len(parts) >= 3 else 0.0
            use_grav = parts[3].lower() in ("1", "true", "yes", "y") if len(parts) >= 4 else False
            active = engine.scenes.active_scene
            if active is not None:
                ent = active.create_entity(name)
                ent.add_component(Transform3D(py=y_val))
                ent.add_component(RigidBody(use_gravity=use_grav))
                ent.add_component(Renderable(mesh_or_sprite="box"))
                print(f"Created '{name}' at y={y_val}, gravity={use_grav}.")
        elif cmd == "step":
            frames = int(parts[1]) if len(parts) >= 2 else 10
            fps = float(parts[2]) if len(parts) >= 3 else 60.0
            dt = 1.0 / max(1.0, fps)
            for _ in range(max(1, frames)):
                engine.step(dt)
            inspect_scene(engine)
        elif cmd == "save":
            filename = parts[1] if len(parts) >= 2 else "cli_scene.json"
            active = engine.scenes.active_scene
            if active is not None:
                out = save_scene(active, f"scenes/{filename}")
                print(f"Saved to {out}")
        elif cmd == "load":
            filename = parts[1] if len(parts) >= 2 else "cli_scene.json"
            loaded = load_scene(f"scenes/{filename}")
            engine.scenes.register_scene(loaded)
            engine.scenes.load_scene(loaded.name)
            inspect_scene(engine)
        else:
            print(f"Unknown command '{cmd}'. Type 'help'.")

    engine.stop()


if __name__ == "__main__":
    run_cli()
