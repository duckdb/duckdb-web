---
layout: docu
redirect_from:
- /docs/current/clients/python/connection
- /docs/lts/clients/python/connection
- /docs/preview/clients/python/connection
- /docs/stable/clients/python/connection
title: Connections
---

<!-- ref: duckdb/duckdb-web#7527 -->
A connection, a `DuckDBPyConnection` object, runs queries on a database. Both ways of running SQL, [`execute()`]({% link docs/2.0/clients/python/dbapi.md %}) and [`sql()`]({% link docs/2.0/clients/python/relational_api.md %}), are methods of a connection.

## Opening a Connection

A connection is created with the [`duckdb.connect`]({% link docs/2.0/clients/python/reference/index.md %}#duckdb.connect) method, which takes three arguments: `database`, `read_only`, and `config`.

### In-Memory Connection

The special value `:memory:` can be used to create an **in-memory database**. Note that for an in-memory database no data is persisted to disk (i.e., all data is lost when you exit the Python process).

Invoking the `duckdb.connect()` method without arguments returns a connection, which also uses an in-memory database:

```python
import duckdb

con = duckdb.connect()
con.sql("SELECT 42 AS x").show()
```

#### Named In-Memory Connections

The special value `:memory:` can also be postfixed with a name, for example: `:memory:conn3`.
<!-- ref: duckdb/duckdb#16717 duckdb/duckdb-web#7929 -->
`duckdb.connect` uses the value of its `database` argument as a key to look up a database in a database instance cache. If the cache holds an open database for this key, `duckdb.connect` returns a new connection to that database. If the cache does not contain the key or the database is already closed, then it creates a new database and stores it in the cache.

Using `:memory:` without a name will always create a new and separate database instance.

> Note A database stays open as long as it is directly or indirectly referenced, for example by a connection or a query result. The database and its data are discarded only when the last reference is closed or deleted. An indirect reference is not always obvious: in Jupyter, for example, a database opened in a function that raised an exception stays open.

### Default Connection

The `duckdb` module has a default connection to an unnamed **in-memory database**.
Functions such as `duckdb.sql()` and `duckdb.execute()` use the default connection; the first function that needs it creates it. Some module functions differ from connection methods; see [Connection Object and Module](#connection-object-and-module).

The special value `:default:` and the `duckdb.default_connection()` function return the default connection:

```python
import duckdb

duckdb.execute("CREATE TABLE tbl AS SELECT 42 AS a")
con = duckdb.connect(":default:")
con.sql("SELECT * FROM tbl")
# or
duckdb.default_connection().sql("SELECT * FROM tbl")
```

```text
┌───────┐
│   a   │
│ int32 │
├───────┤
│    42 │
└───────┘
```

To make another connection the default connection, pass it to `duckdb.set_default_connection()`:

```python
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE answer AS SELECT 42 AS a")
duckdb.set_default_connection(con)
duckdb.sql("SELECT * FROM answer").fetchall()
```

```text
[(42,)]
```

### File-Based Connection

If the `database` is a file path, a connection to a persistent database is established.
If the file does not exist the file will be created (the extension of the file is irrelevant and can be `.db`, `.duckdb`, or anything else).
Data written through the connection is persisted, and can be reloaded by reconnecting to the same file, both from Python and from other DuckDB clients:

```python
import duckdb

# create a connection to a file called 'file.db'
con = duckdb.connect("file.db")
# create a table and load data into it
con.execute("CREATE TABLE test (i INTEGER)")
con.execute("INSERT INTO test VALUES (42)")
# query the table
con.table("test").show()
# explicitly close the connection
con.close()
# Note: connections also closed implicitly when they go out of scope
```

#### `read_only` Connections

If you would like to connect in read-only mode, you can set the `read_only` flag to `True`. If the file does not exist, it is **not** created when connecting in read-only mode.
Read-only mode is required if multiple Python processes want to access the same database file at the same time.

Within one Python process, all connections to a database file must use the same configuration, `read_only` included.

```python
import duckdb

# to start an in-memory database
con = duckdb.connect(database=":memory:")
# to use a database file (not shared between processes)
con = duckdb.connect(database="my-db.duckdb", read_only=False)
con.close()
# to use a database file (shared between processes)
con = duckdb.connect(database="my-db.duckdb", read_only=True)
con.close()
# to explicitly get the default connection
con = duckdb.connect(database=":default:")
```

### Configuration

Settings go into the `config` dictionary, where [configuration options]({% link docs/2.0/configuration/overview.md %}#configuration-reference) can be specified. For example:

```python
import duckdb

con = duckdb.connect(config={"threads": 1})
```

Besides its worker threads, each database starts a pool of [asynchronous I/O threads]({% link docs/2.0/data/io.md %}#thread-pools): by default four times the number of CPU cores, at most 256. To start fewer, set `async_threads`:

```python
con = duckdb.connect(config={"threads": 4, "async_threads": 4})
```

To specify the [storage version]({% link docs/2.0/internals/storage.md %}), pass the `storage_compatibility_version` option. DuckDB 1.5 cannot open a database file that DuckDB 2.0 wrote in its default format. To keep a file readable by DuckDB 1.5, write it with `v1.5.0`:

```python
con = duckdb.connect("compatible.db", config={"storage_compatibility_version": "v1.5.0"})
```

## Closing Connections

Connections are closed implicitly when they go out of scope or if they are explicitly closed using `close()`. Once the last connection to a database instance is closed, the database instance is closed as well.

When you reconnect to `file.db` with a context manager, the connection is closed at the end of the `with` block:

```python
import duckdb

with duckdb.connect("file.db") as con:
    con.execute("INSERT INTO test VALUES (43)")
    con.table("test").show()
    # the context manager closes the connection automatically
```

## Connection Object and Module

Nearly every method of a connection object is also a function of the `duckdb` module, which runs it on a global in-memory database. A few differ: `duckdb.df(frame)` builds a relation from a DataFrame, as `con.from_df(frame)` does, while `con.df()` fetches the result of `execute()`; `duckdb.arrow(obj)` builds a relation from an Arrow object; and `description` and `rowcount` are functions of the module but properties of a connection.

> If you are developing a package designed for others to use, and use DuckDB in the package, it is recommended that you create connection objects instead of using the methods on the `duckdb` module. That is because the `duckdb` module uses a shared global database, which can cause hard to debug issues if used from within multiple different packages.

## Using Connections in Parallel Python Programs

A connection runs one call at a time. A call from another thread while the connection is busy does not wait: it raises a `ResourceInUseException` saying `connection is busy with another call; it refuses instead of waiting, so use a separate connection from cursor()`.

`duckdb.sql()`, the other functions of the `duckdb` module, and `duckdb.connect(":default:")` all use one shared default connection, so the same holds for them. To run queries in parallel, give each thread its own cursor:

```python
import threading

import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE numbers AS SELECT range AS n FROM range(1000)")


def count_even(cursor, results):
    results.append(cursor.sql("SELECT count(*) FROM numbers WHERE n % 2 = 0").fetchall())


results = []
threads = [threading.Thread(target=count_even, args=(con.cursor(), results)) for _ in range(4)]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()
print(results)
```

```text
[[(500,)], [(500,)], [(500,)], [(500,)]]
```

### About `cursor()`

The [`DuckDBPyConnection.cursor()` method]({% link docs/2.0/clients/python/reference/index.md %}#duckdb.DuckDBPyConnection.cursor) opens a new connection to the same database. A cursor has its own transaction and its own session settings, such as `search_path`, so cursors can run queries in parallel. A global setting, such as `threads` or `memory_limit`, applies to the whole database, also when a cursor sets it. Closing a connection closes its cursors.

Code that runs inside a query, such as a [Python function]({% link docs/2.0/clients/python/function.md %}) called from SQL, cannot use the connection that runs the query: the call raises an error saying `code running inside a query cannot use that query's connection; use a separate connection from cursor()`. Let the function use a cursor instead.
