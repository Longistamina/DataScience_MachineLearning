'''
1. Basic reference lines
2. Multiple reference lines with labels
3. Reference lines based on calculated statistics
4. Performance zones using reference lines

plt.axhline(y=...)                      : horizontal line across the whole plot
plt.axvline(x=...)                      : vertical line across the whole plot
plt.axline((x0, y0), slope=...)         : infinite line through a point with a slope
plt.hlines(y=[...], xmin=..., xmax=...) : several horizontal lines over a given x range
plt.vlines(x=[...], ymin=..., ymax=...) : several vertical lines over a given y range

Line styles (linestyle / ls):
    "-"  solid    "--" dashed    ":"  dotted    "-." dash-dot
    (0, (10, 3))  custom dash pattern: 10 points on, 3 points off
'''

import matplotlib.pyplot as plt
import numpy as np
import polars as pl

from data import get_pokemon

plt.rcParams["figure.figsize"] = (10, 6)   # applies to every figure created after this line
plt.rcParams["figure.dpi"] = 100

df_pokemon = get_pokemon()
print(df_pokemon.head())
# shape: (5, 12)
# ┌───────────────────────┬────────┬────────┬───────┬───┬────────┬───────┬────────────┬───────────┐
# │ name                  ┆ type_1 ┆ type_2 ┆ total ┆ … ┆ sp_def ┆ speed ┆ generation ┆ legendary │
# │ ---                   ┆ ---    ┆ ---    ┆ ---   ┆   ┆ ---    ┆ ---   ┆ ---        ┆ ---       │
# │ str                   ┆ cat    ┆ cat    ┆ i64   ┆   ┆ i64    ┆ i64   ┆ enum       ┆ bool      │
# ╞═══════════════════════╪════════╪════════╪═══════╪═══╪════════╪═══════╪════════════╪═══════════╡
# │ Bulbasaur             ┆ Grass  ┆ Poison ┆ 318   ┆ … ┆ 65     ┆ 45    ┆ 1          ┆ false     │
# │ Ivysaur               ┆ Grass  ┆ Poison ┆ 405   ┆ … ┆ 80     ┆ 60    ┆ 1          ┆ false     │
# │ Venusaur              ┆ Grass  ┆ Poison ┆ 525   ┆ … ┆ 100    ┆ 80    ┆ 1          ┆ false     │
# │ VenusaurMega Venusaur ┆ Grass  ┆ Poison ┆ 625   ┆ … ┆ 120    ┆ 80    ┆ 1          ┆ false     │
# │ Charmander            ┆ Fire   ┆ null   ┆ 309   ┆ … ┆ 50     ┆ 65    ┆ 1          ┆ false     │
# └───────────────────────┴────────┴────────┴───────┴───┴────────┴───────┴────────────┴───────────┘

# ========================================
# 1. Basic reference lines
# ========================================

plt.scatter(
    x=df_pokemon.get_column('attack'),
    y=df_pokemon.get_column('defense'),
    s=30,
    alpha=0.6,
    color="#253494",
)

# Horizontal line at y = 100 (defense threshold)
plt.axhline(
    y=100,
    color="#FF0000",
    linestyle="--",
    linewidth=1.5,
)

# Vertical line at x = 100 (attack threshold)
plt.axvline(
    x=100,
    color="#00AA00",
    linestyle=":",
    linewidth=1.5,
)

# Diagonal line: axline needs a point the line passes through, plus a slope.
# The point (0, intercept) turns "slope + intercept" into axline's form.
plt.axline(
    (0, 0),             # passes through the origin
    slope=1,            # attack == defense
    color="#41b6c4",
    linestyle="-",
    linewidth=2,
)

plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense with reference lines")
plt.show()

# ========================================
# 2. Multiple reference lines with labels
# ========================================

month = np.arange(1, 13)
actual_sales = np.array([45, 52, 48, 60, 75, 89, 92, 88, 72, 65, 58, 85])
month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

plt.plot(month, actual_sales, color="#253494", linewidth=2, alpha=0.8)
plt.scatter(month, actual_sales, color="#41b6c4", s=60, zorder=3)  # zorder: draw points on top of the line

# Target line; `label` makes it appear in the legend
plt.axhline(y=70, color="#FF0000", linestyle="--", linewidth=2, label="Target")

##----------------------------------------------------------##
## Several lines with different styles -> loop over them   ##
##----------------------------------------------------------##

zones = [
    (50, "#FFA500", ":",            "Low"),
    (80, "#00AA00", "-.",           "Good"),
    (90, "#0066CC", (0, (10, 3)),   "Excellent"),
]
for y, color, style, name in zones:
    plt.axhline(y=y, color=color, linestyle=style, linewidth=1.2, label=name)

