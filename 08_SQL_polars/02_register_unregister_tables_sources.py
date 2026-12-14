'''
Polars SQL: registering tables and data sources with SQLContext.

1. Empty SQLContext + register one table: `ctx.register('orders', lf_orders)`
2. Register multiple tables by chaining `ctx.register(name1, table1).register(name2, table2)`
3. Register tables at SQLContext construction
    + pl.SQLContext(orders=df_orders)
    + pl.SQLContext(frames={"orders": df_orders})
4. register_many(): mapping and kwargs
    + ctx.register_many(orders=df_orders, customers=df_customers)
    + ctx.register_many({"orders": df_orders, "customers": df_customers})
5. `ctx.tables()` and `SHOW TABLES`
6. `eager=True`: only controls the returned Python type
7. Register LazyFrames that come from file scans
8. register_globals(): convenient, but use carefully
    + ctx.register_globals()
    + pl.SQLContext(register_globals=True)
9. `ctx.unregister()`: remove table names
10. Youse `SQLContext` as a Context-manager scope for temporary tables
11. Practical naming advice for SQL tables


Important mental model:
+ Frame-level `.sql(...)` gives one automatic table, usually named `self`.
+ `SQLContext` is the explicit way to query multiple named tables.
+ SQL table names are not file paths. A table name is just the identifier that
  the context maps to a DataFrame or LazyFrame.
'''

from pathlib import Path
from tempfile import TemporaryDirectory

import polars as pl
from polars import col as c
from polars.testing import assert_frame_equal

# Optional display settings for tutorial output.
pl.Config.set_tbl_rows(12)
pl.Config.set_tbl_cols(12)
pl.Config.set_tbl_width_chars(120)
pl.Config.set_float_precision(2)

# =========================================================================================
# 0. Setup Data
# =========================================================================================
'''
Use small self-contained tables.

The point of this file is not SQL syntax yet. The point is how DataFrames and
LazyFrames become named SQL tables.
'''

df_orders = pl.DataFrame(
    {
        "order_id": [1, 2, 3, 4, 5, 6],
        "customer_id": [101, 102, 101, 103, 102, 104],
        "region": ["East", "West", "East", "North", "West", "North"],
        "amount": [120.0, 80.0, 220.0, 150.0, 90.0, 310.0],
        "quantity": [2, 1, 3, 2, 1, 4],
    }
)

lf_orders = df_orders.lazy()

print(df_orders)
# shape: (6, 5)
# ┌──────────┬─────────────┬────────┬────────┬──────────┐
# │ order_id ┆ customer_id ┆ region ┆ amount ┆ quantity │
# │ ---      ┆ ---         ┆ ---    ┆ ---    ┆ ---      │
# │ i64      ┆ i64         ┆ str    ┆ f64    ┆ i64      │
# ╞══════════╪═════════════╪════════╪════════╪══════════╡
# │ 1        ┆ 101         ┆ East   ┆ 120.00 ┆ 2        │
# │ 2        ┆ 102         ┆ West   ┆ 80.00  ┆ 1        │
# │ 3        ┆ 101         ┆ East   ┆ 220.00 ┆ 3        │
# │ 4        ┆ 103         ┆ North  ┆ 150.00 ┆ 2        │
# │ 5        ┆ 102         ┆ West   ┆ 90.00  ┆ 1        │
# │ 6        ┆ 104         ┆ North  ┆ 310.00 ┆ 4        │
# └──────────┴─────────────┴────────┴────────┴──────────┘

##----------------------------------##

df_customers = pl.DataFrame(
    {
        "customer_id": [101, 102, 103, 104, 105],
        "customer": ["Alice", "Bob", "Diana", "Evan", "Frank"],
        "segment": ["Consumer", "Business", "Consumer", "Enterprise", "Business"],
    }
)

lf_customers = df_customers.lazy()

print(df_customers)
# shape: (5, 3)
# ┌─────────────┬──────────┬────────────┐
# │ customer_id ┆ customer ┆ segment    │
# │ ---         ┆ ---      ┆ ---        │
# │ i64         ┆ str      ┆ str        │
# ╞═════════════╪══════════╪════════════╡
# │ 101         ┆ Alice    ┆ Consumer   │
# │ 102         ┆ Bob      ┆ Business   │
# │ 103         ┆ Diana    ┆ Consumer   │
# │ 104         ┆ Evan     ┆ Enterprise │
# │ 105         ┆ Frank    ┆ Business   │
# └─────────────┴──────────┴────────────┘

