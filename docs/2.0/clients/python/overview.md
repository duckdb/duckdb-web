---
github_repository: https://github.com/duckdb/duckdb-python
layout: docu
redirect_from:
- /docs/api/python
- /docs/api/python/overview
- /docs/clients/python/overview
- /docs/stable/clients/python/overview
- /docs/current/clients/python/overview
- /docs/lts/clients/python/overview
- /docs/preview/clients/python/overview
title: Python API
---

> Installation To use the DuckDB Python client, visit the [Python installation page]({% link docs/2.0/installation.html %}?environment=python).
>
> The latest stable version of the DuckDB Python client is {{ site.latest_duckdb_version }}.

## Installation

The DuckDB Python API can be installed using [pip](https://pip.pypa.io): `pip install duckdb`. Please see the [installation page]({% link docs/2.0/installation.html %}?environment=python) for details. It is also possible to install DuckDB using [conda](https://docs.conda.io): `conda install python-duckdb -c conda-forge`.

**Python version:**
DuckDB requires Python 3.11 or newer. Free-threaded builds of CPython are not supported.

If you are upgrading from DuckDB 1.x, see [Migrating Python Code to DuckDB 2.0]({% link docs/2.0/clients/python/migration.md %}).

## Basic API Usage

The most straight-forward manner of running SQL queries using DuckDB is using the `duckdb.sql` command.

```python
import duckdb

duckdb.sql("SELECT 42").show()
```

This runs the query on an **in-memory database** that is stored globally inside the Python module. The first call that needs this database creates it.

`duckdb.sql()` returns a **relation**: an object you can query further or convert to Python data. A query that only reads data runs when you fetch or display its result. Reading it again runs the query again. Use `duckdb.execute()` for statements such as `CREATE TABLE` and `INSERT`. See [Lazy Evaluation]({% link docs/2.0/clients/python/relational_api.md %}#lazy-evaluation) for details.

Relations can be referenced in subsequent queries by storing them inside variables, and using them as tables. This way queries can be constructed incrementally.

```python
import duckdb

r1 = duckdb.sql("SELECT 42 AS i")
duckdb.sql("SELECT i * 2 AS k FROM r1").show()
```

## Parts of the Python Client

<!-- ref: duckdb/duckdb-web#7527 -->
A [connection]({% link docs/2.0/clients/python/connection.md %}) runs SQL in two ways. Both are also functions of the `duckdb` module, which use the [default connection]({% link docs/2.0/clients/python/connection.md %}#default-connection):

* `execute()` runs a statement as the [DB API]({% link docs/2.0/clients/python/dbapi.md %}) specifies: it returns the connection, and you fetch the result from the connection.
* `sql()` returns a [relation]({% link docs/2.0/clients/python/relational_api.md %}). Methods of a relation, such as `filter`, `select`, and `aggregate`, build a query one step at a time. They take SQL text or [expressions]({% link docs/2.0/clients/python/expression.md %}): Python objects that build the same SQL.

The other parts of the client are:

* [User-defined functions]({% link docs/2.0/clients/python/function.md %}): `create_function()` registers a Python function as a scalar SQL function on a connection, so SQL that runs on that connection can call it.
* [Types]({% link docs/2.0/clients/python/types.md %}): a `DuckDBPyType` describes a SQL type. Relations report their column types as `DuckDBPyType` objects, and the parameter and return types of user-defined functions, casts, and the `dtype` argument of `read_csv` accept them.
* [Spark API]({% link docs/2.0/clients/python/spark_api.md %}): an experimental API that implements the PySpark API on top of the Relational API. It receives bug fixes only.

## Data Input

DuckDB can ingest data from a wide variety of formats – both on-disk and in-memory. See the [data ingestion page]({% link docs/2.0/clients/python/data_ingestion.md %}) for more information.

```python
import duckdb

duckdb.read_csv("example.csv")                # read a CSV file into a Relation
duckdb.read_parquet("example.parquet")        # read a Parquet file into a Relation
duckdb.read_json("example.json")              # read a JSON file into a Relation

duckdb.sql("SELECT * FROM 'example.csv'")     # directly query a CSV file
duckdb.sql("SELECT * FROM 'example.parquet'") # directly query a Parquet file
duckdb.sql("SELECT * FROM 'example.json'")    # directly query a JSON file
```

### DataFrames

DuckDB can directly query Pandas DataFrames, Polars DataFrames, and Arrow tables.
Note that these are read-only, i.e., editing these tables via [`INSERT`]({% link docs/2.0/sql/statements/insert.md %}) or [`UPDATE` statements]({% link docs/2.0/sql/statements/update.md %}) is not possible.

#### Pandas

To directly query a Pandas DataFrame, run:

```python
import duckdb
import pandas as pd

pandas_df = pd.DataFrame({"a": [42]})
duckdb.sql("SELECT * FROM pandas_df")
```

```text
┌───────┐
│   a   │
│ int64 │
├───────┤
│    42 │
└───────┘
```

#### Polars

To directly query a Polars DataFrame, run:

```python
import duckdb
import polars as pl

polars_df = pl.DataFrame({"a": [42]})
duckdb.sql("SELECT * FROM polars_df")
```

```text
┌───────┐
│   a   │
│ int64 │
├───────┤
│    42 │
└───────┘
```

#### PyArrow

To directly query a PyArrow table, run:

```python
import duckdb
import pyarrow as pa

arrow_table = pa.Table.from_pydict({"a": [42]})
duckdb.sql("SELECT * FROM arrow_table")
```

```text
┌───────┐
│   a   │
│ int64 │
├───────┤
│    42 │
└───────┘
```

## Result Conversion

DuckDB supports converting query results efficiently to a variety of formats. See the [result conversion page]({% link docs/2.0/clients/python/conversion.md %}) for more information.

```python
import duckdb

duckdb.sql("SELECT 42").fetchall()        # Python objects
duckdb.sql("SELECT 42").df()              # Pandas DataFrame
duckdb.sql("SELECT 42").pl()              # Polars DataFrame
duckdb.sql("SELECT 42").to_arrow_table()  # Arrow Table
duckdb.sql("SELECT 42").to_arrow_reader() # Arrow RecordBatchReader
duckdb.sql("SELECT 42").fetchnumpy()      # NumPy Arrays
```

## Writing Data to Disk

DuckDB supports writing Relation objects directly to disk in a variety of formats. The [`COPY` statement]({% link docs/2.0/sql/statements/copy.md %}) can be used to write data to disk using SQL as an alternative.

```python
import duckdb

duckdb.sql("SELECT 42").write_parquet("out.parquet")  # Write to a Parquet file
duckdb.sql("SELECT 42").write_csv("out.csv")          # Write to a CSV file
duckdb.execute("COPY (SELECT 42) TO 'out.parquet'")   # Copy to a Parquet file
```

## Connections

Applications can open a new DuckDB connection via the `duckdb.connect()` method, to an in-memory database or to a database file. See [Connections]({% link docs/2.0/clients/python/connection.md %}) for the arguments, the default connection, configuration, and using connections from several threads.

## Loading and Installing Extensions

The `install_extension()` and `load_extension()` methods install and load an [extension]({% link docs/2.0/extensions/overview.md %}), as the `INSTALL` and `LOAD` statements do. Many core extensions are [installed and loaded automatically]({% link docs/2.0/extensions/overview.md %}#autoloading-extensions) when a query uses them.

### Community Extensions

To load [community extensions]({% link community_extensions/index.md %}), use the `repository="community"` argument with the `install_extension` method.

For example, install and load the `h3` community extension as follows:

```python
import duckdb

con = duckdb.connect()
con.install_extension("h3", repository="community")
con.load_extension("h3")
```

### Unsigned Extensions

To load [unsigned extensions]({% link docs/2.0/extensions/extension_distribution.md %}#unsigned-extensions), use:

```python
con = duckdb.connect(config={"allow_unsigned_extensions": "true"})
```

> Warning Only load unsigned extensions from sources you trust.
> Avoid loading unsigned extensions over HTTP.
> Consult the [Securing DuckDB page]({% link docs/2.0/operations_manual/securing_duckdb/securing_extensions.md %}) for guidelines on how to set up DuckDB in a secure manner.
