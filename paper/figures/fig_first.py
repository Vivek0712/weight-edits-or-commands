"""APPENDIX ONLY, bar and sill are the narrow ones. Published first results: both scored tests, 100 starts per point, Wilson 95% intervals."""
import json
from style import *
E = json.loads((DATA / "evidence.json").read_text())
fig, axes = plt.subplots(1, 3, figsize=(6.5, 1.75), sharex=True, sharey=True); fig.subplots_adjust(wspace=.08)
for ax, s, title in zip(axes, ("low-bar", "sill", "shove"), ("Bar at 19 cm, 80 cm wide", "Sill of 20 mm, 80 cm wide", "Shove of 0.6 N s")):
    y = 0; ticks = []
    for t, test in (("first", 1), ("second", 2)):
        r = E[t][s]
        for key, name, c, m in (("walk", "Unedited, best speed", GREY, "o"), ("other", "Best other published", ORANGE, "s"), ("edit", "Edited", BLUE, "D")):
            y -= 1
            if key in r:
                k = r[key]; lo, hi = wilson(k, 100); ax.plot([lo, hi], [y, y], color=c, lw=1.6, solid_capstyle="round"); ax.plot(k, y, m, color=c, ms=5, mec="white", mew=.6)
                ax.text(hi + 3 if hi < 80 else lo - 3, y, str(k), va="center", ha="left" if hi < 80 else "right", fontsize=7.5, bbox=dict(fc="white", ec="none", pad=.8))
            else: ax.text(2, y, "not run", va="center", fontsize=7, color=MUTED)
            ticks.append((y, name))
        y -= .8
    ax.set_title(title); ax.set_xlim(-3, 103); ax.set_xticks([0, 40, 80]); ax.axvline(80, color=MUTED, lw=.7, ls=(0, (3, 2))); ax.set_xlabel("passed, of 100"); ax.tick_params(length=2)
    ax.axhline(-3.9, color=GRID, lw=.6)
axes[0].set_ylim(y + .1, -.3); axes[0].set_yticks([v for v, _ in ticks], [n for _, n in ticks]); axes[0].tick_params(axis="y", length=0)
for y, t in ((-2, "First test"), (-5.8, "Second test")): axes[2].text(1.03, y, t, transform=axes[2].get_yaxis_transform(), rotation=270, va="center", fontsize=8)
save(fig, "fig_first")
