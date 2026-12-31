"""Figure 1: the three situations, unedited walk above, published edit below, same practice start (seed 0).
The bar and the sill span the whole way. Draws the frames recorded by record.py (../data/strip.json) with MuJoCo. No physics step is run.
   run by ../build.sh: fig_strip.py"""
import os, json, pathlib
import numpy as np, mujoco
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from style import DATA, GRID, MUTED, save

MODEL = pathlib.Path(os.environ.get("QUACK_REPO") or pathlib.Path.home() / "c2microduck/quack-the-microduck").expanduser() / "app/physics/duck.xml"
COLOUR = {n: [0, .45, .70, 1] for n in ('ankle_left', 'ankle_right')} | {'bottom_head_shell': [.95, .80, .35, 1], 'jaw': [.95, .80, .35, 1]}
# situation: title, camera azimuth, distance, look-at height, two frames (25 per second), the same for both rows
CASES = {"low-bar": ("Bar at 19 cm", 118, .62, .12, (98, 111)), "sill": ("Sill of 20 mm", 118, .62, .12, (66, 84)), "shove": ("Shove of 0.6 N s", 180, .68, .12, (119, 140))}


def model(d):
    s = mujoco.MjSpec.from_file(str(MODEL))
    for t in d["things"]:
        s.worldbody.add_geom(name="thing", type=mujoco.mjtGeom.mjGEOM_BOX, size=t["half"], pos=t["at"], rgba=[.84, .37, 0, 1])
    s.visual.global_.offwidth, s.visual.global_.offheight = 900, 700
    s.visual.headlight.ambient, s.visual.headlight.diffuse, s.visual.headlight.specular = [.62] * 3, [.42] * 3, [0] * 3
    s.visual.map.znear, s.visual.map.haze = .01, 0
    s.add_texture(name="white", type=mujoco.mjtTexture.mjTEXTURE_SKYBOX, builtin=mujoco.mjtBuiltin.mjBUILTIN_FLAT, rgb1=[1, 1, 1], rgb2=[1, 1, 1], width=64, height=64)
    m = s.compile()
    for g in range(m.ngeom):
        name = m.body(m.geom_bodyid[g]).name
        if m.geom(g).name == "floor": m.geom_rgba[g], m.geom_matid[g] = [1, 1, 1, 1], -1
        elif m.geom(g).name != "thing": m.geom_rgba[g] = COLOUR.get(name, [.80, .84, .88, 1])
    return m


def draw(run, frame, az, dist, z):
    m = model(run); d = mujoco.MjData(m); f = run["frames"][frame]
    d.qpos[:7] = f[:7]
    for name, v in zip(JOINTS, f[7:]): d.qpos[m.jnt_qposadr[m.joint(name).id]] = v
    mujoco.mj_forward(m, d)
    cam = mujoco.MjvCamera(); cam.lookat[:] = [run["things"][0]["at"][0] - .04 if run["things"] else f[0], f[1] if not run["things"] else 0, z]; cam.distance, cam.azimuth, cam.elevation = dist, az, -8
    opt = mujoco.MjvOption(); opt.geomgroup[:] = 0; opt.geomgroup[0] = opt.geomgroup[3] = 1
    with mujoco.Renderer(m, 700, 900) as r:
        r.update_scene(d, cam, opt); return r.render()


JOINTS = ("left_hip_yaw", "left_hip_roll", "left_hip_pitch", "left_knee", "left_ankle", "neck_pitch", "head_pitch", "head_yaw", "head_roll", "mouth",
          "right_hip_yaw", "right_hip_roll", "right_hip_pitch", "right_knee", "right_ankle")

if __name__ == "__main__":
    fig, axes = plt.subplots(2, 6, figsize=(6.5, 2.05)); fig.subplots_adjust(wspace=.04, hspace=.04, left=.03, right=1, top=.9, bottom=0)
    strip = json.loads((DATA / "strip.json").read_text())
    for c, (s, (title, az, dist, z, frames)) in enumerate(CASES.items()):
        d = strip[s]
        for i, w in enumerate(("walk", "move")):
            for k, f in enumerate(frames):
                a = axes[i, 2 * c + k]; a.imshow(draw(d[w], f, az, dist, z)[:, 100:800]); a.set_xticks([]); a.set_yticks([])
                for x in a.spines.values(): x.set_visible(True); x.set_color(GRID)
                a.text(.97, .04, f"{(f - 37) / 25:.1f} s", transform=a.transAxes, ha="right", fontsize=7, color=MUTED)
        fig.text((axes[0, 2 * c].get_position().x0 + axes[0, 2 * c + 1].get_position().x1) / 2, .94, title, ha="center", fontsize=8.5)
    for i, w in enumerate(("Unedited", "Edited")): fig.text(.018, (axes[i, 0].get_position().y0 + axes[i, 0].get_position().y1) / 2, w, rotation=90, ha="center", va="center", fontsize=8)
    save(fig, "fig_strip")
