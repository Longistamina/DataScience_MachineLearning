'''
1. Most basic plot
2. Configurate the plot's title, axes' label and tick values
3. Configurate the legend
4. Configurate figure size
'''

import matplotlib.pyplot as plt
import numpy as np

from data import get_pokemon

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

# =========================================================
# 1. Most basic plot
# =========================================================

plt.scatter(x=df_pokemon.get_column('attack'), y=df_pokemon.get_column('defense'))
plt.show()

# ==============================================================
# 2. Configurate the plot's title, axes' label and tick values
# ==============================================================

##---------------------##
## Basic configuration ##
##---------------------##

plt.scatter(x=df_pokemon.get_column('attack'), y=df_pokemon.get_column('defense'))
plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense scatter plot")
plt.show()

##--------------------------------------------##
## Configurate color, font, size and location ##
##--------------------------------------------##

plt.scatter(x=df_pokemon.get_column('attack'), y=df_pokemon.get_column('defense'))

plt.xlabel(
    "Attack",
    color="darkred",        # text color (name, hex like "#8B0000", or RGB tuple)
    fontsize=14,            # size in points
    fontweight="bold",      # "normal", "bold", "light", or a number 100-900
    fontfamily="serif",     # "serif", "sans-serif", "monospace", or a font name
    loc="right",            # x-label position: "left", "center", "right"
    labelpad=10,            # gap between the label and the axis, in points
)

plt.ylabel(
    "Defense",
    color="navy",
    fontsize=14,
    fontstyle="italic",     # "normal", "italic", "oblique"
    loc="top",              # y-label position: "bottom", "center", "top"
    rotation=0,             # default is 90 (vertical); 0 makes it horizontal
    labelpad=25,            # a horizontal label needs more space
)

plt.title(
    "Pokemon Attack ~ Defense scatter plot",
    color="black",
    fontsize=18,
    fontweight="bold",
    loc="left",             # title position: "left", "center", "right"
    pad=15,                 # gap between the title and the plot
)

plt.show()

##-------------------------##
## Configurate axes' range ##
##-------------------------##

plt.scatter(x=df_pokemon.get_column('attack'), y=df_pokemon.get_column('defense'))

plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense scatter plot")

plt.xlim(0, 200)    # visible range of the x-axis
plt.ylim(0, 250)    # visible range of the y-axis

plt.show()

# NOTE: xlim/ylim only zoom the view; points outside the range still exist in the data.
# To actually remove them, filter first:
#   df_pokemon.filter(pl.col('attack').is_between(0, 200))

##----------------------------------------------------------##
## Configurate axes' ticks (position, label and appearance) ##
##----------------------------------------------------------##

plt.scatter(x=df_pokemon.get_column('attack'), y=df_pokemon.get_column('defense'))

plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense scatter plot")

plt.xticks(
    ticks=np.arange(0, 201, 50),                  # where the ticks go (the stop is exclusive, so use 201)
    labels=["zero", "50", "100", "150", "max"],   # text at each tick (same length as ticks; omit to show the numbers)
    fontsize=10, rotation=45, color="gray",       # appearance
)

plt.yticks(
    ticks=[0, 50, 100, 200, 250],                 # any list of values works
    fontsize=10, color="gray",
)

plt.show()

# ==============================================================
# 3. Configurate the legend
# ==============================================================

generation = df_pokemon.get_column('generation') # an expression

##--------------------------------------------------------------------##
## Method 1: assign a `fig` object, then use `*fig.legend_elements()` ##
##--------------------------------------------------------------------##

fig = plt.scatter(
    x=df_pokemon.get_column('attack'),
    y=df_pokemon.get_column('defense'),
    c=generation.to_numpy().astype(int), # the values that decide each point's color (Must be numeric)
    cmap='viridis', # the palette those values map onto
    alpha=0.7 # opacity
)

plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense scatter plot")

plt.legend(*fig.legend_elements(), title="Generation")

plt.show()

##--------------------------------------------------------------------------##
## Method 2: use for loop to draw differrent scatters with different labels ##
##--------------------------------------------------------------------------##

for g in generation.unique().sort():
    df_g = df_pokemon.sql(f"SELECT * FROM self WHERE generation = '{g}'") # generation is categorical, while g is numeric, so must use '{g}' to become string
    plt.scatter(
        x=df_g.get_column('attack'),
        y=df_g.get_column('defense'),
        label=str(g), # legend label for this plot
        alpha=1.
    )

plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense scatter plot")

plt.legend(title="Generation")

plt.show()

##-----------------------------------------##
## Configurate other information of legend ##
##-----------------------------------------##

for g in df_pokemon.get_column('generation').unique().sort():
    import polars as pl
    df_g = df_pokemon.filter(pl.col('generation') == g)
    plt.scatter(
        x=df_g.get_column('attack'),
        y=df_g.get_column('defense'),
        label=str(g),
        alpha=0.7
    )

plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense scatter plot")

plt.legend(
    title="Generation",
    loc="upper left",           # "best", "upper right", "lower left", "center", ...
    ncol=2,                     # number of columns
    fontsize=9,                 # size of the entry text
    title_fontsize=11,          # size of the title
    frameon=True,               # draw the box around the legend
    facecolor="white",          # box background color
    edgecolor="gray",           # box border color
    framealpha=0.8,             # box transparency (0 = clear, 1 = solid)
    shadow=False,               # drop shadow behind the box
    markerscale=1.5,            # make the legend dots bigger than the plot dots
    labelspacing=0.5,           # vertical gap between entries
    columnspacing=1.0,          # horizontal gap between columns
)

plt.show()

##---------------------------------##
## Put the legend outside the plot ##
##---------------------------------##

for g in df_pokemon.get_column('generation').unique().sort():
    import polars as pl
    df_g = df_pokemon.filter(pl.col('generation') == g)
    plt.scatter(
        x=df_g.get_column('attack'),
        y=df_g.get_column('defense'),
        label=str(g),
        alpha=0.7
    )

plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense scatter plot")

plt.legend(
    title="Generation",
    loc="upper left",              # which corner of the legend sits on the anchor
    bbox_to_anchor=(1.02, 1),      # anchor point: just right of the top-right corner
    borderaxespad=0,
)
plt.tight_layout()                 # stops the outside legend from being cut off
plt.show()

# =========================================================
# 4. Configurate figure size
# =========================================================

##-------------------------------##
## Size and resolution of a plot ##
##-------------------------------##

plt.figure(
    figsize=(10, 6),    # (width, height) in inches; the default is (6.4, 4.8)
    dpi=100,            # dots per inch: pixel size = figsize × dpi, so 1000 × 600 here
)

plt.scatter(x=df_pokemon.get_column('attack'), y=df_pokemon.get_column('defense'))
plt.xlabel("Attack")
plt.ylabel("Defense")
plt.title("Pokemon Attack ~ Defense scatter plot")
plt.show()

##----------------------------------##
## Default size for every plot      ##
##----------------------------------##

plt.rcParams["figure.figsize"] = (10, 6)   # applies to every figure created after this line
plt.rcParams["figure.dpi"] = 100
