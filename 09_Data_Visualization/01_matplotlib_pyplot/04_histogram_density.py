'''
1. Basic histogram
2. Histogram with density on the y-axis
3. Density curve
4. Many overlapping density curves
5. Combine histogram and density curve
6. Split histogram and density by groups

plt.hist(x, ...) draws a histogram.
Matplotlib has NO built-in density curve (like ggplot's geom_density()).
We compute it with scipy.stats.gaussian_kde, then draw it with plt.plot() / plt.fill_between().
'''

import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from scipy.stats import gaussian_kde

from data import get_pokemon

plt.rcParams["figure.figsize"] = (10, 6)   # applies to every figure created after this line
plt.rcParams["figure.dpi"] = 100

df_pokemon = get_pokemon()
attack = df_pokemon.get_column('attack').to_numpy()

# ========================================
# 1. Basic histogram
# ========================================

plt.hist(
    attack,
    bins=10,                # number of bins (can also be a list of bin edges)
    color="#7fcdbb",        # internal color of the bins
    edgecolor="#2c7fb8",    # border color of the bins
    linewidth=1.5,          # thickness of the border line
)

plt.xlabel("Attack")
plt.ylabel("Count")
plt.title("Histogram of Pokemon Attack")
plt.show()

# ========================================
# 2. Histogram with density on the y-axis
# ========================================

plt.hist(
    attack,
    bins=10,
    density=True,           # y-axis shows density instead of count (total bar area = 1)
    color="#7fcdbb",
    edgecolor="#2c7fb8",
    linewidth=1.5,
)

plt.xlabel("Attack")
plt.ylabel("Density")
plt.title("Density Histogram of Pokemon Attack")
plt.show()

# ========================================
# 3. Density curve
# ========================================

# Step 1: estimate the density (kernel density estimation, same idea as geom_density())
kde = gaussian_kde(attack)

# Step 2: evaluate it on a smooth grid of x values
x_grid = np.linspace(attack.min(), attack.max(), 300)
y_density = kde(x_grid)

# Step 3: draw the area and the border curve
plt.fill_between(
    x_grid, y_density,
    color="#bcbddc",        # color of the area under the curve
    alpha=0.5,              # opacity of the area
)
plt.plot(
    x_grid, y_density,
    color="#756bb1",        # color of the border curve
    linewidth=1.5,          # thickness of the curve
)

plt.xlabel("Attack")
plt.ylabel("Density")
plt.title("Density of Pokemon Attack")
plt.show()

# NOTE: gaussian_kde(attack, bw_method=0.2) controls smoothness;
#       smaller values give a more wiggly curve, larger values a smoother one.

# ========================================
# 4. Many overlapping density curves
# ========================================

colors = plt.get_cmap("Dark2").colors   # same palette as colorbrewer2.org's "Dark2"
x_grid = np.linspace(attack.min(), attack.max(), 300)

for i, g in enumerate(df_pokemon.get_column('generation').unique().sort()):
    attack_g = df_pokemon.filter(pl.col('generation') == g).get_column('attack').to_numpy()
    y_density = gaussian_kde(attack_g)(x_grid)

    plt.fill_between(x_grid, y_density, color=colors[i], alpha=0.1)     # area
    plt.plot(x_grid, y_density, color=colors[i], linewidth=1.5,         # curve (+ legend entry)
             label=str(g))

plt.xlabel("Attack")
plt.ylabel("Density")
plt.title("Density of Pokemon Attack by Generation")
plt.legend(title="Generation", loc="upper right")   # remove this line to hide the legend
plt.show()

# ========================================
# 5. Combine histogram and density curve
# ========================================

# density=True puts the histogram on the same scale as the density curve
plt.hist(attack, bins=10, density=True, color="#2c7fb8", edgecolor="black")   # histogram first

x_grid = np.linspace(attack.min(), attack.max(), 300)
plt.plot(x_grid, gaussian_kde(attack)(x_grid), color="red", linewidth=1.5)    # curve on top

plt.xlabel("Attack")
plt.ylabel("Density")
plt.title("Histogram and Density of Pokemon Attack")
plt.show()

# ========================================
# 6. Split histogram and density by groups
# ========================================

groups = {False: ("Normal", "#377eb8"), True: ("Legendary", "#e41a1c")}
bin_edges = np.linspace(attack.min(), attack.max(), 21)   # shared bin edges so the bars line up across groups
x_grid = np.linspace(attack.min(), attack.max(), 300)

for is_legendary, (name, color) in groups.items():
    attack_l = df_pokemon.filter(pl.col('legendary') == is_legendary).get_column('attack').to_numpy()

    plt.hist(
        attack_l,
        bins=bin_edges,
        density=True,
        color=color,
        edgecolor="black",
        alpha=0.6,
        label=name,
    )

    y_density = gaussian_kde(attack_l)(x_grid)
    plt.fill_between(x_grid, y_density, color=color, alpha=0.3)
    plt.plot(x_grid, y_density, color=color, linewidth=1.5)

plt.xlabel("Attack")
plt.ylabel("Density")
plt.title("Histogram and Density of Pokemon Attack: Legendary vs Normal")
plt.legend()
plt.show()
