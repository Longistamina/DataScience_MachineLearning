# FILE VERSION: 04_select_from_alias_identifiers_v1
'''
Polars SQL: SELECT, FROM, aliases, and identifiers.

1. SELECT * FROM self
2. SELECT explicit columns and order
3. AS column aliases
4. SELECT expressions
5. Quoted identifiers like "employee name"
6. Single quotes are string literals like 'employee name'
7. Table aliases like `FROM self AS e` or `FROM order as o`
8. Custom frame-level `table_name=`
9. SQLContext registered table names
10. Reserved-like column names
11. What not to do
'''

import datetime as dt

import polars as pl
from polars import col as c

# Optional display settings for tutorial output.
pl.Config.set_tbl_rows(12)
pl.Config.set_tbl_cols(12)
pl.Config.set_tbl_width_chars(120)
pl.Config.set_float_precision(2)

# =========================================================================================
# 0. Setup Data
# =========================================================================================

lf_emp = pl.LazyFrame(
    {
        "employee_id": [1, 2, 3, 4, 5, 6],
        "employee name": ["Ada", "Bob", "Charlie", "Dana", "Evan", "Fay"],
        "dept": ["IT", "HR", "IT", "Finance", "IT", "Finance"],
        "salary.usd": [120_000.0, 90_000.0, 110_000.0, 130_000.0, 105_000.0, 115_000.0],
        "bonus usd": [10_000.0, 5_000.0, 7_500.0, 12_000.0, 6_000.0, 8_000.0],
        "2024 score": [93.0, 88.0, 96.5, 92.0, 89.5, 91.0],
        "is_manager": [True, False, False, True, False, True],
        "hire date": [
            dt.date(2020, 1, 15),
            dt.date(2021, 6, 1),
            dt.date(2019, 9, 20),
            dt.date(2018, 3, 10),
            dt.date(2022, 7, 8),
            dt.date(2017, 11, 30),
        ],
    }
).with_columns(c.dept.cast(pl.Categorical))

print(lf_emp.collect())
# shape: (6, 8)
# ┌─────────────┬───────────────┬─────────┬────────────┬───────────┬────────────┬────────────┬────────────┐
# │ employee_id ┆ employee name ┆ dept    ┆ salary.usd ┆ bonus usd ┆ 2024 score ┆ is_manager ┆ hire date  │
# │ ---         ┆ ---           ┆ ---     ┆ ---        ┆ ---       ┆ ---        ┆ ---        ┆ ---        │
# │ i64         ┆ str           ┆ cat     ┆ f64        ┆ f64       ┆ f64        ┆ bool       ┆ date       │
# ╞═════════════╪═══════════════╪═════════╪════════════╪═══════════╪════════════╪════════════╪════════════╡
# │ 1           ┆ Ada           ┆ IT      ┆ 120000.00  ┆ 10000.00  ┆ 93.00      ┆ true       ┆ 2020-01-15 │
# │ 2           ┆ Bob           ┆ HR      ┆ 90000.00   ┆ 5000.00   ┆ 88.00      ┆ false      ┆ 2021-06-01 │
# │ 3           ┆ Charlie       ┆ IT      ┆ 110000.00  ┆ 7500.00   ┆ 96.50      ┆ false      ┆ 2019-09-20 │
# │ 4           ┆ Dana          ┆ Finance ┆ 130000.00  ┆ 12000.00  ┆ 92.00      ┆ true       ┆ 2018-03-10 │
# │ 5           ┆ Evan          ┆ IT      ┆ 105000.00  ┆ 6000.00   ┆ 89.50      ┆ false      ┆ 2022-07-08 │
# │ 6           ┆ Fay           ┆ Finance ┆ 115000.00  ┆ 8000.00   ┆ 91.00      ┆ true       ┆ 2017-11-30 │
# └─────────────┴───────────────┴─────────┴────────────┴───────────┴────────────┴────────────┴────────────┘

# =========================================================================================
# 1. SELECT * FROM self
# =========================================================================================
'''
SELECT * returns every column from the table.

Because this is a LazyFrame-level query, the calling frame is available in SQL
as the special table name self.

Native Polars equivalent:
    lf_emp.select(pl.all())
'''

