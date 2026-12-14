'''
Polars SQL: read/scan-style table functions in SQL queries.

For example, you can do something like
    FROM read_csv('my_csv_file.csv')
    FROM read_csv('{path_to_csv}')

1. read_csv('path.csv')
2. read_parquet('path.parquet')
3. read_json('path.ndjson')
4. read_ipc('path.arrow')
5. When SQL table functions are not the best fit
6. Practical path and source advice
'''

import json
from pathlib import Path
from tempfile import gettempdir, mkdtemp

import polars as pl

# Optional display settings for tutorial output.
pl.Config.set_tbl_rows(12)
pl.Config.set_tbl_cols(12)
pl.Config.set_tbl_width_chars(120)
pl.Config.set_float_precision(2)

def sql_path(path: Path) -> str:
    '''Return a file path that is safe to place inside a single-quoted SQL string.'''
    return path.as_posix().replace("'", "''")

# =========================================================================================
# 0. Setup Data
# =========================================================================================
'''
Use tiny temporary files so the examples are completely self-contained.

In a real project, replace these temporary paths with paths to your own CSV,
Parquet, NDJSON, JSON, or IPC files.
'''

# Keep the files available while running examples and collecting lazy results.
# Python selects the system temp directory, and mkdtemp creates a unique subfolder.
tmp_path = Path(mkdtemp(prefix="polars_sql_demo_", dir=gettempdir()))
print(f"Demo files: {tmp_path}")

# One dataset reused for CSV and Parquet examples.
df_orders = pl.DataFrame(
    {
        "order_id": [1, 2, 3, 4, 5, 6],
        "customer": ["Alice", "Bob", "Alice", "Diana", "Bob", "Evan"],
        "region": ["East", "West", "East", "North", "West", "North"],
        "amount": [120.0, 80.0, 220.0, 150.0, 90.0, 310.0],
        "quantity": [2, 1, 3, 2, 1, 4],
    }
)

# A second simple dataset for JSON / NDJSON.
df_products = pl.DataFrame(
    {
        "product_id": [101, 102, 103, 104],
        "product": ["Keyboard", "Mouse", "Monitor", "Desk"],
        "category": ["Electronics", "Electronics", "Electronics", "Furniture"],
        "price": [45.0, 25.0, 180.0, 320.0],
    }
)

# A third simple dataset for IPC.
df_cities = pl.DataFrame(
    {
        "country": ["USA", "USA", "USA", "Netherlands"],
        "city": ["New York", "Los Angeles", "Chicago", "Amsterdam"],
        "population": [8_399_000, 3_997_000, 2_705_000, 900_000],
    }
)

csv_path = tmp_path / "orders.csv"
parquet_path = tmp_path / "orders.parquet"
ndjson_path = tmp_path / "products.ndjson"
standard_json_path = tmp_path / "products_array.json"
ipc_path = tmp_path / "cities.arrow"

df_orders.write_csv(csv_path)
df_orders.write_parquet(parquet_path)
df_products.write_ndjson(ndjson_path)

# This is a standard JSON array. It is NOT used with SQL read_json(...).
# It is used later to show the native-read-then-register fallback pattern.
standard_json_path.write_text(
    json.dumps(df_products.to_dicts(), indent=4),
    encoding="utf-8",
)

df_cities.write_ipc(ipc_path)

ctx = pl.SQLContext()

print(df_orders)
print(df_products)
print(df_cities)

# =========================================================================================
# 1. read_csv('path.csv')
# =========================================================================================
'''
read_csv(...) reads a CSV file directly from the SQL query.

This is the SQL table-function version of starting from pl.scan_csv(...)
when you want to stay lazy.
'''

