'''
A barplot is useful for visualizing categorical variables.

1. Normal barplot
2. Stacked barplot (categorical ~ categorical)
3. Side-by-side (dodged) barplot: quantitative ~ categorical_1 * categorical_2

plt.bar(x, height, ...) draws bars.
NOTE: unlike ggplot's geom_bar(), plt.bar() does NOT count rows for you.
      It always works like geom_bar(stat = "identity"): you compute the heights first.
'''

import matplotlib.pyplot as plt
import numpy as np
import polars as pl

from data import get_pokemon

plt.rcParams["figure.figsize"] = (10, 6)   # applies to every figure created after this line
plt.rcParams["figure.dpi"] = 100

df_pokemon = get_pokemon()

generations = df_pokemon.get_column('generation').unique().sort().to_list()
x = np.arange(len(generations))            # bar positions 0, 1, 2, ...

# ========================================
# 1. Normal barplot
# ========================================

# Step 1: count rows per category
# counts = [df_pokemon.filter(pl.col('generation') == g).height for g in generations]
counts = df_pokemon.group_by('generation').agg(pl.len()).sort(by='generation').get_column('len').to_list()
# print(counts)

# Step 2: draw the bars
plt.bar(
    x,
    counts,
    color="#78c679",        # internal color
    edgecolor="#006837",    # border color
    alpha=0.5,              # opacity
    linewidth=1,            # width of border
    width=0.8,              # width of each bar (0-1)
)

plt.xticks(x, [str(g) for g in generations])
plt.xlabel("Generation")
plt.ylabel("Count")
plt.title("Barplot of Generation")
plt.show()

# ==============================================
# 2. Stacked barplot (categorical ~ categorical)
# ==============================================

# Count for every (generation, legendary) combination
groups = {False: "Normal", True: "Legendary"}
colors = plt.get_cmap("Dark2").colors   # same palette as colorbrewer2.org's "Dark2"

bottom = np.zeros(len(generations))     # where the next layer starts; begins at 0
for (is_legendary, name), color in zip(groups.items(), colors):
    counts = np.array([
        df_pokemon.filter(
            (pl.col('generation') == g) & (pl.col('legendary') == is_legendary)
        ).height
        for g in generations
    ])

    plt.bar(
        x,
        counts,
        bottom=bottom,          # stack this layer on top of the previous ones
        color=color,
        edgecolor="black",
        alpha=0.8,
        label=name,
    )
    bottom += counts            # move the base up for the next layer

plt.xticks(x, [str(g) for g in generations])
plt.xlabel("Generation")
plt.ylabel("Count")
plt.title("Stacked Barplot of Generation ~ Legendary")
plt.legend(title="Legendary")
plt.show()

# ==============================================================================
# 3. Side-by-side (dodged) barplot: quantitative ~ categorical_1 * categorical_2
# ==============================================================================

## Data preparation: mean attack for every (generation, legendary) combination ##
df_mean = (
    df_pokemon
    .group_by('generation', 'legendary')
    .agg(pl.col('attack').mean().alias('mean_attack'))
    .sort('generation', 'legendary')
)
print(df_mean)

## Draw the bars: shift each group left or right of the tick position ##
n_groups = len(groups)
bar_width = 0.8 / n_groups              # all bars of one generation share a width of 0.8

for i, ((is_legendary, name), color) in enumerate(zip(groups.items(), colors)):
    heights = []
    for g in generations:
        row = df_mean.filter((pl.col('generation') == g) & (pl.col('legendary') == is_legendary))
        heights.append(row.get_column('mean_attack')[0] if row.height > 0 else 0)  # 0 if the combination is missing

    offset = (i - (n_groups - 1) / 2) * bar_width   # e.g. 2 groups -> -0.2 and +0.2
    plt.bar(
        x + offset,             # shifted position = the "dodge"
        heights,
        width=bar_width,
        color=color,
        edgecolor="black",
        label=name,
    )

plt.xticks(x, [str(g) for g in generations])
plt.xlabel("Generation")
plt.ylabel("Mean Attack")
plt.title("Side-by-side Barplot of Mean Attack ~ Generation * Legendary")
plt.legend(title="Legendary")
plt.show()

## NOTE ##
# For a horizontal barplot, use plt.barh(y, width, ...) instead of plt.bar();
# stacking then uses left= instead of bottom=.