print(
    lf_emp
    .sql('SELECT * FROM self')
    .collect()
)
# shape: (6, 8)
# ┌─────────────┬───────────────┬─────────┬────────────┬───────────┬────────────┬────────────┬────────────┐
# │ employee_id ┆ employee name ┆ dept    ┆ salary.usd ┆ bonus usd ┆ 2024 score ┆ is_manager ┆ hire date  │
# │ ---         ┆ ---           ┆ ---     ┆ ---        ┆ ---       ┆ ---        ┆ ---        ┆ ---        │
# │ i64         ┆ str           ┆ cat     ┆ f64        ┆ f64       ┆ f64        ┆ bool       ┆ date       │
# ╞═════════════╪═══════════════╪═════════╪════════════╪═══════════╪════════════╪════════════╪════════════╡
# │ 1           ┆ Ada           ┆ IT      ┆ 120000.00  ┆ 10000.00  ┆ 93.00      ┆ true       ┆ 2020-01-15 │
# │ 2           ┆ Bob           ┆ HR      ┆ 90000.00   ┆ 5000.00   ┆ 88.00      ┆ false      ┆ 2021-06-01 │
# │ 3           ┆ Charlie       ┆ IT      ┆ 110000.00  ┆ 7500.00   ┆ 96.50      ┆ false      ┆ 2019-09-20 │
# │ 4           ┆ Dana          ┆ Finance ┆ 130000.00  ┆ 12000.00  ┆ 92.00      ┆ true       ┆ 2018-03-10 │
# │ 5           ┆ Evan          ┆ IT      ┆ 105000.00  ┆ 6000.00   ┆ 89.50      ┆ false      ┆ 2022-07-08 │
# │ 6           ┆ Fay           ┆ Finance ┆ 115000.00  ┆ 8000.00   ┆ 91.00      ┆ true       ┆ 2017-11-30 │
# └─────────────┴───────────────┴─────────┴────────────┴───────────┴────────────┴────────────┴────────────┘

# =========================================================================================
# 2. SELECT explicit columns and order
# =========================================================================================
'''
SELECT controls the output columns and their order.

Here, the output keeps only three columns and reorders them.

The column "employee name" has a space, so it is double-quoted in SQL.
'''

print(
    lf_emp
    .sql(
        """
        SELECT "employee name", dept, employee_id
        FROM self
        """
    )
    .collect()
)
# shape: (6, 3)
# ┌───────────────┬─────────┬─────────────┐
# │ employee name ┆ dept    ┆ employee_id │
# │ ---           ┆ ---     ┆ ---         │
# │ str           ┆ cat     ┆ i64         │
# ╞═══════════════╪═════════╪═════════════╡
# │ Ada           ┆ IT      ┆ 1           │
# │ Bob           ┆ HR      ┆ 2           │
# │ Charlie       ┆ IT      ┆ 3           │
# │ Dana          ┆ Finance ┆ 4           │
# │ Evan          ┆ IT      ┆ 5           │
# │ Fay           ┆ Finance ┆ 6           │
# └───────────────┴─────────┴─────────────┘

# =========================================================================================
# 3. AS column aliases
# =========================================================================================
'''
Use AS to rename output columns.

This is similar to using .alias(...) in native Polars expressions.

Note:
+ The original DataFrame/LazyFrame is not mutated.
+ Aliases only affect the query result.
'''

print(
    lf_emp
    .sql(
        """
        SELECT
            employee_id AS id,
            "employee name" AS name,
            dept AS department,
            "salary.usd" AS salary
        FROM self
        """
    )
    .collect()
)
# shape: (6, 4)
# ┌─────┬─────────┬────────────┬───────────┐
# │ id  ┆ name    ┆ department ┆ salary    │
# │ --- ┆ ---     ┆ ---        ┆ ---       │
# │ i64 ┆ str     ┆ cat        ┆ f64       │
# ╞═════╪═════════╪════════════╪═══════════╡
# │ 1   ┆ Ada     ┆ IT         ┆ 120000.00 │
# │ 2   ┆ Bob     ┆ HR         ┆ 90000.00  │
# │ 3   ┆ Charlie ┆ IT         ┆ 110000.00 │
# │ 4   ┆ Dana    ┆ Finance    ┆ 130000.00 │
# │ 5   ┆ Evan    ┆ IT         ┆ 105000.00 │
# │ 6   ┆ Fay     ┆ Finance    ┆ 115000.00 │
# └─────┴─────────┴────────────┴───────────┘

# =========================================================================================
# 4. SELECT expressions
# =========================================================================================
'''
SELECT can compute derived columns.

The expression below adds salary and bonus to create total compensation.
The output column name comes from AS total_compensation.

Native Polars equivalent:
    (c("salary.usd") + c("bonus usd")).alias("total_compensation")
'''

