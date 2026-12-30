"""Does an edit in the 11-number space build the policy it should? Practice starts only, prints pass or stops.   ../../.venv/bin/python -B check.py"""
import json
import numpy as np
import lab, recipe, space
from space import LEGS, HEAD, NAMES, UNEDITED

lab.verify()
import tries                                            # noqa: E402  move-lab's own helpers, used here only to write recipes
C, S = json.loads(space.CENTER.read_text())["center"], recipe.SCALE


def tensors(data):
    where = recipe.tensors(data); return {n: bytes(data[a:a + size]) for n, ((a, size), _) in where.items()}


def changed(a, b): a, b = tensors(a), tensors(b); return {n.removeprefix("walk_") for n in a if a[n] != b[n]}


def wrapper(x):
    """The same edit without touching a weight: change the inputs, ask the unedited network, change the outputs."""
    d_in, gain, shift = np.zeros(65), np.ones(15), np.zeros(15)
    for j in LEGS + HEAD:
        for name, s in (((f"left_{j}", 1), (f"right_{j}", -1)) if j in LEGS else ((j, 1),)):
            i = recipe.JOINTS.index(name); p = s * x[f"pose_{j}"]
            d_in[6 + i], d_in[36 + i] = -p, -p / S
            if j in LEGS: gain[i] = x[f"swing_{j}"]; shift[i] = (1 - gain[i]) * s * C[j]
            shift[i] += p / S
    net = lab.q.Network(lab.base())
    return lambda o: gain * net(o + d_in) + shift


def compare(x, situation, seed):
    """Largest difference in raw action (rad) between the built policy and the wrapper on the inputs the built policy meets: legs without hip roll, and hip roll."""
    beside, gaps = wrapper(x), []

    class Both(lab.q.Network):
        def __call__(self, o): a = super().__call__(o); gaps.append(np.abs(a - beside(o))); return a
    p = space.policy(space.edits(x)); w = lab.World(situation, seed); move, rest = Both(p), lab.q.Network(lab.base())
    for i in range(75 + 300):
        w.step(rest if i < 75 else move, [0, 0, 0] if i < 75 else [x["forward"], 0, 0], i < 75)
    g = np.array(gaps)[:, np.arange(15) != 9]; roll = [1, 10]
    return np.delete(g, roll, 1).max(), g[:, roll].max(), g[100:, roll].max()


# 1. The published edits that lie inside the space come out the same as move-lab builds them.
low = UNEDITED | dict(pose_neck_pitch=-1.3, pose_head_pitch=1., pose_hip_pitch=.45, pose_knee=.8, pose_ankle=.35)
wide = UNEDITED | dict(pose_hip_roll=.25, forward=.1)
for x, s in ((low, "low-bar"), (wide, "shove")):
    a, b = tensors(space.policy(space.edits(x))), tensors(recipe.build(json.loads((lab.MOVE / f"recipes/{s}.json").read_text())))
    gap = max(float(np.abs(np.frombuffer(a[n], "<f4") - np.frombuffer(b[n], "<f4")).max()) for n in a if a[n] != b[n]) if a != b else 0.
    assert gap < 1e-6; print(f"{s}: same as move-lab's file, largest weight difference {gap:.1e}")

# 2. Random points: the same recipe written with move-lab's own helpers gives the same bytes, and only the expected tensors change.
rng = np.random.default_rng(1)
for _ in range(20):
    x = {k: round(float(v), 4) for k, v in zip(NAMES, rng.uniform(space.LOW, space.HIGH))}
    e = sum([tries.swing(j, x[f"swing_{j}"], C[j]) for j in LEGS] + [tries.pose(j, x[f"pose_{j}"]) for j in LEGS + HEAD], [])
    p, bare, none = space.policy(space.edits(x)), space.policy(space.edits(x, False)), space.policy([dict(k) for k in space.edits(x) if k["op"] == "swing"])
    assert p == space.policy(e)
    assert changed(lab.base(), p) == {"mlp.0.bias", "mlp.6.weight", "mlp.6.bias"}
    assert "mlp.0.weight" not in changed(lab.base(), bare)
    a, b = (np.frombuffer(tensors(z)["walk_mlp.0.bias"], "<f4") for z in (bare, lab.base())); assert np.abs(a - b).max() < 1e-6
    a, b = (tensors(z)["walk_mlp.6.bias"] for z in (bare, p)); assert a == b and none != p
print("20 random points: same bytes as move-lab's helpers; layer 1 bias, layer 4 weights and bias change; without compensation layer 1 is the unedited one")
assert space.policy(space.edits(UNEDITED)) == lab.base(); print("the unedited point is the unedited file")

# 3. The affine wrapper around the unedited network answers the same, step by step.
for k in range(6):
    x = {n: float(v) for n, v in zip(NAMES, rng.uniform(space.LOW, space.HIGH))}
    x = {n: v * .3 if n[:4] == "pose" else v for n, v in x.items()}           # small poses, so that the duck walks for a while
    if k < 3: x["swing_hip_roll"] = 1.
    others, roll, late = compare(x, "flat", k)
    bound = abs(x["swing_hip_roll"] - 1) * .3 + 1e-4      # the file adds a hip roll rocking of at most 0.3 after the network, which a swing of the weights does not scale
    print(f"point {k}: other joints {others:.1e}, hip roll {roll:.1e}, hip roll after 2 s {late:.1e}" + (" (hip roll swing 1)" if k < 3 else ""))
    assert others < 1e-4 and roll < bound
print("all checks passed")
