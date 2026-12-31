"""Best practice score so far against practice rollouts, mean over runs, six methods. Reads ../data/runs.json, written by numbers.py."""
import json
from style import *
R = json.loads((DATA / "runs.json").read_text())
fig, axes = plt.subplots(1, 3, figsize=(6.5, 1.95), sharex=True, sharey=True); fig.subplots_adjust(wspace=.16)
for ax, (s, title) in zip(axes, PANELS.items()):
    for m, (name, c, ls, _, _) in reversed(METHODS.items()): ax.step([0, *range(10, 601, 10)], [0, *R[f"{s} {m}"]["curve"]], where="post", color=c, ls=ls, lw=1.5, label=name, clip_on=False, dash_capstyle="butt")
    ax.set_title(title, pad=7); ax.set_xlim(0, 600); ax.set_ylim(0, 10); ax.set_xticks([0, 200, 400, 600]); ax.set_yticks([0, 2, 4, 6, 8, 10]); ax.tick_params(length=2); ax.grid(axis="y", color=GRID, lw=.5); ax.set_axisbelow(True)
axes[0].set_ylabel("best practice score, of 10"); axes[1].set_xlabel("practice rollouts used")
handles = [plt.Line2D([], [], color=c, ls=ls, lw=1.5, label=n) for n, c, ls, _, _ in (METHODS[m] for m in ("Edits", "LLMCmds", "Random", "Cmds", "CMA", "CMANoComp"))]
fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(.5, -.06), ncol=3, frameon=False, fontsize=8, handlelength=2.6, columnspacing=1.6)
save(fig, "fig_search")
