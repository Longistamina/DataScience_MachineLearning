'''
Chaining Methods is a technique in Pandas that allows you to apply multiple methods to a DataFrame or Series in a single line of code. This approach can make your code more concise and readable
by reducing the need for intermediate variables.

(
    df
    .method1()
    .method2()
    .method3()
)

##------------------------------##

1. General Chaining Methods
2. Apply with .pipe() for custom functions
3. Apply with .groupby()
4. Apply with .plot() / .plot.method()

5. Enhance readability with `pipe(udf)`
6. Use `wraps` decorator to log more information
'''

from functools import wraps
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from pandas import col as c

data_dir = Path.home().rglob("*/DataScience_MachineLearning/data")
data_dir = next(data_dir)

# =========================================================================================
# 1. General Chaining Methods
# =========================================================================================

# Time series DataFrame
df_aq = (
    pd.read_csv(data_dir/"air_quality_no2_long.csv")
    .rename(columns={"date.utc": "date"})
    .assign(date = lambda df: pd.to_datetime(df["date"], format="%Y-%m-%d %H:%M:%S%z"))
)

# Time series as Series
s_aq = (
    df_aq.copy()
    .query("(country == 'FR') & (city == 'Paris')")
    .set_index("date")
    .reindex(columns=["value"])
    .squeeze() # Convert Single-Column DataFrame to Series
)

# =========================================================================================
# 2. Apply with .pipe() for custom functions
# =========================================================================================

# Example with Pokemon dataset
df_pokemon = (
    pd.read_csv(
        filepath_or_buffer=data_dir/"pokemon.csv",
        dtype={
            "Type 1": "category",
            "Type 2": "category",
            "Generation": "category",
            "Legendary": "bool"
        }
    )
    .drop(columns=["#"])
    .pipe(lambda df: df.set_axis(df.columns.str.strip().str.replace(r"\s+", "_", regex=True).str.replace(".", "").str.lower(), axis=1))
    .assign(Generation = c('Generation').cat.as_ordered())
)

from scipy import stats

# Example with Boston Housing dataset and reframing technique
df_boston_stats = (
    pd.read_csv(data_dir/"BostonHousing.csv")
    .pipe(lambda df: df.set_axis(df.columns.str.lower(), axis=1))
    .reindex(columns=["rm", "lstat", "medv"]) # select specific columns
    .pipe(
        lambda df: pd.DataFrame(
            {
                "rm_norm": stats.norm.ppf(q=[0.25, 0.5, 0.75, 1], loc=df["rm"].mean(), scale=df["rm"].std()),
                "lstat_expon": stats.expon.ppf(q=[0.25, 0.5, 0.75, 1], scale=df["lstat"].mean()),
                "medv_gamma": stats.gamma.ppf(q=[0.25, 0.5, 0.75, 1], a=2, scale=df["medv"].mean() / 2),
            },
            index=["ppf_25th", "ppf_50th", "ppf_75th", "ppf_100th"],
        )
    )
)

print(df_boston_stats)
#             rm_norm  lstat_expon  medv_gamma
# ppf_25th   5.810726     3.640059   10.830154
# ppf_50th   6.284634     8.770435   18.908934
# ppf_75th   6.758542    17.540870   30.336306
# ppf_100th       inf          inf         inf

# =========================================================================================
# 3. Apply with .groupby()
# =========================================================================================

print(
    df_pokemon
    .groupby(by=['Type_1', 'Type_2'], dropna=True, observed=False)
    .agg(
        min_HP = ('HP', 'min'),
        max_HP = ('HP', 'max'),
        mean_HP = ('HP', 'mean')
    )
    .reset_index() # Reset index to turn the group keys into a column
)

# =========================================================================================
# 4. Apply with .plot() / .plot.method()
# =========================================================================================

# Using .plot()
df_pokemon.plot(
    kind="box",
    column="Attack",            # Dependent variable
    by="Generation",            # Group by "Generation" column
    notch=True,
    color="purple",             # Color of the box
    title="Box Plot of Pokemon Attack by Generation",  # Title of the plot
    ylabel="Attack",             # Label for the y-axis
    xlabel="Generation",         # Label for the x-axis
    figsize=(10, 6)              # Size of the figure
)
plt.show() # Display the plot

# Using .plot.method()
df_pokemon.plot.box(
    column="Attack",            # Dependent variable
    by="Generation",            # Group by "Generation" column
    notch=True,
    color="green",             # Color of the box
    title="Box Plot of Pokemon Attack by Generation",  # Title of the plot
    ylabel="Attack",             # Label for the y-axis
    xlabel="Generation",         # Label for the x-axis
    figsize=(10, 6)              # Size of the figure
)
plt.show() # Display the plot

# =========================================================================================
# 5. Enhance readability with `pipe(udf)`
# =========================================================================================

def read_pokemon_csv(data_dir: str | Path) -> pd.DataFrame:
    return pd.read_csv(Path(data_dir)/"pokemon.csv")

def clean_columns_name(df: pd.DataFrame) -> pd.DataFrame:
    return df.set_axis(df.columns.str.strip().str.replace(r"\s+", "_", regex=True).str.replace(".", "").str.lower(), axis=1)