##------------------------------------------------------------##
## Several lines with the same style -> one vlines() call     ##
##------------------------------------------------------------##

plt.vlines(
    x=[3.5, 6.5, 9.5],          # quarter boundaries
    ymin=40, ymax=100,          # vlines needs the y range (axvline doesn't)
    color="gray",
    linestyle="-",
    alpha=0.5,
    linewidth=1,
)

# Trend line: y = 1.5x + 45 -> passes through (0, 45)
plt.axline((0, 45), slope=1.5, color="#9932CC", linestyle=(0, (10, 3)), linewidth=1.5, label="Trend")

plt.xticks(month, month_names)
plt.xlabel("Month")
plt.ylabel("Sales (Units)")
plt.title("Sales Performance with Multiple Reference Lines")
plt.legend(loc="upper left", bbox_to_anchor=(1.02, 1), borderaxespad=0)
plt.tight_layout()
plt.show()

# ==================================================
# 3. Reference lines based on calculated statistics
# ==================================================

attack = df_pokemon.get_column('attack').to_numpy()
defense = df_pokemon.get_column('defense').to_numpy()

mean_attack = attack.mean()
mean_defense = defense.mean()

# Linear regression: polyfit with degree 1 returns [slope, intercept]
slope_val, intercept_val = np.polyfit(attack, defense, 1)

# Points colored by group
for is_legendary, color, name in [(False, "#377eb8", "Normal"), (True, "#e41a1c", "Legendary")]:
    df_l = df_pokemon.filter(pl.col('legendary') == is_legendary)
    plt.scatter(
        x=df_l.get_column('attack'),
        y=df_l.get_column('defense'),
        color=color,
        s=30,
        alpha=0.7,
        label=name,
    )

plt.axhline(y=mean_defense, color="#FF0000", linestyle="--", linewidth=1.5,
            label=f"Mean defense ({mean_defense:.1f})")
plt.axvline(x=mean_attack, color="#00AA00", linestyle="--", linewidth=1.5,
            label=f"Mean attack ({mean_attack:.1f})")
plt.axline((0, intercept_val), slope=slope_val, color="black", linestyle="-", linewidth=2,
           label=f"Regression (y = {slope_val:.2f}x + {intercept_val:.1f})")
plt.axline((0, 0), slope=1, color="#9932CC", linestyle=":", linewidth=1.5,
           label="Identity (y = x)")

plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense with statistical reference lines")
plt.legend(loc="upper left", bbox_to_anchor=(1.02, 1), borderaxespad=0)
plt.tight_layout()
plt.show()

# ==========================================
# 4. Performance zones using reference lines
# ==========================================

quarter = np.arange(1, 9)
revenue = np.array([2.1, 2.8, 2.4, 3.2, 3.5, 3.1, 3.8, 4.2])
quarter_label = [f"Q{q}\n{year}" for year in (2023, 2024) for q in range(1, 5)]

plt.bar(quarter, revenue, color="#41b6c4", alpha=0.8, width=0.7)

# Zone boundaries with a text label at the right end of each line
zones = [
    (2.5, "#FF6B6B", "-",  2.0, "Minimum Target"),
    (3.0, "#FFA500", "--", 1.5, "Good Performance"),
    (3.5, "#00AA00", ":",  1.5, "Excellent"),
]
for y, color, style, width, name in zones:
    plt.axhline(y=y, color=color, linestyle=style, linewidth=width)
    plt.text(
        8.5, y, name,           # x, y, text
        color=color,
        fontweight="bold",
        ha="left",              # horizontal alignment: text starts at x
        va="center",            # vertical alignment: text is centered on y
    )

# Year boundary
plt.axvline(x=4.5, color="black", linestyle="-", linewidth=2, alpha=0.7)

# Growth trend: y = 0.25x + 1.9
plt.axline((0, 1.9), slope=0.25, color="#9932CC", linestyle=(0, (10, 3)), linewidth=1.5)

plt.xticks(quarter, quarter_label)
plt.ylim(0, 4.5)
plt.yticks(np.arange(0, 4.6, 0.5), [f"${v:.1f}M" for v in np.arange(0, 4.6, 0.5)])
plt.xlim(0.4, 8.6)              # fix the x range so axline doesn't stretch the view
plt.xlabel("Quarter")
plt.ylabel("Revenue")
plt.title("Quarterly Revenue with Performance Zones")
plt.tight_layout()
plt.show()
