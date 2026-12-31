"""Unseen pass rate of every run, six methods, three situations, with mean and 95% bootstrap interval over runs. Reads ../data/runs.json, written by numbers.py."""
import json
import numpy as np
from style import *
R = json.loads((DATA / "runs.json").read_text())
fig, axes = plt.subplots(1, 3, figsize=(6.5, 2.9), sharex=True, sharey=True); fig.subplots_adjust(wspace=.14)
ROW = dict(zip(METHODS, (0, 1, 2, 3, 4.35, 5.35)))
for ax, (s, title) in zip(axes, PANELS.items()):
    for m, (name, c, _, mark, solid) in METHODS.items():
        r, y = R[f"{s} {m}"], ROW[m]; v = np.sort(r["runs"])
        level, last = np.zeros(len(v)), {}                       # runs that would cover each other are stacked in small steps
        for i, x in enumerate(v): level[i] = next(k for k in range(99) if last.get(k, -9) <= x - 2.6); last[level[i]] = x
        step = min(.085, .3 / max(level.max(), 1)); ax.plot(v, y + .12 + step * level, mark, ms=2.7 if mark != "D" else 2.4, mfc=c if solid else "white", mec=c, mew=.6, alpha=.8, clip_on=False, zorder=3)
        lo, hi = r["ci"]; ax.plot([lo, hi], [y - .17] * 2, color=INK, lw=1.3, solid_capstyle="butt", clip_on=False, zorder=4); ax.plot([r["mean"]] * 2, [y - .29, y - .05], color=INK, lw=1.7, solid_capstyle="butt", clip_on=False, zorder=5)
        right = hi < 82; ax.text(hi + 3 if right else lo - 3, y - .17, f"{r['mean']:.1f}", ha="left" if right else "right", va="center", fontsize=7.5)
    ax.set_title(title); ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 75, 100]); ax.set_ylim(5.85, -.5); ax.tick_params(length=2); ax.grid(axis="x", color=GRID, lw=.5); ax.set_axisbelow(True); ax.axhline(3.72, color=MUTED, lw=.6); ax.spines["left"].set_visible(False)
axes[1].set_xlabel("unseen starts passed, % (one mark per run; black: mean and 95% interval)")
axes[0].set_yticks(list(ROW.values()), [m[0] for m in METHODS.values()]); axes[0].tick_params(axis="y", length=0, labelcolor=INK, labelsize=8, pad=6)
for a in axes[1:]: a.tick_params(axis="y", length=0)
save(fig, "fig_runs")