print(
    pl.sql(
        f'''
        SELECT order_id, customer, region, amount
        FROM read_csv('{sql_path(csv_path)}')
        WHERE amount >= 100
        ORDER BY order_id
        '''
    )
    .collect()
)
# shape: (4, 4)
# ┌──────────┬──────────┬────────┬────────┐
# │ order_id ┆ customer ┆ region ┆ amount │
# │ ---      ┆ ---      ┆ ---    ┆ ---    │
# │ i64      ┆ str      ┆ str    ┆ f64    │
# ╞══════════╪══════════╪════════╪════════╡
# │ 1        ┆ Alice    ┆ East   ┆ 120.00 │
# │ 3        ┆ Alice    ┆ East   ┆ 220.00 │
# │ 4        ┆ Diana    ┆ North  ┆ 150.00 │
# │ 6        ┆ Evan     ┆ North  ┆ 310.00 │
# └──────────┴──────────┴────────┴────────┘

print(
    ctx
    .execute(
        f'''
        SELECT order_id, customer, region, amount
        FROM read_csv('{sql_path(csv_path)}')
        WHERE amount >= 100
        ORDER BY order_id
        '''
    )
    .collect()
)

# =========================================================================================
# 2. read_parquet('path.parquet')
# =========================================================================================
'''
read_parquet(...) reads a Parquet file directly from SQL.

Parquet is a columnar format, so it is usually a better storage format than
CSV for larger analytical workflows. Native Polars code would usually start
from pl.scan_parquet(...).
'''

print(
    pl.sql(
        f'''
        SELECT
            region,
            COUNT(*) AS n_orders,
            SUM(amount * quantity) AS revenue
        FROM read_parquet('{sql_path(parquet_path)}')
        GROUP BY region
        ORDER BY revenue DESC
        '''
    )
    .collect()
)
# shape: (3, 3)
# ┌────────┬──────────┬─────────┐
# │ region ┆ n_orders ┆ revenue │
# │ ---    ┆ ---      ┆ ---     │
# │ str    ┆ i64      ┆ f64     │
# ╞════════╪══════════╪═════════╡
# │ North  ┆ 2        ┆ 1540.00 │
# │ East   ┆ 2        ┆ 900.00  │
# │ West   ┆ 2        ┆ 170.00  │
# └────────┴──────────┴─────────┘

print(
    ctx
    .execute(
        f'''
        SELECT
            region,
            COUNT(*) AS n_orders,
            SUM(amount * quantity) AS revenue
        FROM read_parquet('{sql_path(parquet_path)}')
        GROUP BY region
        ORDER BY revenue DESC
        '''
    )
    .collect()
)

# =========================================================================================
# 3. read_json('path.ndjson')
# =========================================================================================
'''
read_json(...) reads an NDJSON / JSON-lines file directly from SQL.

Important:
Despite the SQL function name, current Polars SQL routes read_json(...) to
the NDJSON lazy reader internally. Therefore the file should look like this:
    {"product_id":101,"product":"Keyboard",...}
    {"product_id":102,"product":"Mouse",...}

A standard row-oriented JSON array like this will fail here:
    [
        {"product_id": 101, "product": "Keyboard", ...},
        {"product_id": 102, "product": "Mouse", ...}
    ]

For standard JSON arrays, use native pl.read_json(...) first,
then register the resulting DataFrame/LazyFrame in SQLContext.
'''

print(
    pl.sql(
        f'''
        SELECT product_id, product, category, price
        FROM read_json('{sql_path(ndjson_path)}')
        WHERE price >= 30
        ORDER BY price DESC
        '''
    )
    .collect()
)
# shape: (3, 4)
# ┌────────────┬──────────┬─────────────┬────────┐
# │ product_id ┆ product  ┆ category    ┆ price  │
# │ ---        ┆ ---      ┆ ---         ┆ ---    │
# │ i64        ┆ str      ┆ str         ┆ f64    │
# ╞════════════╪══════════╪═════════════╪════════╡
# │ 104        ┆ Desk     ┆ Furniture   ┆ 320.00 │
# │ 103        ┆ Monitor  ┆ Electronics ┆ 180.00 │
# │ 101        ┆ Keyboard ┆ Electronics ┆ 45.00  │
# └────────────┴──────────┴─────────────┴────────┘

