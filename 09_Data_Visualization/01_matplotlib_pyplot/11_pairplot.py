'''
Scatter matrix (pairs plot): a grid of plots for every pair of variables
    diagonal        : distribution of one variable (density)
    lower triangle  : scatter of the two variables
    upper triangle  : their correlation value

matplotlib has no pairs-plot function, so the grid is built by hand:
plt.subplots(n, n) creates the grid, then a nested loop fills it cell by cell.

NOTE: seaborn makes this much easier:
    sns.pairplot(df, hue="group", diag_kind="kde")
        -> scatter matrix in one call, optionally colored by group
    sns.PairGrid(df) + map_upper() / map_lower() / map_diag()
        -> choose the plot type for each part of the grid (like GGally's ggpairs)
'''

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import gaussian_kde

from data import get_pokemon

plt.rcParams["figure.dpi"] = 100

df_pokemon = get_pokemon()

stat_cols = ['hp', 'attack', 'defense', 'sp_atk', 'sp_def', 'speed']
stat_labels = ["HP", "Attack", "Defense", "Sp. Atk", "Sp. Def", "Speed"]
df_stats = df_pokemon.select(stat_cols)
n = len(stat_cols)

# ========================================
# Scatter matrix (pairs plot)
# ========================================

stats = df_stats.to_numpy()
fig, axes = plt.subplots(n, n, figsize=(14, 14))

for i in range(n):              # row    -> y variable
    for j in range(n):          # column -> x variable
        ax = axes[i, j]
        x, y = stats[:, j], stats[:, i]

        if i == j:
            # Diagonal: density of one variable
            grid = np.linspace(x.min(), x.max(), 200)
            dens = gaussian_kde(x)(grid)
            ax.fill_between(grid, dens, color="darkgreen", alpha=0.5)
            ax.plot(grid, dens, color="darkgreen")
            ax.set_yticks([])   # the density scale isn't the variable's scale, so hide it

        elif i > j:
            # Lower triangle: scatter
            ax.scatter(x, y, s=5, color="red", alpha=0.4)

        else:
            # Upper triangle: correlation value written in the middle
            r = np.corrcoef(x, y)[0, 1]
            ax.text(0.5, 0.5, f"r = {r:.2f}", transform=ax.transAxes,   # axes coordinates: (0.5, 0.5) = center
                    ha="center", va="center", fontsize=14, color="blue", fontweight="bold")
            ax.set_xticks([])
            ax.set_yticks([])

        # Variable names only on the outer edges
        if i == n - 1:
            ax.set_xlabel(stat_labels[j], fontsize=12, fontweight="bold")
        else:
            ax.set_xticklabels([])
        if j == 0 and i != 0:
            ax.set_ylabel(stat_labels[i], fontsize=12, fontweight="bold")
        elif j != 0:
            ax.set_yticklabels([])

axes[0, 0].set_ylabel(stat_labels[0], fontsize=12, fontweight="bold")
fig.suptitle("Scatter Matrix of Pokemon Stats", fontsize=18, fontweight="bold")
plt.tight_layout()
plt.show()