print(
    lf_emp
    .sql(
        """
        SELECT
            employee_id,
            "employee name" AS name,
            "salary.usd" + "bonus usd" AS total_compensation,
            "2024 score" AS score_2024
        FROM self
        """
    )
    .collect()
)
# shape: (6, 4)
# ┌─────────────┬─────────┬────────────────────┬────────────┐
# │ employee_id ┆ name    ┆ total_compensation ┆ score_2024 │
# │ ---         ┆ ---     ┆ ---                ┆ ---        │
# │ i64         ┆ str     ┆ f64                ┆ f64        │
# ╞═════════════╪═════════╪════════════════════╪════════════╡
# │ 1           ┆ Ada     ┆ 130000.00          ┆ 93.00      │
# │ 2           ┆ Bob     ┆ 95000.00           ┆ 88.00      │
# │ 3           ┆ Charlie ┆ 117500.00          ┆ 96.50      │
# │ 4           ┆ Dana    ┆ 142000.00          ┆ 92.00      │
# │ 5           ┆ Evan    ┆ 111000.00          ┆ 89.50      │
# │ 6           ┆ Fay     ┆ 123000.00          ┆ 91.00      │
# └─────────────┴─────────┴────────────────────┴────────────┘

# =========================================================================================
# 5. Quoted identifiers like "employee name"
# =========================================================================================
'''
Use double quotes for identifiers that are not simple names.

Common cases:
+ spaces:        "employee name"
+ dots:          "salary.usd"
+ leading digit: "2024 score"
+ reserved-like names: "select", "from", "group", etc.

Do NOT use single quotes for column names. Single quotes create string literals.
'''

print(
    lf_emp
    .sql(
        """
        SELECT
            "employee name" AS name,
            "salary.usd" AS salary,
            "bonus usd" AS bonus,
            "2024 score" AS score_2024,
            "hire date" AS hire_date
        FROM self
        """
    )
    .collect()
)
# shape: (6, 5)
# ┌─────────┬───────────┬──────────┬────────────┬────────────┐
# │ name    ┆ salary    ┆ bonus    ┆ score_2024 ┆ hire_date  │
# │ ---     ┆ ---       ┆ ---      ┆ ---        ┆ ---        │
# │ str     ┆ f64       ┆ f64      ┆ f64        ┆ date       │
# ╞═════════╪═══════════╪══════════╪════════════╪════════════╡
# │ Ada     ┆ 120000.00 ┆ 10000.00 ┆ 93.00      ┆ 2020-01-15 │
# │ Bob     ┆ 90000.00  ┆ 5000.00  ┆ 88.00      ┆ 2021-06-01 │
# │ Charlie ┆ 110000.00 ┆ 7500.00  ┆ 96.50      ┆ 2019-09-20 │
# │ Dana    ┆ 130000.00 ┆ 12000.00 ┆ 92.00      ┆ 2018-03-10 │
# │ Evan    ┆ 105000.00 ┆ 6000.00  ┆ 89.50      ┆ 2022-07-08 │
# │ Fay     ┆ 115000.00 ┆ 8000.00  ┆ 91.00      ┆ 2017-11-30 │
# └─────────┴───────────┴──────────┴────────────┴────────────┘

# =========================================================================================
# 6. Single quotes are string literals
# =========================================================================================
'''
This example shows the difference between:

    'employee name'    a string literal
    "employee name"    the actual column named employee name

This is a common source of confusion when moving from native DataFrame syntax
to SQL syntax.
'''

print(
    lf_emp
    .sql(
        """
        SELECT
            'employee name' AS literal_text,
            "employee name" AS actual_column
        FROM self
        """
    )
    .collect()
)
# shape: (6, 2)
# ┌───────────────┬───────────────┐
# │ literal_text  ┆ actual_column │
# │ ---           ┆ ---           │
# │ str           ┆ str           │
# ╞═══════════════╪═══════════════╡
# │ employee name ┆ Ada           │
# │ employee name ┆ Bob           │
# │ employee name ┆ Charlie       │
# │ employee name ┆ Dana          │
# │ employee name ┆ Evan          │
# │ employee name ┆ Fay           │
# └───────────────┴───────────────┘

# =========================================================================================
# 7. Table aliases like `FROM self AS e` or `FROM order as o`
# =========================================================================================
'''
A table alias gives the table a short temporary name inside the query.

This is especially useful later for joins and subqueries, but it is also valid
for a single table.

Here:
    FROM self AS e

means:
    e is a short name for self inside this query.

Then columns can be qualified with the alias:
    e.employee_id
    e.dept
    e."employee name"
'''