##----------------------------------##

df_regions = pl.DataFrame(
    {
        "region": ["East", "West", "North", "South"],
        "manager": ["Mia", "Noah", "Olivia", "Liam"],
    }
)

print(df_regions)
# shape: (4, 2)
# ┌────────┬─────────┐
# │ region ┆ manager │
# │ ---    ┆ ---     │
# │ str    ┆ str     │
# ╞════════╪═════════╡
# │ East   ┆ Mia     │
# │ West   ┆ Noah    │
# │ North  ┆ Olivia  │
# │ South  ┆ Liam    │
# └────────┴─────────┘

# =========================================================================================
# 1. Empty SQLContext + register one table
# =========================================================================================
'''
Start with an empty SQLContext, then register one frame.

`register(name, frame)` associates a table name with a DataFrame or LazyFrame.
The method returns the context itself, so it can be chained.
'''

ctx = pl.SQLContext() # create an empty context
ctx.register("orders", lf_orders) # register new a table/frame into the context

print(ctx.tables())
# ['orders']

print(
    ctx
    .execute(
        '''
        SELECT order_id, customer_id, amount
        FROM orders
        WHERE amount >= 100
        ORDER BY amount DESC
        '''
    )
    .collect()
)
# shape: (4, 3)
# ┌──────────┬─────────────┬────────┐
# │ order_id ┆ customer_id ┆ amount │
# │ ---      ┆ ---         ┆ ---    │
# │ i64      ┆ i64         ┆ f64    │
# ╞══════════╪═════════════╪════════╡
# │ 6        ┆ 104         ┆ 310.00 │
# │ 3        ┆ 101         ┆ 220.00 │
# │ 4        ┆ 103         ┆ 150.00 │
# │ 1        ┆ 101         ┆ 120.00 │
# └──────────┴─────────────┴────────┘

# =========================================================================================
# 2. Register multiple tables by chaining
# =========================================================================================
'''
You can call `.register(...)` repeatedly when the table list is small.

This is often the clearest style when you want to emphasize each table name.
'''

ctx = (
    pl.SQLContext() # create empty context
    .register("orders", lf_orders) # register the first table
    .register("customers", lf_customers) # register the second one
)

print(ctx.tables())
# ['customers', 'orders']

print(
    ctx
    .execute(
        '''
        SELECT
            o.order_id,
            c.customer,
            c.segment,
            o.region,
            o.amount,
            o.quantity,
            o.amount * o.quantity AS revenue
        FROM orders AS o
        LEFT JOIN customers AS c
            ON o.customer_id = c.customer_id
        ORDER BY o.order_id
        '''
    )
    .collect()
)
# shape: (6, 7)
# ┌──────────┬──────────┬────────────┬────────┬────────┬──────────┬─────────┐
# │ order_id ┆ customer ┆ segment    ┆ region ┆ amount ┆ quantity ┆ revenue │
# │ ---      ┆ ---      ┆ ---        ┆ ---    ┆ ---    ┆ ---      ┆ ---     │
# │ i64      ┆ str      ┆ str        ┆ str    ┆ f64    ┆ i64      ┆ f64     │
# ╞══════════╪══════════╪════════════╪════════╪════════╪══════════╪═════════╡
# │ 1        ┆ Alice    ┆ Consumer   ┆ East   ┆ 120.00 ┆ 2        ┆ 240.00  │
# │ 2        ┆ Bob      ┆ Business   ┆ West   ┆ 80.00  ┆ 1        ┆ 80.00   │
# │ 3        ┆ Alice    ┆ Consumer   ┆ East   ┆ 220.00 ┆ 3        ┆ 660.00  │
# │ 4        ┆ Diana    ┆ Consumer   ┆ North  ┆ 150.00 ┆ 2        ┆ 300.00  │
# │ 5        ┆ Bob      ┆ Business   ┆ West   ┆ 90.00  ┆ 1        ┆ 90.00   │
# │ 6        ┆ Evan     ┆ Enterprise ┆ North  ┆ 310.00 ┆ 4        ┆ 1240.00 │
# └──────────┴──────────┴────────────┴────────┴────────┴──────────┴─────────┘

# =========================================================================================
# 3. Register tables at SQLContext construction
# =========================================================================================
'''
For reusable SQL examples, it is often clean to register the tables
directly in `SQLContext(...)`.

Option A: use keyword arguments.
The keyword becomes the SQL table name.
'''

