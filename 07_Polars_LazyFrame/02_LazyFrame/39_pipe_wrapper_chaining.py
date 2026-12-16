'''
Chaining methods is a style that lets you express a complete DataFrame workflow as a
sequence of transformations instead of creating many intermediate variables.

In Polars, this style works especially well with LazyFrame pipelines:

(
    lf
    .method1()
    .method2()
    .method3()
    .collect()
)

Important Polars ideas:
+ Prefer LazyFrame workflows with pl.scan_csv(...) when possible.
+ Use .collect() only when you need an eager result, such as plotting or calling external Python/SciPy functions.
+ Use .pipe(...) when a custom transformation does not fit neatly as a built-in method.
+ Polars does not have a pandas-style index; keep identifier/time columns as normal columns.

##------------------------------##
1. General chaining methods
2. Apply with .pipe() for custom functions
3. Apply with .group_by()
4. Apply with .plot

5. Enhance readability with `pipe(udf)`
6. Use `wraps` decorator to log more information
'''

import re
from functools import reduce, wraps
from pathlib import Path

import altair as alt
import polars as pl
from polars import col as c
from polars import selectors as cs
from scipy import stats

# Optional display settings
pl.Config.set_tbl_rows(12)
pl.Config.set_tbl_cols(12)
pl.Config.set_tbl_width_chars(120)
pl.Config.set_float_precision(4)

data_dir = next(Path.home().rglob("*/DataScience_MachineLearning/data"))
alt.renderers.enable("browser")

# =========================================================================================
# 1. General Chaining Methods
# =========================================================================================
'''
Use scan_csv(...) to start a lazy query.
Then chain rename, parsing, filtering, sorting, and selecting operations.

Unlike pandas, Polars does not use a datetime index. The date column remains a normal column.
'''

lf_aq = (
    pl.scan_csv(data_dir / "air_quality_no2_long.csv")
    .rename({"date.utc": "date"})
    .with_columns(
        c("date")
        .str.strptime(
            dtype=pl.Datetime(time_zone="UTC"),
            format="%Y-%m-%d %H:%M:%S%z",
            strict=False,
        )
        .alias("date")
    )
)

lf_aq_paris = (
    lf_aq
    .filter((c("country") == "FR") & (c("city") == "Paris"))
    .select("date", "value")
    .sort("date")
)

print(lf_aq_paris.head().collect())
# shape: (5, 2)
# ┌─────────────────────────┬─────────┐
# │ date                    ┆ value   │
# │ ---                     ┆ ---     │
# │ datetime[μs, UTC]       ┆ f64     │
# ╞═════════════════════════╪═════════╡
# │ 2019-05-07 01:00:00 UTC ┆ 25.0000 │
# │ 2019-05-07 02:00:00 UTC ┆ 27.7000 │
# │ 2019-05-07 03:00:00 UTC ┆ 50.4000 │
# │ 2019-05-07 04:00:00 UTC ┆ 61.9000 │
# │ 2019-05-07 05:00:00 UTC ┆ 72.4000 │
# └─────────────────────────┴─────────┘

# =========================================================================================
# 2. Apply with .pipe() for custom functions
# =========================================================================================
'''
.pipe(...) passes the current DataFrame/LazyFrame as the first argument to a function.
It is useful when you want to keep method chaining but need custom logic.

Polars LazyFrame.pipe(...) is still part of the lazy chain if the function returns a LazyFrame.
For external Python libraries like SciPy, collect first, then use pipe on the eager DataFrame.
'''

# Example with the Pokemon dataset: clean columns and cast selected columns.
lf_pokemon = (
    pl.scan_csv(data_dir / "pokemon.csv")
    .drop("#")
    .rename(lambda name: name.strip())
    .select(pl.all().name.replace(r"\s+", "_").name.replace(".", "", literal=True))
    .with_columns(
        c("Type_1", "Type_2").cast(pl.Categorical),
        c("Legendary").cast(pl.Boolean),
    )
    .pipe(lambda f: f.with_columns(
        c("Generation").cast(pl.String).cast(pl.Enum(f.select("Generation").collect().to_series().cast(pl.String).unique().sort())),
    ))                                               # Must use .collect() to realize the dataframe, to access the values for Enum casting
)

