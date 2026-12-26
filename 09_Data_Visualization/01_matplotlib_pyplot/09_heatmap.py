'''
1. Basic heatmap
2. Heatmap with values on the tiles and a midpoint color scale
3. Heatmap with a viridis-family palette

A heatmap colors each cell of a 2D grid by its value.
    plt.imshow(matrix, ...)     : simple and fast, but no borders between cells
    plt.pcolormesh(matrix, ...) : supports borders between cells (edgecolors=, linewidth=)

matplotlib needs a 2D matrix (rows x columns), not long-format rows (x, y, value),
so data in long format is pivoted first.

NOTE: seaborn makes these much easier:
    sns.heatmap(matrix, annot=True, fmt=".1f", cmap=..., center=..., linewidths=1)
        -> colors, values on tiles, borders, colorbar and tick labels in one call

See 10_correlation_matrix.py for a heatmap of correlations.
'''

import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

from data import get_pokemon

plt.rcParams["figure.dpi"] = 100

df_pokemon = get_pokemon()

# ========================================
# Data preparation: mean attack per (type_1, generation)
# ========================================

## Long format: one row per (type_1, generation) pair ##
df_long = (
    df_pokemon
    .group_by('type_1', 'generation')
    .agg(pl.col('attack').mean().alias('mean_attack'))
    .with_columns(
        pl.col('type_1').cast(pl.String),
        pl.col('generation').cast(pl.String),
    )
)
print(df_long.head())

## Pivot to a matrix: rows = type_1, columns = generation ##
df_wide = (
    df_long
    .pivot(on='generation', index='type_1', values='mean_attack')
    .sort('type_1')
)
gen_cols = sorted(c for c in df_wide.columns if c != 'type_1')   # keep generation columns in order
print(df_wide)

types = df_wide.get_column('type_1').to_list()
matrix = df_wide.select(gen_cols).to_numpy()     # shape: (n_types, n_generations); NaN where a pair is missing

n_rows, n_cols = matrix.shape


def set_tick_labels():
    '''pcolormesh puts cell centers at 0.5, 1.5, 2.5, ...; label them with the categories.'''
    plt.xticks(np.arange(n_cols) + 0.5, gen_cols)
    plt.yticks(np.arange(n_rows) + 0.5, types)
    plt.gca().invert_yaxis()            # first row at the top, like a table
    plt.gca().set_aspect("equal")       # square tiles

# ========================================
# 1. Basic heatmap
# ========================================

plt.figure(figsize=(8, 10))

cmap_blue = LinearSegmentedColormap.from_list("white_blue", ["white", "#253494"])

mesh = plt.pcolormesh(
    np.ma.masked_invalid(matrix),       # mask NaN so missing pairs stay blank
    cmap=cmap_blue,                     # low -> white, high -> dark blue
    edgecolors="white",                 # border color between tiles
    linewidth=1.5,                      # border width
)

set_tick_labels()
plt.colorbar(mesh, label="Mean Attack")
plt.xlabel("Generation")
plt.ylabel("Type 1")
plt.title("Basic Heatmap: Mean Attack", fontsize=16, fontweight="bold")
plt.tight_layout()
plt.show()

# =============================================================
# 2. Heatmap with values on the tiles and a midpoint color scale
# =============================================================

plt.figure(figsize=(8, 10))

cmap_div = LinearSegmentedColormap.from_list("blue_yellow_red", ["#075AFF", "#FFFFCC", "#FF0000"])
midpoint = np.nanmean(matrix)           # value mapped to the middle color

mesh = plt.pcolormesh(
    np.ma.masked_invalid(matrix),
    cmap=cmap_div,
    norm=TwoSlopeNorm(vcenter=midpoint),    # below midpoint -> blue side, above -> red side
    edgecolors="black",
    linewidth=1,
    alpha=0.9,
)

# Write the value into every tile, one by one
for i in range(n_rows):
    for j in range(n_cols):
        if not np.isnan(matrix[i, j]):
            plt.text(
                j + 0.5, i + 0.5, f"{matrix[i, j]:.0f}",   # tile centers are at +0.5
                ha="center", va="center",
                fontsize=9, fontweight="bold", color="black",
            )

set_tick_labels()
plt.colorbar(mesh, label="Mean Attack")
plt.xlabel("Generation")
plt.ylabel("Type 1")
plt.title(f"Heatmap with Value Labels (midpoint = {midpoint:.0f})", fontsize=16, fontweight="bold")
plt.tight_layout()
plt.show()

# ========================================
# 3. Heatmap with a viridis-family palette
# ========================================

plt.figure(figsize=(8, 10))

mesh = plt.pcolormesh(
    np.ma.masked_invalid(matrix),
    cmap="plasma",                      # built in: "viridis", "plasma", "magma", "inferno", "cividis"
    edgecolors="white",
    linewidth=0.5,
)

set_tick_labels()
plt.colorbar(mesh, label="Mean Attack")
plt.xlabel("Generation")
plt.ylabel("Type 1")
plt.title("Heatmap with Plasma Color Palette", fontsize=16, fontweight="bold")
plt.tight_layout()
plt.show()

# NOTE: add "_r" to reverse any colormap, e.g. cmap="plasma_r".
