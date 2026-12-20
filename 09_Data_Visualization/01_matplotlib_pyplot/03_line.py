'''
1. Single line plot
2. Multiple line plots: trends by categorical groups
3. Line plot with different line styles and markers

plt.plot(x, y, ...) draws a line; it is useful for visualizing time-series data.

Common parameters:
    color       line color
    linewidth   line thickness (lw)
    linestyle   "-" solid, "--" dashed, ":" dotted, "-." dash-dot (ls)
    marker      draw a marker at each point: "o" circle, "^" triangle, "D" diamond, "s" square, ...
    markersize  marker size (ms)
    alpha       opacity (0 = clear, 1 = solid)
    label       name shown in the legend
'''

import matplotlib.pyplot as plt
import numpy as np
import polars as pl

plt.rcParams["figure.figsize"] = (10, 6)   # applies to every figure created after this line
plt.rcParams["figure.dpi"] = 100

# Sample time-series data
rng = np.random.default_rng(123)           # seeded random generator, so results are reproducible

df_time = pl.DataFrame({
    "time_point": np.arange(1, 21),
    "measurement": np.cumsum(rng.normal(loc=0.5, scale=1, size=20)) + 10,
})

# Explain "np.cumsum(rng.normal(loc=0.5, scale=1, size=20)) + 10"
## "rng.normal(loc=0.5, scale=1, size=20)" generates 20 random numbers from a normal distribution
##      (example: [0.8, -0.2, 1.3, 0.1, 1.5, -0.3, ...])
## "np.cumsum(...)" calculates the cumulative sum of those numbers (example: [0.8, 0.6, 1.9, 2.0, ...])
## "+ 10" adds 10 to every element (example: [10.8, 10.6, 11.9, 12.0, ...])

print(df_time.head())
# shape: (5, 2)
# ┌────────────┬─────────────┐
# │ time_point ┆ measurement │
# │ ---        ┆ ---         │
# │ i64        ┆ f64         │
# ╞════════════╪═════════════╡
# │ 1          ┆ 9.510879    │
# │ 2          ┆ 9.643092    │
# │ 3          ┆ 11.431017   │
# │ 4          ┆ 12.124992   │
# │ 5          ┆ 13.545223   │
# └────────────┴─────────────┘

# ========================================
# 1. Single line plot
# ========================================

plt.plot(
    df_time.get_column('time_point'),
    df_time.get_column('measurement'),
    color="#253494",            # line color
    linewidth=2,                # line thickness
    linestyle="-",              # line type
    marker="o",                 # a marker at each data point (replaces a separate scatter)
    markersize=7,
    markerfacecolor="#41b6c4",  # marker fill color (can differ from the line color)
    markeredgecolor="#41b6c4",  # marker outline color
    alpha=0.9,
)

plt.xlabel("Time Point")
plt.ylabel("Measurement Value")
plt.title("Single Line Plot: Measurement Over Time")
plt.xticks(np.arange(1, 21))    # show every time point
plt.show()

# ====================================================
# 2. Multiple line plots: trends by categorical groups
# ====================================================

rng = np.random.default_rng(123)

df_grouped = pl.DataFrame({
    "time_point": np.tile(np.arange(1, 16), 3),                         # 1..15, 1..15, 1..15
    "species": np.repeat(["setosa", "versicolor", "virginica"], 15),    # each name repeated 15 times
    "avg_measurement": np.concatenate([
        np.cumsum(rng.normal(0.3, 0.8, 15)) + 5,    # setosa
        np.cumsum(rng.normal(0.5, 0.9, 15)) + 7,    # versicolor
        np.cumsum(rng.normal(0.7, 1.0, 15)) + 9,    # virginica
    ]),
})

print(df_grouped.head())
# shape: (5, 3)
# ┌────────────┬─────────┬─────────────────┐
# │ time_point ┆ species ┆ avg_measurement │
# │ ---        ┆ ---     ┆ ---             │
# │ i64        ┆ str     ┆ f64             │
# ╞════════════╪═════════╪═════════════════╡
# │ 1          ┆ setosa  ┆ 4.508703        │
# │ 2          ┆ setosa  ┆ 4.514474        │
# │ 3          ┆ setosa  ┆ 5.844814        │
# │ 4          ┆ setosa  ┆ 6.299993        │
# │ 5          ┆ setosa  ┆ 7.336178        │
# └────────────┴─────────┴─────────────────┘

# One plt.plot() call per group; matplotlib picks a new color for each call
for sp in df_grouped.get_column('species').unique().sort():
    df_sp = df_grouped.filter(pl.col('species') == sp)
    plt.plot(
        df_sp.get_column('time_point'),
        df_sp.get_column('avg_measurement'),
        linewidth=2,
        marker="o",
        markersize=5,
        alpha=0.9,
        label=sp,               # legend label for this line
    )

plt.xlabel("Time Point")
plt.ylabel("Average Measurement")
plt.title("Multiple Line Plot: Species Trends Over Time")
plt.legend(title="Species")
plt.show()

##----------------------------------------------##
## Pick the color palette for the groups        ##
##----------------------------------------------##

# Colors from a named colormap ("Set1" here, same palettes as colorbrewer2.org)
colors = plt.get_cmap("Set1").colors   # a tuple of RGB colors

for i, sp in enumerate(df_grouped.get_column('species').unique().sort()):
    df_sp = df_grouped.filter(pl.col('species') == sp)
    plt.plot(
        df_sp.get_column('time_point'),
        df_sp.get_column('avg_measurement'),
        color=colors[i],
        linewidth=2,
        marker="o",
        markersize=5,
        label=sp,
    )

plt.xlabel("Time Point")
plt.ylabel("Average Measurement")
plt.title("Multiple Line Plot: Species Trends Over Time (Set1 palette)")
plt.legend(title="Species")
plt.show()

# ===================================================
# 3. Line plot with different line styles and markers
# ===================================================

# One style per group: color, line style and marker
styles = {
    "setosa":     {"color": "#e41a1c", "linestyle": "-",  "marker": "o"},   # solid, circle
    "versicolor": {"color": "#377eb8", "linestyle": "--", "marker": "^"},   # dashed, triangle
    "virginica":  {"color": "#4daf4a", "linestyle": ":",  "marker": "D"},   # dotted, diamond
}

for sp, style in styles.items():
    df_sp = df_grouped.filter(pl.col('species') == sp)
    plt.plot(
        df_sp.get_column('time_point'),
        df_sp.get_column('avg_measurement'),
        **style,                # unpacks the dict into color=..., linestyle=..., marker=...
        linewidth=2,
        markersize=7,
        alpha=0.9,
        label=sp,
    )

plt.xlabel("Time Point")
plt.ylabel("Average Measurement")
plt.title("Enhanced Line Plot: Multiple Styles by Species")
plt.legend(title="Species")     # the legend shows color, line style and marker together
plt.show()
