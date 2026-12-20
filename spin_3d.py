import time

from engine.mesh_assets import build_box
from engine.software_3d_view import SoftCamera3D, render_mesh_ascii


def run_demo(frames: int = 80, delay: float = 0.07) -> None:
    cube = build_box(1.5, 1.5, 1.5, name="SpinCube")
    cam = SoftCamera3D(x=0.0, y=0.0, z=-4.0, fov_deg=65.0)
    rx, ry = 18.0, 0.0

    try:
        for step_idx in range(frames):
            ry = (ry + 5.5) % 360.0
            rx = 18.0 + 10.0 * (step_idx % 20) / 20.0
            view = render_mesh_ascii(
                cube,
                cam,
                obj_pos=(0.0, 0.0, 0.0),
                obj_rot_deg=(rx, ry, 0.0),
                width=40,
                height=16,
            )
            # Clear screen and move cursor home
            print("\033[H\033[J" + view, flush=True)
            print(f"Frame {step_idx + 1}/{frames} | ry={ry:.1f} deg (CTRL+C to stop)")
            time.sleep(delay)
    except KeyboardInterrupt:
        print("\nStopped 3D preview.")


if __name__ == "__main__":
    run_demo()