print(lf_pokemon.head().collect())
# shape: (5, 12)
# ┌────────────────┬────────┬────────┬───────┬─────┬────────┬─────────┬────────┬────────┬───────┬────────────┬───────────┐
# │ Name           ┆ Type_1 ┆ Type_2 ┆ Total ┆ HP  ┆ Attack ┆ Defense ┆ Sp_Atk ┆ Sp_Def ┆ Speed ┆ Generation ┆ Legendary │
# │ ---            ┆ ---    ┆ ---    ┆ ---   ┆ --- ┆ ---    ┆ ---     ┆ ---    ┆ ---    ┆ ---   ┆ ---        ┆ ---       │
# │ str            ┆ cat    ┆ cat    ┆ i64   ┆ i64 ┆ i64    ┆ i64     ┆ i64    ┆ i64    ┆ i64   ┆ enum       ┆ bool      │
# ╞════════════════╪════════╪════════╪═══════╪═════╪════════╪═════════╪════════╪════════╪═══════╪════════════╪═══════════╡
# │ Bulbasaur      ┆ Grass  ┆ Poison ┆ 318   ┆ 45  ┆ 49     ┆ 49      ┆ 65     ┆ 65     ┆ 45    ┆ 1          ┆ false     │
# │ Ivysaur        ┆ Grass  ┆ Poison ┆ 405   ┆ 60  ┆ 62     ┆ 63      ┆ 80     ┆ 80     ┆ 60    ┆ 1          ┆ false     │
# │ Venusaur       ┆ Grass  ┆ Poison ┆ 525   ┆ 80  ┆ 82     ┆ 83      ┆ 100    ┆ 100    ┆ 80    ┆ 1          ┆ false     │
# │ VenusaurMega   ┆ Grass  ┆ Poison ┆ 625   ┆ 80  ┆ 100    ┆ 123     ┆ 122    ┆ 120    ┆ 80    ┆ 1          ┆ false     │
# │ Venusaur       ┆        ┆        ┆       ┆     ┆        ┆         ┆        ┆        ┆       ┆            ┆           │
# │ Charmander     ┆ Fire   ┆ null   ┆ 309   ┆ 39  ┆ 52     ┆ 43      ┆ 60     ┆ 50     ┆ 65    ┆ 1          ┆ false     │
# └────────────────┴────────┴────────┴───────┴─────┴────────┴─────────┴────────┴────────┴───────┴────────────┴───────────┘

# Example with Boston Housing dataset and reframing technique.
qs = [0.25, 0.50, 0.75, 1.00]
ppfs = ["25th", "50th", "75th", "100th"]
lf_boston_stats = (
    pl.scan_csv(data_dir / "BostonHousing.csv")
    .rename(lambda col: col.lower())
    .select(
        c("rm").map_batches(lambda x: stats.norm.ppf(q=qs, loc=x.mean(), scale=x.std()), pl.Float64).alias("rm_norm"),
        c("lstat").map_batches(lambda x: stats.expon.ppf(q=qs, scale=x.mean()), pl.Float64).alias("lstat_expon"),
        c("medv").map_batches(lambda x: stats.gamma.ppf(q=qs, a=2, scale=x.mean()/2), pl.Float64).alias("medv_gamma")
    )
    .select(pl.Series("ppf", ppfs), pl.all())
)

print(lf_boston_stats.collect())
# shape: (4, 4)
# columns: index, rm_norm, lstat_expon, medv_gamma
# q=1 gives inf for these continuous distributions.

# =========================================================================================
# 3. Apply with .group_by()
# =========================================================================================
'''
Polars group_by().agg(...) keeps grouping keys as normal columns.
There is no need for pandas-style reset_index().

If you want pandas dropna=True behavior for group keys, drop null keys before group_by(...).
'''

print(
    lf_pokemon
    .drop_nulls(["Type_1", "Type_2"])
    .group_by("Type_1", "Type_2")
    .agg(
        c("HP").min().alias("min_HP"),
        c("HP").max().alias("max_HP"),
        c("HP").mean().alias("mean_HP"),
    )
    .sort("Type_1", "Type_2")
    .collect()
)
# shape: depends on observed Type_1 + Type_2 combinations
# columns: Type_1, Type_2, min_HP, max_HP, mean_HP

# =========================================================================================
# 4. Apply with .plot
# =========================================================================================
'''
Polars DataFrame.plot uses Altair-style charts.
LazyFrame does not plot directly, so collect the data needed for the chart first.

In a notebook, returning the chart object as the last line may render it.
In a normal editor such as Zed, saving to HTML is usually the most reliable workflow.
'''

# Box plot of Attack by Generation.
df_plot_attack = (
    lf_pokemon
    .select("Generation", "Attack")
    .collect()
)

chart_attack_box = (
    df_plot_attack
    .plot
    .boxplot(
        x=alt.X("Generation:N", title="Generation"),
        y=alt.Y("Attack:Q", title="Attack"),
    )
    .properties(
        width=650,
        height=350,
        title="Box Plot of Pokemon Attack by Generation",
    )
)
chart_attack_box.show()

