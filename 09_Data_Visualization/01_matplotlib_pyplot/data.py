from pathlib import Path

import polars as pl
from polars import col as c

data_dir = next(Path.home().rglob("*/DataScience_MachineLearning/data"))

def get_pokemon():
    lf_pokemon = (
        pl.scan_csv(data_dir / "pokemon.csv")
        .drop("#")
        .rename(lambda name: name.strip())
        .select(pl.all().name.to_lowercase().name.replace(r"\s+", "_").name.replace(".", "", literal=True))
        .with_columns(
            c("type_1", "type_2").cast(pl.Categorical),
            c("legendary").cast(pl.Boolean),
        )
        .pipe(lambda f: f.with_columns(
            c("generation").cast(pl.String).cast(pl.Enum(f.select("generation").collect().to_series().cast(pl.String).unique().sort())),
        ))                                               # Must use .collect() to realize the dataframe, to access the values for Enum casting
    )

    return lf_pokemon.collect()
