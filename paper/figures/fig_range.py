"""APPENDIX ONLY, bar and sill are the narrow ones. Range of the published edits: share passed against bar height, sill height and shove size."""
import json
from style import *
E = json.loads((DATA / "evidence.json").read_text())
SPEC = {"low-bar": ("height of the 80 cm wide bar, cm", 19, lambda t: float(t.split()[0]) if t.endswith("cm") else None), "sill": ("height of the 80 cm wide sill, mm", 20, lambda t: float(t.split()[0]) if t.endswith("mm") else None),
        "shove": ("size of the shove, N s", .6, lambda t: float(t.split()[0]) if t.endswith("N s") else None)}
fig, axes = plt.subplots(1, 3, figsize=(6.5, 1.75), sharey=True); fig.subplots_adjust(wspace=.1)
for ax, (s, (label, at, read)) in zip(axes, SPEC.items()):
    p = {"edit": [], "walk": []}
    for q, t, a, b, n in E["extra"]:
        if q == s and (x := read(t)) is not None: p["edit"].append((x, a, n)); p["walk"].append((x, b, n))
    for k in p: p[k].append((at, E["second"][s][k], 100)); p[k].sort()
    for k, c, m in (("walk", GREY, "o"), ("edit", BLUE, "D")):
        xs = [v[0] for v in p[k]]; ys = [100 * v[1] / v[2] for v in p[k]]; ci = [wilson(v[1], v[2]) for v in p[k]]
        ax.plot(xs, ys, color=c, lw=1.4); ax.vlines(xs, [v[0] for v in ci], [v[1] for v in ci], color=c, lw=1)
        for x, y, v in zip(xs, ys, p[k]): ax.plot(x, y, m, ms=4.5, color=c if v[2] == 50 else "white", mec=c, mew=1.1)
    ax.set_xlabel(label); ax.set_ylim(-4, 104); ax.set_yticks([0, 50, 100]); ax.set_xticks(xs); ax.set_xticklabels([f"{x:g}" for x in xs]); ax.tick_params(length=2)
    if s == "low-bar": ax.invert_xaxis()
axes[0].set_ylabel("passed, %"); axes[0].text(17.5, 90, "edited", ha="center", va="top", fontsize=8); axes[0].text(17.5, 8, "unedited, best speed", ha="center", fontsize=8)
save(fig, "fig_range")