def convert_to_boolean(df: pd.DataFrame, *columns) -> pd.DataFrame:
    columns = [str(col) for col in columns]
    return df.assign(**{col: c(col).astype('bool') for col in columns})

def convert_to_category(df: pd.DataFrame, *columns) -> pd.DataFrame:
    columns = [str(col) for col in columns]
    return df.assign(**{col: c(col).astype('category') for col in columns})

def convert_to_ordered(df: pd.DataFrame, *columns) -> pd.DataFrame:
    columns = [str(col) for col in columns]
    return df.assign(**{col: c(col).astype('category').cat.as_ordered() for col in columns})

##--------------------##

df_pokemon = (
    read_pokemon_csv(data_dir=data_dir)
    .drop(columns=['#'])
    .pipe(clean_columns_name)
    .pipe(convert_to_boolean, 'legendary')
    .pipe(convert_to_category, 'type_1', 'type_2')
    .pipe(convert_to_ordered, 'generation')
)

print(df_pokemon.head())

# =========================================================================================
# 6. Use `wraps` decorator to log more information
# =========================================================================================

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
        print(f"{func.__name__}: {result.shape}")
        return result
    return wrapper

##-------------------##

@log_shape
def read_bac2016_excel(data_dir: str | Path) -> pd.DataFrame:
    return pd.read_excel(Path(data_dir)/"Baccalaureate_2016.xlsx")

@log_shape
def colnames_to_english(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns={ # Change column names to English
        "SOBAODANH": "ID",
        "HO_TEN": "FULL_NAME",
        "NGAY_SINH": "BIRTHDAY",
        "TEN_CUMTHI": "EXAM_LOCATION",
        "GIOI_TINH": "GENDER",
        "DIEM_THI": "SCORE",
    })

@log_shape
def score_subjects_to_english(df: pd.DataFrame) -> pd.DataFrame:
    def rename_subjects(subjects_str):
        for viet, eng in dict_subjects.items():
            subjects_str = subjects_str.replace(viet, eng)
        return subjects_str
    return df.assign(SCORE = lambda df: df['SCORE'].apply(rename_subjects))

@log_shape
def remaining_values_to_english(df: pd.DataFrame) -> pd.DataFrame:
    return df.replace(to_replace=dict_translate)

@log_shape
def to_category(df: pd.DataFrame, *columns) -> pd.DataFrame:
    columns = [str(col) for col in columns]
    return df.assign(**{col: c(col).astype('category') for col in columns})

@log_shape
def to_datetime(df: pd.DataFrame, *columns) -> pd.DataFrame:
    columns = [str(col) for col in columns]
    return df.assign(**{col: pd.to_datetime(df[col], format='%d/%m/%Y', errors='coerce') for col in columns})

@log_shape
def extract_subjects_to_columns(df: pd.DataFrame, *subjects) -> pd.DataFrame:
    subjects = [str(subj) for subj in subjects]
    return df.assign(**{subj: df['SCORE'].str.extract(fr'{subj}:\s*(\d+\.*\d*)', expand=False).astype(float) for subj in subjects})

@log_shape
def drop_cols_log(df: pd.DataFrame, *columns) -> pd.DataFrame:
    columns = [str(col) for col in columns]
    return df.drop(columns=columns)

##-------------------##

print(
    read_bac2016_excel(data_dir)
    .pipe(colnames_to_english)
    .pipe(score_subjects_to_english)
    .pipe(remaining_values_to_english)
    .pipe(to_category, 'EXAM_LOCATION', 'GENDER')
    .pipe(to_datetime, 'BIRTHDAY')
    .pipe(extract_subjects_to_columns, *dict_subjects.values())
    .pipe(drop_cols_log, 'SCORE', 'BIRTHDAY', 'EXAM_LOCATION')
    .set_index('ID')
    .head()
)
# read_bac2016_excel: (34826, 6)
# colnames_to_english: (34826, 6)
# score_subjects_to_english: (34826, 6)
# remaining_values_to_english: (34826, 6)
# to_category: (34826, 6)
# to_datetime: (34826, 6)
# extract_subjects_to_columns: (34826, 14)
# drop_cols_log: (34826, 11)
#                FULL_NAME  GENDER  Math  Literature  Geography  History  English  Biology  Physics  Chemistry
# ID
# 018000001  DƯƠNG VIỆT AN    Male  2.00        5.50       5.00      3.0      NaN      NaN      NaN        NaN
# 018000002      ĐỖ VĂN AN    Male  5.50        5.25       5.50      NaN     3.68      NaN      NaN        NaN
# 018000003     ĐỖ XUÂN AN    Male  4.50        5.50       3.75      NaN     2.25      NaN      NaN        NaN
# 018000004   ĐẶNG PHÚC AN  Female  3.00        6.00       5.50      NaN     1.50      NaN      NaN        NaN
# 018000005    ĐẶNG VĂN AN    Male  2.25        4.75       5.25      NaN     2.00      NaN      NaN        NaN