# Scatter plot of Attack vs Defense.
chart_attack_defense = (
    lf_pokemon
    .select("Attack", "Defense", "Legendary")
    .collect()
    .plot
    .point(
        x=alt.X("Attack:Q", title="Attack"),
        y=alt.Y("Defense:Q", title="Defense"),
        color=alt.Color("Legendary:N", title="Legendary"),
    )
    .properties(
        width=650,
        height=350,
        title="Scatter Plot of Pokemon Attack vs Defense",
    )
)
chart_attack_defense.show()


# =========================================================================================
# 5. Enhance readability with `pipe(udf)`
# =========================================================================================
'''
Wrap each step in a small, named function and chain them with .pipe(...).
Each function accepts either a DataFrame or a LazyFrame and returns the same kind,
so the whole pipeline can stay lazy until the final .collect().
'''

Frame = pl.DataFrame | pl.LazyFrame

def scan_pokemon_csv(data_dir: str | Path) -> pl.LazyFrame:
    return pl.scan_csv(Path(data_dir)/"pokemon.csv")

def clean_columns_name(frame: Frame) -> Frame:
    return frame.rename(lambda name: re.sub(r"\s+", "_", name.strip()).replace(".", "").lower())

def convert_to_boolean(frame: Frame, *columns) -> Frame:
    columns = [str(col) for col in columns]
    return frame.with_columns(c(*columns).cast(pl.Boolean))

def convert_to_category(frame: Frame, *columns) -> Frame:
    columns = [str(col) for col in columns]
    return frame.with_columns(c(*columns).cast(pl.Categorical))

def convert_to_ordered(frame: Frame, *columns) -> Frame:
    # pl.Enum is Polars' ordered categorical, but it needs its categories up front,
    # so collect the sorted unique values of every column in a single pass first.
    columns = [str(col) for col in columns]
    categories = (
        frame.lazy()
        .select(c(col).cast(pl.String).drop_nulls().unique().sort().implode() for col in columns)
        .collect()
        .row(0)
    )
    return frame.with_columns(
        c(col).cast(pl.String).cast(pl.Enum(cats)) for col, cats in zip(columns, categories)
    )

##--------------------##

lf_pokemon = (
    scan_pokemon_csv(data_dir=data_dir)
    .drop('#')
    .pipe(clean_columns_name)
    .pipe(convert_to_boolean, 'legendary')
    .pipe(convert_to_category, 'type_1', 'type_2')
    .pipe(convert_to_ordered, 'generation')
)

print(lf_pokemon.head().collect())

# =========================================================================================
# 6. Use `wraps` decorator to log more information
# =========================================================================================
'''
log_shape prints the shape after each step. A LazyFrame has no shape until it is
collected, so for lazy frames it only reports "lazy".

Note: with a LazyFrame, these prints run while the query plan is being built,
not while the data is processed. Drop the .lazy() call below to see real shapes.
'''

Frame = pl.DataFrame | pl.LazyFrame

dict_subjects = {
    'Toán':'Math',
    'Ngữ văn':'Literature',
    'Địa lí':'Geography',
    'Lịch sử':'History',
    'Tiếng Anh':'English',
    'Sinh học':'Biology',
    'Vật lí':'Physics',
    'Hóa học':'Chemistry',
}

dict_translate = {
    'Nam': 'Male',
    'Nữ': 'Female',
    'Sở GDĐT Bắc Giang': 'Bac Giang DET', # DET: Dept of Education and Training
    'Sở GDĐT Hoà Bình': 'Hoa Binh DET',
    'Sở GDĐT Thừa Thiên -Huế': 'Thua Thien - Hue DET',
    'Trường Đại học Công nghiệp Tp. HCM': 'IUH' # IUH: Industrial University of Ho Chi Minh City
}

##-------------------##