print(
    ctx
    .execute(
        f'''
        SELECT product_id, product, category, price
        FROM read_json('{sql_path(ndjson_path)}')
        WHERE price >= 30
        ORDER BY price DESC
        '''
    )
    .collect()
)

# =========================================================================================
# 4. read_ipc('path.arrow')
# =========================================================================================
'''
read_ipc(...) reads an Arrow IPC/Feather-style file directly from SQL.

Native Polars code would usually start from pl.scan_ipc(...) when you want
the lazy version.
'''

print(
    pl.sql(
        f'''
        SELECT country, city, population
        FROM read_ipc('{sql_path(ipc_path)}')
        WHERE population >= 2000000
        ORDER BY population DESC
        '''
    )
    .collect()
)
# shape: (3, 3)
# ┌─────────┬─────────────┬────────────┐
# │ country ┆ city        ┆ population │
# │ ---     ┆ ---         ┆ ---        │
# │ str     ┆ str         ┆ i64        │
# ╞═════════╪═════════════╪════════════╡
# │ USA     ┆ New York    ┆ 8399000    │
# │ USA     ┆ Los Angeles ┆ 3997000    │
# │ USA     ┆ Chicago     ┆ 2705000    │
# └─────────┴─────────────┴────────────┘

print(
    ctx
    .execute(
        f'''
        SELECT country, city, population
        FROM read_ipc('{sql_path(ipc_path)}')
        WHERE population >= {2_000_000}
        ORDER BY population DESC
        '''
    )
    .collect()
)

# =========================================================================================
# 5. When SQL table functions are not the best fit
# =========================================================================================
'''
The SQL table functions are convenient for quick one-off file queries.

For other sources or more customized readers, prefer this pattern:
    1. Use the native Polars read/scan API.
    2. Register the resulting DataFrame/LazyFrame in SQLContext.
    3. Query the registered table with SQL.

This keeps advanced reader options in the native API, where they are easiest
to discover and type-check.

Example fallback below:
A standard JSON array is read with native pl.read_json(...), then queried
with SQL after registration.
'''

ctx_standard_json = pl.SQLContext(
    products_array=pl.read_json(standard_json_path).lazy(),
)

print(
    ctx_standard_json
    .execute(
        """
        SELECT
            category,
            AVG(price) AS avg_price
        FROM products_array
        GROUP BY category
        ORDER BY category
        """
    )
    .collect()
)
# shape: (2, 2)
# ┌─────────────┬───────────┐
# │ category    ┆ avg_price │
# │ ---         ┆ ---       │
# │ str         ┆ f64       │
# ╞═════════════╪═══════════╡
# │ Electronics ┆ 83.33     │
# │ Furniture   ┆ 320.00    │
# └─────────────┴───────────┘

# =========================================================================================
# 6. Practical path and source advice
# =========================================================================================
'''
Practical advice:

1. Use table functions for short, direct, one-off queries:
       SELECT * FROM read_csv('orders.csv') WHERE amount > 100

2. Use SQLContext registration when a file source is reused many times:
       ctx.register('orders', pl.scan_csv('orders.csv'))
       ctx.execute('SELECT * FROM orders WHERE amount > 100')

3. Use native Polars read/scan APIs when you need many parsing options:
       lf = pl.scan_csv(..., schema_overrides=..., try_parse_dates=True)
       ctx.register('orders', lf)

4. Prefer LazyFrame scan sources for large files when available:
       pl.scan_csv(...)
       pl.scan_parquet(...)
       pl.scan_ipc(...)
       pl.scan_ndjson(...)

5. If a SQL result scans a temporary file lazily, the file must still exist
   when you call .collect(). Do not delete temporary files before collecting.
'''
