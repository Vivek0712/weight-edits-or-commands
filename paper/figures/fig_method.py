"""The edit space on the network, and the loop around it."""
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon
from style import *
fig, ax = plt.subplots(figsize=(6.5, 2.35)); ax.set_xlim(0, 130); ax.set_ylim(0, 47); ax.axis("off")
LIGHT, PALE = "#cfe3f1", "#efefef"


def box(x, y, w, h, text, face="white", edge=MUTED, size=7.5): ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1", fc=face, ec=edge, lw=.8)); ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, linespacing=1.25)
def go(*p, **k):
    for a, b in zip(p[:-2], p[1:-1]): ax.plot(*zip(a, b), color=INK, lw=.9, solid_capstyle="butt")
    ax.add_patch(FancyArrowPatch(p[-2], p[-1], arrowstyle="-|>", mutation_scale=7, lw=.9, color=INK, shrinkA=0, shrinkB=0))
def layer(x, h0, h1, text, face, edge): ax.add_patch(Polygon([(x, 33 - h0), (x + 10, 33 - h1), (x + 10, 33 + h1), (x, 33 + h0)], fc=face, ec=edge, lw=.9)); ax.text(x + 5, 33, text, ha="center", va="center", fontsize=7.5, linespacing=1.3)


box(0, 25, 17, 16, "65 inputs $x$\nangles, speeds,\nlast action $a$")
layer(23, 5, 10, "$W_1,b_1$", LIGHT, BLUE); layer(35, 10, 8, "$W_2,b_2$", PALE, MUTED); layer(47, 8, 6, "$W_3,b_3$", PALE, MUTED); layer(59, 6, 3.6, "$W_4,b_4$", LIGHT, BLUE)
box(74.5, 25, 22, 16, "joint targets\n$q_0+s\\,a$, then\nsmoothing, servos")
box(102, 25, 28, 16, "simulated biped:\nbar, sill or shove,\n10 new practice starts")
go((17, 33), (22.6, 33)); go((69, 33), (74.2, 33)); go((96.5, 33), (101.7, 33))
go((116, 41), (116, 45.5), (8.5, 45.5), (8.5, 41.3)); ax.text(62, 46.2, "50 times a second", ha="center", va="bottom", fontsize=7, color=MUTED)
box(102, 3, 28, 13, "feedback: passed, fell,\ntouched, two median\ndistances"); go((116.5, 25), (116.5, 16.3))
box(62, 3, 34, 13, "proposer: LLM,\nrandom search or CMA-ES,\nat most 60 tries"); go((102, 9.5), (96.3, 9.5))
box(17, 3, 38, 13, "11 numbers: 6 pose shifts,\n4 swing factors, forward speed", LIGHT, BLUE); go((62, 9.5), (55.3, 9.5))
go((28, 16), (28, 25.3)); go((50, 16), (50, 20.5), (64, 20.5), (64, 27.8))
go((17, 9.5), (8.5, 9.5), (8.5, 24.7)); ax.text(9.5, 18.7, "commands", fontsize=7, color=MUTED, ha="left")
ax.text(29, 18.7, "input shift", fontsize=7, color=MUTED, ha="left"); ax.text(65.2, 21.2, "output gain and shift", fontsize=7, color=MUTED, ha="left")
save(fig, "fig_method")
