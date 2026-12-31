"""Shared look of all figures: one accent per arm, text at 7 pt or more at the printed width, embedded TrueType fonts."""
import pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parents[1]              # figures/
DATA = HERE.parent / "data"
INK, MUTED, GRID = "#1a1a1a", "#5f5f5f", "#d9d9d9"
BLUE, ORANGE, GREEN, PINK, GREY = "#0072B2", "#D55E00", "#009E73", "#CC79A7", "#6b6b6b"
plt.rcParams.update({"font.family": "serif", "font.serif": ["STIXGeneral"], "mathtext.fontset": "stix", "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7.5,
                     "ytick.labelsize": 7.5, "axes.titlesize": 8.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
                     "axes.linewidth": .6, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK, "axes.labelcolor": INK, "pdf.fonttype": 42})


def save(fig, name): fig.savefig(HERE / f"{name}.pdf", bbox_inches="tight", pad_inches=.02, dpi=300, metadata={"CreationDate": None}); plt.close(fig)


def wilson(k, n):
    z = 1.96; p = k / n; m, h = p + z * z / 2 / n, z * (p * (1 - p) / n + z * z / 4 / n / n) ** .5
    return 100 * (m - h) / (1 + z * z / n), 100 * (m + h) / (1 + z * z / n)


# The six methods, the same in every figure. Colour says who chooses the numbers, the line and the marker say what is changed.
METHODS = {"Edits": ("LLM, weight edits", BLUE, "-", "o", True), "Random": ("Random search, weight edits", ORANGE, "-", "s", True), "CMA": ("CMA-ES, weight edits", GREEN, "-", "D", True),
           "CMANoComp": ("CMA-ES, no compensation", GREEN, (0, (1.2, 1.2)), "D", False), "Cmds": ("Random search, commands", ORANGE, (0, (3, 3)), "s", False), "LLMCmds": ("LLM, commands", BLUE, (3, (3, 3)), "o", False)}
PANELS = {"Bar": "Bar at 19 cm", "Sill": "Sill of 20 mm", "Shove": "Shove of 0.6 N s"}
