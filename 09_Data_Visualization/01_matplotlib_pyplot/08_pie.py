'''
1. Basic pie chart
2. Pie chart with percentage labels and custom styling
3. Donut chart (pie chart with a hole in the center)
4. Pie chart from the Pokemon dataset

plt.pie(values, ...) draws a pie chart directly (no polar-coordinate trick needed).
    labels        text next to each slice
    colors        one color per slice
    autopct       format of the percentage shown inside each slice, e.g. "%.1f%%"
    startangle    angle (degrees) where the first slice starts; 90 = top
    counterclock  False draws slices clockwise
    wedgeprops    style of the slices, e.g. dict(edgecolor="white", linewidth=2, width=0.4)
    textprops     style of all the text, e.g. dict(color="white", fontsize=12)
'''

import matplotlib.pyplot as plt
import polars as pl

from data import get_pokemon

plt.rcParams["figure.figsize"] = (10, 6)   # applies to every figure created after this line
plt.rcParams["figure.dpi"] = 100

# Sample data
df_pie = pl.DataFrame({
    "category": ["Category A", "Category B", "Category C", "Category D"],
    "value": [25, 35, 20, 20],
})

categories = df_pie.get_column('category').to_list()
values = df_pie.get_column('value').to_numpy()

# ========================================
# 1. Basic pie chart
# ========================================

plt.pie(
    values,
    colors=plt.get_cmap("Set1").colors,                 # same palette as colorbrewer2.org's "Set1"
    startangle=90,                                      # first slice starts at the top
    counterclock=False,                                 # slices go clockwise
    wedgeprops=dict(edgecolor="white", linewidth=2),    # white border between slices
)

plt.legend(categories, title="Categories", loc="center left", bbox_to_anchor=(1, 0.5))
plt.title("Basic Pie Chart Distribution", fontsize=18, fontweight="bold")
plt.axis("equal")       # keep the pie a circle, not an oval
plt.tight_layout()
plt.show()

# =====================================================
# 2. Pie chart with percentage labels and custom styling
# =====================================================

plt.pie(
    values,
    colors=["#41b6c4", "#253494", "#c994c7", "#fdae6b"],   # pick each slice's color yourself
    autopct="%.1f%%",                                     # percentage inside each slice (computed for you)
    startangle=90,
    counterclock=False,
    wedgeprops=dict(edgecolor="white", linewidth=2, alpha=0.9),
    textprops=dict(color="white", fontsize=14, fontweight="bold"),
)

plt.legend(categories, title="Categories", loc="center left", bbox_to_anchor=(1, 0.5))
plt.title("Enhanced Pie Chart with Percentage Labels", fontsize=18, fontweight="bold")
plt.axis("equal")
plt.tight_layout()
plt.show()

# NOTE: autopct="%.1f%%" -> "%.1f" is the number with 1 decimal, "%%" prints a literal "%".

# ===================================================
# 3. Donut chart (pie chart with a hole in the center)
# ===================================================

percentages = values / values.sum() * 100

plt.pie(
    values,
    labels=[f"{c}\n{p:.1f}%" for c, p in zip(categories, percentages)],   # category + percentage
    labeldistance=0.8,          # move labels onto the ring (1 = edge of the pie)
    colors=plt.get_cmap("Set1").colors,
    startangle=90,
    counterclock=False,
    wedgeprops=dict(width=0.4, edgecolor="white", linewidth=2),   # width < 1 cuts out the center
    textprops=dict(color="black", fontsize=11, fontweight="bold", ha="center"),
)

plt.title("Donut Chart with Category Labels", fontsize=18, fontweight="bold")
plt.axis("equal")
plt.show()

# ======================================
# 4. Pie chart from the Pokemon dataset
# ======================================

# Count rows per generation
df_pokemon = get_pokemon()
df_counts = df_pokemon.group_by('generation').len().sort('generation')   # column "len" holds the counts
print(df_counts)

generations = df_counts.get_column('generation').to_list()
counts = df_counts.get_column('len').to_numpy()
percentages = counts / counts.sum() * 100

plt.pie(
    counts,
    labels=[f"Gen {g}\n{n} ({p:.1f}%)" for g, n, p in zip(generations, counts, percentages)],
    labeldistance=0.65,         # put the labels inside the slices
    colors=plt.get_cmap("Set1").colors,
    startangle=90,
    counterclock=False,
    wedgeprops=dict(edgecolor="black", linewidth=1.5, alpha=0.8),
    textprops=dict(color="white", fontsize=11, fontweight="bold", ha="center"),
)

plt.title("Pokemon Dataset: Generation Distribution", fontsize=18, fontweight="bold")
plt.axis("equal")
plt.show()      # no legend: the labels are already on the chart