def log_shape(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        if isinstance(result, pl.LazyFrame):
            print(f"{func.__name__}: lazy")
        else:
            print(f"{func.__name__}: {result.shape}")
        return result
    return wrapper

##-------------------##

@log_shape
def read_bac2016_excel(data_dir: str | Path) -> pl.DataFrame:
    return pl.read_excel(Path(data_dir)/"Baccalaureate_2016.xlsx")

@log_shape
def colnames_to_english(frame: Frame) -> Frame:
    return frame.rename({ # Change column names to English
        "SOBAODANH": "ID",
        "HO_TEN": "FULL_NAME",
        "NGAY_SINH": "BIRTHDAY",
        "TEN_CUMTHI": "EXAM_LOCATION",
        "GIOI_TINH": "GENDER",
        "DIEM_THI": "SCORE",
    })

@log_shape
def score_subjects_to_english(frame: Frame) -> Frame:
    # "Toán:  2.5  Ngữ văn:  3.2..." => "Math:  2.5  Ngữ văn:  3.2..." => "Math:  2.5  Literature:  3.2..."
    return frame.with_columns(
        reduce(
            lambda expr, item: expr.str.replace_all(item[0], item[1], literal=True),
            dict_subjects.items(),
            c('SCORE'),
        ).alias('SCORE')
    )

@log_shape
def remaining_values_to_english(frame: Frame) -> Frame:
    return frame.with_columns(cs.string().replace(dict_translate))

@log_shape
def to_category(frame: Frame, *columns) -> Frame:
    columns = [str(col) for col in columns]
    return frame.with_columns(c(*columns).cast(pl.Categorical))

@log_shape
def to_date(frame: Frame, *columns) -> Frame:
    columns = [str(col) for col in columns]
    return frame.with_columns(c(*columns).str.strptime(dtype=pl.Date, format='%d/%m/%Y', strict=False))

@log_shape
def extract_subjects_to_columns(frame: Frame, *subjects) -> Frame:
    subjects = [str(subj) for subj in subjects]
    return frame.with_columns(
        c('SCORE').str.extract(rf'{subj}:\s*(\d+\.?\d*)').cast(pl.Float32).alias(subj)
        for subj in subjects
    )

@log_shape
def drop_cols_log(frame: Frame, *columns) -> Frame:
    columns = [str(col) for col in columns]
    return frame.drop(*columns)

##-------------------##

print(
    read_bac2016_excel(data_dir)
    .lazy()                     # Remove this line to run eagerly and log real shapes
    .pipe(colnames_to_english)
    .pipe(score_subjects_to_english)
    .pipe(remaining_values_to_english)
    .pipe(to_category, 'EXAM_LOCATION', 'GENDER')
    .pipe(to_date, 'BIRTHDAY')
    .pipe(extract_subjects_to_columns, *dict_subjects.values())
    .pipe(drop_cols_log, 'SCORE', 'BIRTHDAY', 'EXAM_LOCATION')
    .head()                     # No index in Polars: ID stays a normal column
    .collect()
)
# read_bac2016_excel: (34826, 6)
# colnames_to_english: lazy
# score_subjects_to_english: lazy
# remaining_values_to_english: lazy
# to_category: lazy
# to_date: lazy
# extract_subjects_to_columns: lazy
# drop_cols_log: lazy
# shape: (5, 11)
# ┌───────────┬───────────────┬────────┬──────┬────────────┬───┬─────────┬─────────┬─────────┬─────────┬───────────┐
# │ ID        ┆ FULL_NAME     ┆ GENDER ┆ Math ┆ Literature ┆ … ┆ History ┆ English ┆ Biology ┆ Physics ┆ Chemistry │
# │ ---       ┆ ---           ┆ ---    ┆ ---  ┆ ---        ┆   ┆ ---     ┆ ---     ┆ ---     ┆ ---     ┆ ---       │
# │ str       ┆ str           ┆ cat    ┆ f32  ┆ f32        ┆   ┆ f32     ┆ f32     ┆ f32     ┆ f32     ┆ f32       │
# ╞═══════════╪═══════════════╪════════╪══════╪════════════╪═══╪═════════╪═════════╪═════════╪═════════╪═══════════╡
# │ 018000001 ┆ DƯƠNG VIỆT AN ┆ Male   ┆ 2.0  ┆ 5.5        ┆ … ┆ 3.0     ┆ null    ┆ null    ┆ null    ┆ null      │
# │ 018000002 ┆ ĐỖ VĂN AN     ┆ Male   ┆ 5.5  ┆ 5.25       ┆ … ┆ null    ┆ 3.68    ┆ null    ┆ null    ┆ null      │
# │ 018000003 ┆ ĐỖ XUÂN AN    ┆ Male   ┆ 4.5  ┆ 5.5        ┆ … ┆ null    ┆ 2.25    ┆ null    ┆ null    ┆ null      │
# │ 018000004 ┆ ĐẶNG PHÚC AN  ┆ Female ┆ 3.0  ┆ 6.0        ┆ … ┆ null    ┆ 1.5     ┆ null    ┆ null    ┆ null      │
# │ 018000005 ┆ ĐẶNG VĂN AN   ┆ Male   ┆ 2.25 ┆ 4.75       ┆ … ┆ null    ┆ 2.0     ┆ null    ┆ null    ┆ null      │
# └───────────┴───────────────┴────────┴──────┴────────────┴───┴─────────┴─────────┴─────────┴─────────┴───────────┘
