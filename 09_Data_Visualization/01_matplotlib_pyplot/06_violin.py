'''
A violin plot combines features of box plots and density plots
=> to show the distribution of data across different categories.

1. Single violin plot
2. Multiple violin plots: quantitative ~ categorical
3. Violin plot and jittered scatter overlapped

plt.violinplot(dataset, ...) draws violin plots.
    dataset       one array -> one violin; a list of arrays -> one violin per array
    positions     x position of each violin (default 1, 2, 3, ...)
    widths        maximum width of each violin
    showmedians   draw a line at the median
    showextrema   draw lines at the min / max
    bw_method     smoothness of the density (smaller = more wiggly)

NOTE: matplotlib always cuts the violin at the min / max of the data
      (like ggplot's trim = TRUE); there is no trim = FALSE option.
'''

import matplotlib.pyplot as plt
import numpy as np
import polars as pl

from data import get_pokemon

plt.rcParams["figure.figsize"] = (10, 6)   # applies to every figure created after this line
plt.rcParams["figure.dpi"] = 100

df_pokemon = get_pokemon()


def add_small_boxplot(data, positions):
    '''Draw a narrow white notched boxplot inside each violin.'''
    plt.boxplot(
        data,
        positions=positions,
        notch=True,
        widths=0.1,
        patch_artist=True,
        showfliers=False,       # no outlier dots inside the violin
        boxprops=dict(facecolor="white", edgecolor="black", alpha=0.8),
        medianprops=dict(color="black", linewidth=1.5),
        whiskerprops=dict(color="black"),
        capprops=dict(color="black"),
    )


# ========================================
# 1. Single violin plot
# ========================================

attack = df_pokemon.get_column('attack').to_numpy()

vp = plt.violinplot(
    attack,
    positions=[1],
    widths=0.7,
    showextrema=False,      # hide min/max lines; the boxplot inside shows them
)

# Style the violin: vp["bodies"] holds one shape per violin
for body in vp["bodies"]:
    body.set_facecolor("#41b6c4")   # internal color of the violin
    body.set_edgecolor("#253494")   # border color of the violin
    body.set_linewidth(1.5)
    body.set_alpha(0.7)

add_small_boxplot([attack], positions=[1])

plt.xticks([1], ["All Pokemon"])
plt.ylabel("Attack")
plt.title("Violin Plot of Pokemon Attack")
plt.show()

# ====================================================
# 2. Multiple violin plots: quantitative ~ categorical
# ====================================================

generations = df_pokemon.get_column('generation').unique().sort().to_list()
positions = np.arange(1, len(generations) + 1)

# One array of attack values per generation -> one violin per array
attack_by_gen = [
    df_pokemon.filter(pl.col('generation') == g).get_column('attack').to_numpy()
    for g in generations
]

colors = plt.get_cmap("Set1").colors   # same palette as colorbrewer2.org's "Set1"

vp = plt.violinplot(attack_by_gen, positions=positions, widths=0.8, showextrema=False)

for body, color in zip(vp["bodies"], colors):
    body.set_facecolor(color)
    body.set_edgecolor("black")
    body.set_alpha(0.9)

add_small_boxplot(attack_by_gen, positions=positions)

plt.xticks(positions, [str(g) for g in generations])   # violinplot has no labels argument
plt.xlabel("Generation")
plt.ylabel("Attack")
plt.title("Violin Plot of Pokemon Attack ~ Generation")
plt.show()

# ============================================
# 3. Violin plot and jittered scatter overlapped
# ============================================

vp = plt.violinplot(attack_by_gen, positions=positions, widths=0.8, showextrema=False)   # violins first

for body, color in zip(vp["bodies"], colors):
    body.set_facecolor(color)
    body.set_edgecolor("black")
    body.set_alpha(0.7)

add_small_boxplot(attack_by_gen, positions=positions)                                    # boxplots next

# Jittered points last, so they sit on top
rng = np.random.default_rng(123)
for pos, values in zip(positions, attack_by_gen):
    x_jitter = pos + rng.uniform(-0.2, 0.2, size=len(values))   # random horizontal offset (width = 0.2)
    plt.scatter(x_jitter, values, color="black", s=8, alpha=0.3, zorder=3)

plt.xticks(positions, [str(g) for g in generations])
plt.xlabel("Generation")
plt.ylabel("Attack")
plt.title("Violin Plot with Data Points: Pokemon Attack ~ Generation")
plt.show()