ctx_kwargs = pl.SQLContext(
    orders=lf_orders,
    customers=lf_customers,
    regions=df_regions,
)

print(ctx_kwargs.tables())
# ['customers', 'orders', 'regions']

print(
    ctx_kwargs
    .execute(
        """
        SELECT
            o.order_id,
            c.customer,
            r.manager,
            o.region,
            o.amount
        FROM orders AS o
        LEFT JOIN customers AS c
            ON o.customer_id = c.customer_id
        LEFT JOIN regions AS r
            ON o.region = r.region
        ORDER BY o.order_id
        """
    )
    .collect()
)
# shape: (6, 5)
# ┌──────────┬──────────┬─────────┬────────┬────────┐
# │ order_id ┆ customer ┆ manager ┆ region ┆ amount │
# │ ---      ┆ ---      ┆ ---     ┆ ---    ┆ ---    │
# │ i64      ┆ str      ┆ str     ┆ str    ┆ f64    │
# ╞══════════╪══════════╪═════════╪════════╪════════╡
# │ 1        ┆ Alice    ┆ Mia     ┆ East   ┆ 120.00 │
# │ 2        ┆ Bob      ┆ Noah    ┆ West   ┆ 80.00  │
# │ 3        ┆ Alice    ┆ Mia     ┆ East   ┆ 220.00 │
# │ 4        ┆ Diana    ┆ Olivia  ┆ North  ┆ 150.00 │
# │ 5        ┆ Bob      ┆ Noah    ┆ West   ┆ 90.00  │
# │ 6        ┆ Evan     ┆ Olivia  ┆ North  ┆ 310.00 │
# └──────────┴──────────┴─────────┴────────┴────────┘

'''
Option B: use the `frames={...}` mapping.

This is useful when table names are dynamic or stored in a dictionary.
'''

source_tables = {
    "orders": lf_orders,
    "customers": lf_customers,
    "regions": df_regions,
}

ctx_mapping = pl.SQLContext(frames=source_tables)
print(ctx_mapping.tables())
# ['customers', 'orders', 'regions']

print(
    ctx_mapping
    .execute(
        """
        SELECT
            region,
            manager
        FROM regions
        ORDER BY region
        """
    )
    .collect()
)
# shape: (4, 2)
# ┌────────┬─────────┐
# │ region ┆ manager │
# │ ---    ┆ ---     │
# │ str    ┆ str     │
# ╞════════╪═════════╡
# │ East   ┆ Mia     │
# │ North  ┆ Olivia  │
# │ South  ┆ Liam    │
# │ West   ┆ Noah    │
# └────────┴─────────┘

# =========================================================================================
# 4. register_many(): mapping and kwargs
# =========================================================================================
'''
`register_many(...)` is a convenient way
to add several tables after the context already exists.

It accepts:
+ a mapping: {"name": frame, ...}
+ keyword arguments: name=frame
'''

ctx_many = pl.SQLContext()

ctx_many.register_many( # add the first 2 tables
    {
        "orders": lf_orders,
        "customers": lf_customers,
    }
)
print(ctx_many.tables())
# ['customers', 'orders']

ctx_many.register_many(regions=df_regions) # add the third tables
print(ctx_many.tables())
# ['customers', 'orders', 'regions']
'''Even though df_regions is eager, the ctx still remains lazy due to the previous registered lazy tables'''

print(
    ctx_many
    .execute(
        """
        SELECT
            r.region,
            r.manager,
            COUNT(o.order_id) AS n_orders,
            SUM(o.amount) AS total_amount
        FROM regions AS r
        LEFT JOIN orders AS o
            ON r.region = o.region
        GROUP BY r.region, r.manager
        ORDER BY r.region
        """
    )
    .collect()
)
# shape: (4, 4)
# ┌────────┬─────────┬──────────┬──────────────┐
# │ region ┆ manager ┆ n_orders ┆ total_amount │
# │ ---    ┆ ---     ┆ ---      ┆ ---          │
# │ str    ┆ str     ┆ u32      ┆ f64          │
# ╞════════╪═════════╪══════════╪══════════════╡
# │ East   ┆ Mia     ┆ 2        ┆ 340.00       │
# │ North  ┆ Olivia  ┆ 2        ┆ 460.00       │
# │ South  ┆ Liam    ┆ 0        ┆ 0.00         │
# │ West   ┆ Noah    ┆ 2        ┆ 170.00       │
# └────────┴─────────┴──────────┴──────────────┘

