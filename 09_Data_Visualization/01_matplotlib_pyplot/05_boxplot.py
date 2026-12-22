'''
1. Single boxplot
2. Multiple boxplots: quantitative ~ categorical
3. Boxplot and jittered scatter overlapped

plt.boxplot(data, ...) draws a boxplot.
    data          one array -> one box; a list of arrays -> one box per array
    notch         True draws a notched box (the notch ~ confidence interval of the median)
    patch_artist  MUST be True to fill the box with a color
    widths        width of the box
    orientation   "vertical" (default) or "horizontal"   (matplotlib >= 3.10; older versions use vert=False)
    tick_labels   names under each box                   (matplotlib >= 3.9;  older versions use labels=)
'''

import matplotlib.pyplot as plt
import numpy as np
import polars as pl

from data import get_pokemon

plt.rcParams["figure.figsize"] = (10, 6)   # applies to every figure created after this line
plt.rcParams["figure.dpi"] = 100

df_pokemon = get_pokemon()

# ========================================
# 1. Single boxplot
# ========================================

plt.boxplot(
    df_pokemon.get_column('attack').to_numpy(),
    notch=True,                 # draw a notched boxplot
    orientation="horizontal",   # horizontal box, like aes(x = value, y = "All")
    widths=0.5,                 # width of the box
    tick_labels=["All Pokemon"],
    patch_artist=True,          # needed so the box can be filled
    boxprops=dict(facecolor="#41b6c4", edgecolor="#253494", linewidth=1.5),   # fill + border of the box
    medianprops=dict(color="#253494", linewidth=2),                           # median line
    whiskerprops=dict(color="#253494", linewidth=1.5),                        # whisker lines
    capprops=dict(color="#253494", linewidth=1.5),                            # whisker end caps
    flierprops=dict(marker="o", markerfacecolor="#253494", markersize=5),     # outlier points
)

plt.xlabel("Attack")
plt.title("Notched Boxplot of Pokemon Attack")
plt.show()

# ===============================================
# 2. Multiple boxplots: quantitative ~ categorical
# ===============================================

generations = df_pokemon.get_column('generation').unique().sort().to_list()

# One array of attack values per generation -> one box per array
attack_by_gen = [
    df_pokemon.filter(pl.col('generation') == g).get_column('attack').to_numpy()
    for g in generations
]

bp = plt.boxplot(
    attack_by_gen,
    notch=True,
    tick_labels=[str(g) for g in generations],
    patch_artist=True,
    medianprops=dict(color="black", linewidth=1.5),
)

# Color each box separately: bp["boxes"] holds one box per group
colors = plt.get_cmap("Set1").colors   # same palette as colorbrewer2.org's "Set1"
for box, color in zip(bp["boxes"], colors):
    box.set_facecolor(color)
    box.set_edgecolor("black")
    box.set_alpha(0.9)

plt.xlabel("Generation")
plt.ylabel("Attack")
plt.title("Notched Boxplot of Pokemon Attack ~ Generation")
plt.show()

# NOTE: the x-axis labels already name each group, so no legend is needed.
#       To add one anyway: plt.legend(bp["boxes"], generations, title="Generation")

# ==========================================
# 3. Boxplot and jittered scatter overlapped
# ==========================================

bp = plt.boxplot(
    attack_by_gen,
    notch=True,
    tick_labels=[str(g) for g in generations],
    patch_artist=True,
    medianprops=dict(color="black", linewidth=1.5),
    showfliers=False,       # hide the boxplot's own outlier points; the jittered points already show them
)

for box, color in zip(bp["boxes"], colors):
    box.set_facecolor(color)
    box.set_edgecolor("black")
    box.set_alpha(0.9)

# Jitter: boxes sit at x = 1, 2, 3, ...; spread each group's points randomly around its box
rng = np.random.default_rng(123)
for i, values in enumerate(attack_by_gen, start=1):
    x_jitter = i + rng.uniform(-0.15, 0.15, size=len(values))   # random horizontal offset
    plt.scatter(x_jitter, values, color="black", s=10, alpha=0.3, zorder=3)  # zorder: draw on top of boxes

plt.xlabel("Generation")
plt.ylabel("Attack")
plt.title("Notched Boxplot of Pokemon Attack ~ Generation (with jitter)")
plt.show()

## NOTE ##
# Matplotlib has no geom_jitter(); add a small random x offset to each point yourself.
# Without the jitter, all points of a group sit on one vertical line and hide each other.
# Keep alpha low (~0.3) so the points don't cover the boxes.