print(
    lf_emp
    .sql(
        """
        SELECT
            e.employee_id,
            e."employee name" AS name,
            e.dept,
            e.is_manager
        FROM self AS e
        """
    )
    .collect()
)
# shape: (6, 4)
# ┌─────────────┬─────────┬─────────┬────────────┐
# │ employee_id ┆ name    ┆ dept    ┆ is_manager │
# │ ---         ┆ ---     ┆ ---     ┆ ---        │
# │ i64         ┆ str     ┆ cat     ┆ bool       │
# ╞═════════════╪═════════╪═════════╪════════════╡
# │ 1           ┆ Ada     ┆ IT      ┆ true       │
# │ 2           ┆ Bob     ┆ HR      ┆ false      │
# │ 3           ┆ Charlie ┆ IT      ┆ false      │
# │ 4           ┆ Dana    ┆ Finance ┆ true       │
# │ 5           ┆ Evan    ┆ IT      ┆ false      │
# │ 6           ┆ Fay     ┆ Finance ┆ true       │
# └─────────────┴─────────┴─────────┴────────────┘

# =========================================================================================
# 8. Custom frame-level `table_name=`
# =========================================================================================
'''
Frame-level .sql(...) uses self by default, but you can choose another table
name with table_name=... .

This can make examples more readable when self feels too abstract.
'''

print(
    lf_emp
    .sql(
        table_name="employees",
        query="""
        SELECT
            employee_id,
            "employee name" AS name,
            dept
        FROM employees
        """,
    )
    .collect()
)
# shape: (6, 3)
# ┌─────────────┬─────────┬─────────┐
# │ employee_id ┆ name    ┆ dept    │
# │ ---         ┆ ---     ┆ ---     │
# │ i64         ┆ str     ┆ cat     │
# ╞═════════════╪═════════╪═════════╡
# │ 1           ┆ Ada     ┆ IT      │
# │ 2           ┆ Bob     ┆ HR      │
# │ 3           ┆ Charlie ┆ IT      │
# │ 4           ┆ Dana    ┆ Finance │
# │ 5           ┆ Evan    ┆ IT      │
# │ 6           ┆ Fay     ┆ Finance │
# └─────────────┴─────────┴─────────┘

# =========================================================================================
# 9. SQLContext registered table names
# =========================================================================================
'''
SQLContext is useful when you want explicit table names and/or multiple tables.

This file is still about SELECT/FROM, not joins, so we query only one registered
table here. The join examples belong in the later joins file.
'''

ctx = pl.SQLContext(employees=lf_emp)

print(
    ctx
    .execute(
        """
        SELECT
            employees.employee_id,
            employees.dept,
            employees."salary.usd" AS salary
        FROM employees
        """
    )
    .collect()
)

# =========================================================================================
# 10. Reserved-like column names
# =========================================================================================
'''
Some column names are awkward because they look like SQL keywords.

The safest pattern is to quote them with double quotes.

Native Polars has no problem with these names as long as you use pl.col("...").
'''

lf_keyword = pl.LazyFrame(
    {
        "select": ["a", "b", "c"],
        "from": [10, 20, 30],
        "normal_col": [True, False, True],
    }
)

print(
    lf_keyword
    .sql(
        '''
        SELECT
            "select" AS selected_value,
            "from" AS from_value,
            normal_col
        FROM self
        '''
    )
    .collect()
)
# Here, use "select" so that it will parse as column name, not as verb
# shape: (3, 3)
# ┌────────────────┬────────────┬────────────┐
# │ selected_value ┆ from_value ┆ normal_col │
# │ ---            ┆ ---        ┆ ---        │
# │ str            ┆ i64        ┆ bool       │
# ╞════════════════╪════════════╪════════════╡
# │ a              ┆ 10         ┆ true       │
# │ b              ┆ 20         ┆ false      │
# │ c              ┆ 30         ┆ true       │
# └────────────────┴────────────┴────────────┘

# =========================================================================================
# 11. What not to do
# =========================================================================================
'''
The following examples are shown as strings only.
They are intentionally not executed.

1. Single quotes do NOT select a column:

    SELECT 'dept' FROM self

This returns the literal string 'dept' for every row. Use this instead:

    SELECT dept FROM self

2. Messy column names need double quotes:

    SELECT employee name FROM self

This is invalid or ambiguous SQL. Use this instead:

    SELECT "employee name" FROM self

3. A dot inside a column name must be quoted:

    SELECT salary.usd FROM self

This may be interpreted like table_or_alias.column. Use this instead:

    SELECT "salary.usd" FROM self

4. Prefer double quotes for SQL identifiers, not Python-style quotes/backticks.
   Single quotes are for string values.
'''

bad_examples = [
    "SELECT 'dept' FROM self",
    "SELECT employee name FROM self",
    "SELECT salary.usd FROM self",
]

print("Examples intentionally not executed:")
for query in bad_examples:
    print(query)
