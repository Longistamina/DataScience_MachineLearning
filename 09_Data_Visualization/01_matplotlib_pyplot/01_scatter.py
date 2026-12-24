'''
1. Basic scatter plot
2. Customize other parameters
3. Coloring based on discrete categories
4. Coloring based on continuous categories
'''

import matplotlib.pyplot as plt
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
# 1. Basic scatter plot
# ========================================

plt.scatter(x=df_pokemon.get_column('attack'), y=df_pokemon.get_column('defense'))
plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense scatter plot")
plt.show()

# ========================================
# 2. Customize other parameters
# ========================================

##------------------------------##
## Same style for every point   ##
##------------------------------##

plt.scatter(
    x=df_pokemon.get_column('attack'),
    y=df_pokemon.get_column('defense'),
    s=40,                   # marker size (area in points², default 36)
    color="teal",           # fill color
    marker="^",             # shape: "o" circle, "s" square, "^" triangle, "D" diamond, "x", "+", ...
    alpha=0.6,              # opacity (0 = clear, 1 = solid); helps where points overlap
    edgecolors="black",     # outline color
    linewidths=0.5,         # outline width
)
plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense scatter plot")
plt.show()

##-------------------------------##
## Size based on another column  ##
##-------------------------------##

plt.scatter(
    x=df_pokemon.get_column('attack'),
    y=df_pokemon.get_column('defense'),
    s=df_pokemon.get_column('hp') / 2,    # bigger HP -> bigger point (scale it so points aren't huge)
    alpha=0.5,
    edgecolors="white",
)
plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense (size = HP)")
plt.show()

# ==========================================
# 3. Coloring based on discrete categories
# ==========================================

##---------------------------------------------##
## One scatter per category (default colors)   ##
##---------------------------------------------##

for g in df_pokemon.get_column('generation').unique().sort():
    df_g = df_pokemon.filter(pl.col('generation') == g)
    plt.scatter(
        x=df_g.get_column('attack'),
        y=df_g.get_column('defense'),
        label=str(g),       # legend label for this group
        alpha=0.7,
    )

plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense by generation")
plt.legend(title="Generation")
plt.show()

##---------------------------------------------##
## Choose the color for each category yourself ##
##---------------------------------------------##

colors = {False: "lightgray", True: "crimson"}
labels = {False: "Normal", True: "Legendary"}

for is_legendary in [False, True]:     # draw normal first so legendary points sit on top
    df_l = df_pokemon.filter(pl.col('legendary') == is_legendary)
    plt.scatter(
        x=df_l.get_column('attack'),
        y=df_l.get_column('defense'),
        color=colors[is_legendary],
        label=labels[is_legendary],
        alpha=0.8,
    )

plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense: legendary vs normal")
plt.legend()
plt.show()

# ============================================
# 4. Coloring based on continuous categories
# ============================================

sc = plt.scatter(
    x=df_pokemon.get_column('attack'),
    y=df_pokemon.get_column('defense'),
    c=df_pokemon.get_column('speed'),   # numeric values that decide each point's color
    cmap="viridis",                     # sequential palette: "viridis", "plasma", "magma", "Blues", ...
    vmin=0, vmax=160,                   # optional: fix the color range instead of using min/max of the data
    alpha=0.8,
)

plt.colorbar(sc, label="Speed")         # a continuous color scale gets a colorbar, not a legend
plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense (color = Speed)")
plt.show()

# ============================================
# 5. Size based on counts (count plot)
# ============================================

# A count plot is a scatter plot of two categorical variables,
# where the size of each point shows how many rows share that (x, y) pair.

## Step 1: count every (type_1, generation) pair ##
df_count = (
    df_pokemon
    .group_by('type_1', 'generation')
    .len()                                          # column "len" holds the counts
    .with_columns(
        pl.col('type_1').cast(pl.String),
        pl.col('generation').cast(pl.String),
    )
)
print(df_count.head())

## Step 2: map the categories to integer positions (controls the order on the axes) ##
types = sorted(df_count.get_column('type_1').unique().to_list())
gens = sorted(df_count.get_column('generation').unique().to_list())

x = [types.index(t) for t in df_count.get_column('type_1')]
y = [gens.index(g) for g in df_count.get_column('generation')]

## Step 3: draw the scatter with size = count ##
size_scale = 15                                     # marker area per Pokemon; tune so points don't overlap

sc = plt.scatter(
    x, y,
    s=df_count.get_column('len') * size_scale,      # bigger count -> bigger point
    color="#41b6c4",                                # fill color of points
    edgecolors="#253494",                           # border color of points
    linewidths=1,
    alpha=0.7,
)

plt.xticks(range(len(types)), types, rotation=45, ha="right")   # category names instead of 0, 1, 2, ...
plt.yticks(range(len(gens)), gens)
plt.margins(0.05)                                   # a little space so edge points aren't cut off

## Step 4: size legend showing the real counts ##
handles, labels = sc.legend_elements(
    prop="sizes",                                   # build legend entries from the point sizes
    num=4,                                          # about 4 example sizes
    func=lambda s: s / size_scale,                  # convert marker area back into counts for the labels
    color="#41b6c4",
    alpha=0.7,
)
plt.legend(handles, labels, title="Count", loc="upper left", bbox_to_anchor=(1.02, 1),
           labelspacing=1.5, borderpad=1)          # extra spacing so the big circles don't overlap

plt.xlabel("Type 1")
plt.ylabel("Generation")
plt.title("Count Plot: Type 1 vs Generation")
plt.tight_layout()
plt.show()