# =========================================================================================
# 5. `ctx.tables()` and `SHOW TABLES`
# =========================================================================================
'''
`ctx.tables()` returns a Python list of registered table names.

`SHOW TABLES` returns the same information as a SQL result frame.
Use whichever form is more convenient for your workflow.
'''

ctx_many = pl.SQLContext(orders=lf_orders, customers=lf_customers, regions=df_regions)

print(ctx_many.tables())
# ['customers', 'orders', 'regions']

print(
    ctx_many
    .execute('SHOW TABLES') # return as a SQL result frame
    .collect()
)
# <class 'polars.lazyframe.frame.LazyFrame'>
# shape: (3, 1)
# ┌───────────┐
# │ name      │
# │ ---       │
# │ str       │
# ╞═══════════╡
# │ customers │
# │ orders    │
# │ regions   │
# └───────────┘

# Ask `execute(...)` to collect immediately with `eager=True`
print(
    ctx_many
    .execute('SHOW TABLES', eager=True) # collect immediately
)
# shape: (3, 1)
# ┌───────────┐
# │ name      │
# │ ---       │
# │ str       │
# ╞═══════════╡
# │ customers │
# │ orders    │
# │ regions   │
# └───────────┘

# =========================================================================================
# 6. `eager=True`: only controls the returned Python type
# =========================================================================================
'''
By default, SQLContext returns a LazyFrame from `execute(...)`.

If you create the context with `eager=True`,
or call `execute(..., eager=True)`, Polars returns a DataFrame instead.

Important:
The SQL query itself is still planned through the lazy engine; eager=True only
controls whether the result is collected before being returned to Python.
'''

ctx_lazy_default = pl.SQLContext(orders=lf_orders)
result_lazy = ctx_lazy_default.execute("SELECT * FROM orders WHERE amount > 100")
print(type(result_lazy)) # Lazy
print(result_lazy.collect())

ctx_eager_default = pl.SQLContext(orders=lf_orders, eager=True)
result_eager = ctx_eager_default.execute("SELECT * FROM orders WHERE amount > 100")
print(type(result_eager)) # Eager
print(result_eager)

# Per-query eager=True overrides the context default.
result_eager_once = ctx_lazy_default.execute(
    "SELECT * FROM orders WHERE amount > 100",
    eager=True,
)
print(type(result_eager_once))
print(result_eager_once)

# =========================================================================================
# 7. Register LazyFrames that come from file scans
# =========================================================================================
'''
A SQL table can be backed by a LazyFrame from `pl.scan_csv(...)`, `pl.scan_parquet(...)`,
or another scan source.

This is usually better than reading the full file eagerly first, because the SQL
query can still benefit from lazy optimization such as projection/filter pushdown
when the source supports it.

This section writes tiny temporary CSV files only to make the example completely
self-contained. In a real project, the paths would point to your actual data files.
'''

with TemporaryDirectory() as tmp_dir:
    # Create temporatory directory and save frames as '.csv' there
    tmp_path = Path(tmp_dir)
    orders_path = tmp_path / "orders.csv"
    customers_path = tmp_path / "customers.csv"

    df_orders.write_csv(orders_path)
    df_customers.write_csv(customers_path)

    # Scan both files into 2 lazy frames
    lf_orders_from_file = pl.scan_csv(orders_path)
    lf_customers_from_file = pl.scan_csv(customers_path)

    # register 2 lazy frames to a context
    ctx_files = pl.SQLContext(
        orders_file=lf_orders_from_file,
        customers_file=lf_customers_from_file,
    )

    print(ctx_files.tables())

    print(
        ctx_files.execute(
            """
            SELECT
                c.segment,
                COUNT(o.order_id) AS n_orders,
                SUM(o.amount * o.quantity) AS total_revenue
            FROM orders_file AS o
            LEFT JOIN customers_file AS c
                ON o.customer_id = c.customer_id
            GROUP BY c.segment
            ORDER BY total_revenue DESC
            """
        ).collect()
    )

'''
Important lifetime note:
If the registered table is a LazyFrame that scans a file, the file must still
exist when the SQL result is collected. The file is not necessarily read at
registration time.
'''

# =========================================================================================
# 8. register_globals(): convenient, but use carefully
# =========================================================================================
'''
`register_globals=True` automatically registers compatible frame objects from the
global namespace using their Python variable names as SQL table names.

This is convenient in notebooks and quick experiments.

In scripts and teaching files, explicit registration is usually clearer because
it avoids accidentally registering unrelated DataFrames/LazyFrames.
'''

