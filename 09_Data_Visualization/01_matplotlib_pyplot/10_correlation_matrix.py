'''
1. Pearson correlation matrix
2. Spearman correlation matrix
3. Lower-triangle correlation matrix (hide the mirrored half)

A correlation matrix shows how strongly every pair of numeric variables move together:
    +1  -> perfectly increase together
     0  -> no linear relationship
    -1  -> one increases while the other decreases

Pearson  : measures LINEAR relationships; sensitive to outliers
Spearman : Pearson computed on the RANKS; measures monotonic relationships; robust to outliers

polars .corr() only computes Pearson; Spearman = rank every column first, then .corr().

NOTE: seaborn makes this much easier:
    sns.heatmap(corr, annot=True, fmt=".2f", cmap=..., vmin=-1, vmax=1, center=0, mask=...)
        -> colors, values, colorbar, tick labels and triangle masking in one call
'''

import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from matplotlib.colors import LinearSegmentedColormap

from data import get_pokemon

plt.rcParams["figure.dpi"] = 100

df_pokemon = get_pokemon()

stat_cols = ['hp', 'attack', 'defense', 'sp_atk', 'sp_def', 'speed']
stat_labels = ["HP", "Attack", "Defense", "Sp. Atk", "Sp. Def", "Speed"]
df_stats = df_pokemon.select(stat_cols)
n = len(stat_cols)

# Diverging colormap: negative -> red, zero -> gray, positive -> blue
cmap_corr = LinearSegmentedColormap.from_list("red_gray_blue", ["#F21A00", "#EEEEEE", "#3B9AB2"])


def plot_corr_matrix(corr, title, show_cell=None):
    '''Draw a correlation matrix with values written in each cell.

    show_cell: optional boolean matrix; cells marked False are left blank.
    '''
    plt.figure(figsize=(9, 7))

    data = corr if show_cell is None else np.ma.masked_where(~show_cell, corr)
    im = plt.imshow(data, cmap=cmap_corr, vmin=-1, vmax=1)   # cell centers at 0, 1, 2, ...

    for i in range(n):
        for j in range(n):
            if show_cell is not None and not show_cell[i, j]:
                continue
            plt.text(
                j, i, f"{corr[i, j]:.2f}",                      # x = column, y = row
                ha="center", va="center",
                fontsize=12, fontweight="bold",
                color="white" if abs(corr[i, j]) > 0.6 else "black",   # readable on dark cells
            )

    plt.xticks(range(n), stat_labels, rotation=45, ha="right")
    plt.yticks(range(n), stat_labels)
    plt.colorbar(im, label="Correlation")
    plt.title(title, fontsize=16, fontweight="bold")
    plt.tight_layout()
    plt.show()


# ========================================
# 1. Pearson correlation matrix
# ========================================

corr_pearson = df_stats.corr().to_numpy()
plot_corr_matrix(corr_pearson, "Correlation Matrix of Pokemon Stats (Pearson)")

# ========================================
# 2. Spearman correlation matrix
# ========================================

corr_spearman = df_stats.select(pl.all().rank()).corr().to_numpy()   # rank first, then Pearson
plot_corr_matrix(corr_spearman, "Correlation Matrix of Pokemon Stats (Spearman)")

# Compare the two: a big gap means outliers or a non-linear (but monotonic) relationship
print("Spearman - Pearson:")
print(pl.DataFrame(corr_spearman - corr_pearson, schema=stat_labels).with_columns(pl.all().round(2)))

# ============================================================
# 3. Lower-triangle correlation matrix (hide the mirrored half)
# ============================================================

# The matrix is symmetric (corr[i, j] == corr[j, i]) and the diagonal is always 1,
# so showing only the lower triangle removes the repetition.
lower = np.tril(np.ones((n, n), dtype=bool), k=-1)     # True below the diagonal only
plot_corr_matrix(corr_pearson, "Lower-Triangle Correlation Matrix (Pearson)", show_cell=lower)
