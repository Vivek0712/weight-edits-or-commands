"""The edit space of RULE.md: 11 numbers -> weight edits -> a policy file in memory.
  ../../.venv/bin/python -B space.py        measures the swing centres once, on practice starts 0 to 9 of the unedited walk, and writes center.json
Left and right are mirrored: a number is applied as it is to the left leg and with the opposite sign to the right leg. Swings come before poses."""
import json
import numpy as np
import lab, recipe

LEGS, HEAD = ("hip_roll", "hip_pitch", "knee", "ankle"), ("neck_pitch", "head_pitch")
RANGE = {f"pose_{j}": (-1.5, 1.5) for j in LEGS + HEAD} | {f"swing_{j}": (.5, 2.) for j in LEGS} | {"forward": (.1, .4)}
NAMES = tuple(RANGE)
LOW, HIGH = np.array(list(RANGE.values())).T
UNEDITED = dict.fromkeys(NAMES, 0.) | {f"swing_{j}": 1. for j in LEGS} | {"forward": .2}
CENTER = lab.HERE / "center.json"
# The command inputs of arm (d), each over the range the public training configuration of the walk samples (microduck_velocity_env_cfg.py at 5cb94ac,
# lines 657 to 700 and the last stage at 844). Forward keeps the range of the edit space.
COMMAND = dict(forward=(.1, .4), left=(-.3, .3), turn=(-1., 1.), head_neck_pitch=(-1.1, 1.1), head_pitch=(-1.1, 1.1), head_yaw=(-2.96, 2.96), head_roll=(-.31, .31),
               body_x=(-.005, .005), body_y=(-.005, .005), body_z=(-.005, .005), body_roll=(-.05, .05), body_pitch=(-.05, .05), body_yaw=(-.05, .05))


def edits(x, compensated=True):
    c, out = json.loads(CENTER.read_text())["center"], []
    legs = lambda j: ((f"left_{j}", 1), (f"right_{j}", -1)) if j in LEGS else ((j, 1),)
    for j in LEGS:
        if x[f"swing_{j}"] != 1:
            out += [dict(op="swing", joint=n, by=x[f"swing_{j}"], around=s * c[j]) for n, s in legs(j)]
    for j in LEGS + HEAD:
        if x[f"pose_{j}"]:
            out += [dict(op="pose", joint=n, add=s * x[f"pose_{j}"]) for n, s in legs(j)]
    return out if compensated else without(out)


def without(edits, angle=True, last=True):
    """The same edits with one or both compensation terms of every pose taken back."""
    out = []
    for e in edits:
        out.append(e)
        if e["op"] == "pose" and angle: out.append(dict(op="sense", input="angle:" + e["joint"], add=e["add"]))
        if e["op"] == "pose" and last: out.append(dict(op="sense", input="last:" + e["joint"], add=e["add"] / recipe.SCALE))
    return out


def policy(edits):
    return lab.Memory(recipe.build(dict(format="duck-move-recipe/1", name="try", base="microduck-walk v7", command=[.2, 0, 0], edits=edits)))


def run_edit(x, compensated, situation, seeds, **change):
    p = policy(edits(x, compensated))
    return [lab.rollout(p, [x["forward"], 0, 0], situation, s, **change) for s in seeds]


def run_command(x, situation, seeds):
    v = [x[k] for k in COMMAND]
    return [lab.rollout(lab.base(), v[:3], situation, s, pose=v[3:]) for s in seeds]


def measure():
    """Mean raw action of the four leg joints, 1 to 8 s after the walk starts on flat ground at 0.2 m/s, mean of left and mirrored right."""
    rows = []
    for seed in range(10):
        w = lab.World("flat", seed); move, rest = lab.q.Network(lab.base()), lab.q.Network(lab.base())
        for i in range(75 + 400):
            w.step(rest if i < 75 else move, [0, 0, 0] if i < 75 else [.2, 0, 0], i < 75)
            if i >= 125: rows.append(w.duck.action.copy())
    m = np.mean(rows, 0); at = recipe.JOINTS.index
    return dict(center={j: round(float(m[at(f"left_{j}")] - m[at(f"right_{j}")]) / 2, 4) for j in LEGS}, left={j: round(float(m[at(f"left_{j}")]), 4) for j in LEGS},
                right={j: round(float(m[at(f"right_{j}")]), 4) for j in LEGS}, how=measure.__doc__, starts="practice 0 to 9", steps=len(rows))


if __name__ == "__main__":
    lab.verify()
    if CENTER.exists(): raise SystemExit("center.json is fixed already")
    CENTER.write_text(json.dumps(measure(), indent=1) + "\n"); print(CENTER.read_text())