# These two variables intentionally have names that we will query as SQL tables.
df_global_demo = pl.DataFrame(
    {
        "a": [1, 2, 3],
        "label": ["x", "y", "z"],
    }
)

lf_global_demo = pl.LazyFrame(
    {
        "a": [2, 3, 4],
        "value": [20, 30, 40],
    }
)

ctx_globals = pl.SQLContext(register_globals=True) # collect all available frames in the environment

# The context may contain other global frames too, so print only the two names
# this example cares about.
global_names = ctx_globals.tables()
print([name for name in ["df_global_demo", "lf_global_demo"] if name in global_names])

print(global_names)
#  ['df_customers', 'df_global_demo', 'df_orders', 'df_regions', 'lf_customers', 'lf_global_demo', 'lf_orders']

print(
    ctx_globals
    .execute(
        """
        SELECT
            g1.a,
            g1.label,
            g2.value
        FROM df_global_demo AS g1
        LEFT JOIN lf_global_demo AS g2
            ON g1.a = g2.a
        ORDER BY g1.a
        """
    )
    .collect()
)
# shape: (3, 3)
# ┌─────┬───────┬───────┐
# │ a   ┆ label ┆ value │
# │ --- ┆ ---   ┆ ---   │
# │ i64 ┆ str   ┆ i64   │
# ╞═════╪═══════╪═══════╡
# │ 1   ┆ x     ┆ null  │
# │ 2   ┆ y     ┆ 20    │
# │ 3   ┆ z     ┆ 30    │
# └─────┴───────┴───────┘

#--------------------------------------#

# You can also call register_globals() on an existing context.
ctx_register_later = pl.SQLContext()
ctx_register_later.register_globals()
print([name for name in ["df_global_demo", "lf_global_demo"] if name in ctx_register_later.tables()])

# =========================================================================================
# 9. `ctx.unregister()`: remove table names
# =========================================================================================
'''
Use `unregister(...)` when a table name should no longer be available.

It accepts either:
+ one table name as a string
+ several names as a list/collection
'''

ctx_remove = pl.SQLContext(
    orders=lf_orders,
    customers=lf_customers,
    regions=df_regions,
)

print(ctx_remove.tables())
# ['customers', 'orders', 'regions']

ctx_remove.unregister("regions")
print(ctx_remove.tables())
# ['customers', 'orders']

ctx_remove.unregister(["orders", "customers"])
print(ctx_remove.tables())
# []

# =========================================================================================
# 10. Youse `SQLContext` as a Context-manager scope for temporary tables
# =========================================================================================
'''
`SQLContext` can be used as a context manager.

Tables registered inside the `with` scope are automatically unregistered when the
scope exits. Tables registered when the context was constructed persist.
'''

ctx_scope = pl.SQLContext(base_orders=lf_orders)
print(ctx_scope.tables())
# ['base_orders']

with ctx_scope:
    ctx_scope.register_many( # tables registered here will be discarded outside the `with`
        temp_customers=lf_customers,
        temp_regions=df_regions,
    )
    print(ctx_scope.tables())
    # ['base_orders', 'temp_customers', 'temp_regions']

    print(
        ctx_scope
        .execute(
            """
            SELECT
                o.order_id,
                c.customer,
                r.manager
            FROM base_orders AS o
            LEFT JOIN temp_customers AS c
                ON o.customer_id = c.customer_id
            LEFT JOIN temp_regions AS r
                ON o.region = r.region
            ORDER BY o.order_id
            """
        )
        .collect()
    )

# The temporary tables registered inside the with-block are gone.
print(ctx_scope.tables())
# ['base_orders']

# =========================================================================================
# 11. Practical naming advice for SQL tables
# =========================================================================================
'''
Practical advice:

1. Prefer simple SQL table names:
       orders, customers, sales_2024, product_master

2. Avoid spaces, dots, punctuation, and mixed-case names when possible.
   They are legal only with proper SQL identifier quoting, which makes examples
   noisier. Identifier quoting is covered later in the SELECT/alias file.

3. Register LazyFrames for large files:
       ctx.register("orders", pl.scan_csv("orders.csv"))

4. Keep SQLContext setup near the query when writing teaching code. It should be
   obvious where each SQL table name came from.

5. Use `ctx.tables()` or `SHOW TABLES` before debugging a query that says a table
   was not found.
'''
