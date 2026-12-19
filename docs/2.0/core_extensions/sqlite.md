---
github_repository: https://github.com/duckdb/duckdb-sqlite
layout: docu
redirect_from:
- /docs/extensions/sqlite
- /docs/stable/extensions/sqlite
- /docs/stable/core_extensions/sqlite
- /docs/current/core_extensions/sqlite
- /docs/lts/core_extensions/sqlite
- /docs/preview/core_extensions/sqlite
title: SQLite Extension
---

The SQLite extension allows DuckDB to directly read and write data from a SQLite database file. The data can be queried directly from the underlying SQLite tables. Data can be loaded from SQLite tables into DuckDB tables, or vice versa.

## Installing and Loading

The `sqlite` extension will be transparently [autoloaded]({% link docs/2.0/extensions/overview.md %}#autoloading-extensions) on first use from the official extension repository.
If you would like to install and load it manually, run:

```sql
INSTALL AND LOAD sqlite;
```

## Usage

To make a SQLite file accessible to DuckDB, use the `ATTACH` statement with the `sqlite` or `sqlite_scanner` type. Attached SQLite databases support both read and write operations.

For example, to attach to the [`sakila.db` file](https://github.com/duckdb/sqlite_scanner/raw/main/data/db/sakila.db), run:

```sql
ATTACH 'sakila.db' (TYPE sqlite);
USE sakila;
```

The tables in the file can be read as if they were normal DuckDB tables, but the underlying data is read directly from the SQLite tables in the file at query time.

```sql
SHOW TABLES;
```

<div class="monospace_table"></div>

|          name          |
|------------------------|
| actor                  |
| address                |
| category               |
| city                   |
| country                |
| customer               |
| customer_list          |
| film                   |
| film_actor             |
| film_category          |
| film_list              |
| film_text              |
| inventory              |
| language               |
| payment                |
| rental                 |
| sales_by_film_category |
| sales_by_store         |
| staff                  |
| staff_list             |
| store                  |

You can query the tables using SQL, e.g., using the example queries from [`sakila-examples.sql`](https://github.com/duckdb/sqlite_scanner/blob/main/data/sql/sakila-examples.sql):

```sql
SELECT
    cat.name AS category_name,
    sum(ifnull(pay.amount, 0)) AS revenue
FROM category cat
LEFT JOIN film_category flm_cat
       ON cat.category_id = flm_cat.category_id
LEFT JOIN film fil
       ON flm_cat.film_id = fil.film_id
LEFT JOIN inventory inv
       ON fil.film_id = inv.film_id
LEFT JOIN rental ren
       ON inv.inventory_id = ren.inventory_id
LEFT JOIN payment pay
       ON ren.rental_id = pay.rental_id
GROUP BY cat.name
ORDER BY revenue DESC
LIMIT 5;
```

## Data Types

SQLite is a [weakly typed database system](https://www.sqlite.org/datatype3.html). As such, when storing data in a SQLite table, types are not enforced. The following is valid SQL in SQLite:

```sql
CREATE TABLE numbers (i INTEGER);
INSERT INTO numbers VALUES ('hello');
```

DuckDB is a strongly typed database system, as such, it requires all columns to have defined types and the system rigorously checks data for correctness.

When querying SQLite, DuckDB must deduce a specific column type mapping. DuckDB follows SQLite's [type affinity rules](https://www.sqlite.org/datatype3.html#type_affinity) with a few extensions.

1. If the declared type contains the string `INT` then it is translated into the type `BIGINT`
2. If the declared type of the column contains any of the strings `CHAR`, `CLOB`, or `TEXT` then it is translated into `VARCHAR`.
3. If the declared type for a column contains the string `BLOB` or if no type is specified then it is translated into `BLOB`.
4. If the declared type for a column contains any of the strings `REAL`, `FLOA`, `DOUB`, `DEC`, or `NUM` then it is translated into `DOUBLE`.
5. If the declared type is `DATE`, then it is translated into `DATE`.
6. If the declared type contains the string `TIME`, then it is translated into `TIMESTAMP`.
7. If none of the above apply, then it is translated into `VARCHAR`.

As DuckDB enforces the corresponding columns to contain only correctly typed values, we cannot load the string “hello” into a column of type `BIGINT`. As such, an error is thrown when reading from the “numbers” table above:

```console
Mismatch Type Error: Invalid type in column "i": column was declared as integer, found "hello" of type "text" instead.
```

This error can be avoided with the [`sqlite_all_varchar`](#sqlite_all_varchar) setting:

```sql
SET GLOBAL sqlite_all_varchar = true;
```

When it is `true`, all SQLite columns are read as `VARCHAR` columns, instead of following the type conversion rules above.

## Opening SQLite Databases Directly

SQLite databases can also be opened directly and can be used transparently instead of a DuckDB database file. In any client, when connecting, a path to a SQLite database file can be provided and the SQLite database will be opened instead.

For example, with the shell, a SQLite database can be opened as follows:

```batch
duckdb sakila.db
```

```sql
SELECT first_name
FROM actor
LIMIT 3;
```

| first_name |
|------------|
| PENELOPE   |
| NICK       |
| ED         |

## Writing Data to SQLite

In addition to reading data from SQLite, the extension also allows you to create new SQLite database files, create tables, ingest data into SQLite, and make other modifications to SQLite database files using standard SQL queries.

This allows you to use DuckDB to, for example, export data that is stored in a SQLite database to Parquet, or read data from a Parquet file into SQLite.

Below is a brief example of how to create a new SQLite database and load data into it.

```sql
ATTACH 'new_sqlite_database.db' AS sqlite_db (TYPE sqlite);
CREATE TABLE sqlite_db.tbl (id INTEGER, name VARCHAR);
INSERT INTO sqlite_db.tbl VALUES (42, 'DuckDB');
```

The resulting SQLite database can then be read into from SQLite.

```batch
sqlite3 new_sqlite_database.db
```

```sql
SQLite version 3.39.5 2022-10-14 20:58:05
sqlite> SELECT * FROM tbl;
```

```text
id  name
--  ------
42  DuckDB
```

Many operations on SQLite tables are supported. All these operations directly modify the SQLite database, and the result of subsequent operations can then be read using SQLite.

## Concurrency

DuckDB can read or modify a SQLite database while DuckDB or SQLite reads or modifies the same database from a different thread or a separate process. More than one thread or process can read the SQLite database at the same time, but only a single thread or process can write to the database at one time. Database locking is handled by the SQLite library, not DuckDB. Within the same process, SQLite uses mutexes. When accessed from different processes, SQLite uses file system locks. The locking mechanisms also depend on SQLite configuration, like WAL mode. Refer to the [SQLite documentation on locking](https://www.sqlite.org/lockingv3.html) for more information.

> Warning Linking multiple copies of the SQLite library into the same application can lead to application errors. See [duckdb-sqlite Issue #82](https://github.com/duckdb/duckdb-sqlite/issues/82) for more information.

## Attach Options

The following options can be passed to `ATTACH` when attaching a SQLite database:

| Option | Description | Default |
|--------|-------------|---------|
| `BUSY_TIMEOUT` | Time in milliseconds to wait when the SQLite file is locked by another process before returning a `database is locked` error. Set to `0` to fail immediately. | `5000` |
| `JOURNAL_MODE` | SQLite [journaling mode](https://www.sqlite.org/pragma.html#pragma_journal_mode), e.g., `'WAL'`. | (SQLite default) |

```sql
ATTACH 'file.db' AS f (TYPE sqlite, BUSY_TIMEOUT 0);
ATTACH 'file.db' AS f (TYPE sqlite, JOURNAL_MODE 'WAL');
```

## Supported Operations

Below is a list of supported operations.

### `CREATE TABLE`

```sql
CREATE TABLE sqlite_db.tbl (id INTEGER, name VARCHAR);
```

### `INSERT INTO`

```sql
INSERT INTO sqlite_db.tbl VALUES (42, 'DuckDB');
```

### `SELECT`

```sql
SELECT * FROM sqlite_db.tbl;
```

| id |  name  |
|---:|--------|
| 42 | DuckDB |

### `COPY`

```sql
COPY sqlite_db.tbl TO 'data.parquet';
COPY sqlite_db.tbl FROM 'data.parquet';
```

### `UPDATE`

```sql
UPDATE sqlite_db.tbl SET name = 'Woohoo' WHERE id = 42;
```

### `DELETE`

```sql
DELETE FROM sqlite_db.tbl WHERE id = 42;
```

### `ALTER TABLE`

```sql
ALTER TABLE sqlite_db.tbl ADD COLUMN k INTEGER;
```

### `DROP TABLE`

```sql
DROP TABLE sqlite_db.tbl;
```

### `CREATE VIEW`

```sql
CREATE VIEW sqlite_db.v1 AS SELECT 42;
```

### Transactions

```sql
CREATE TABLE sqlite_db.tmp (i INTEGER);
```

```sql
BEGIN;
INSERT INTO sqlite_db.tmp VALUES (42);
SELECT * FROM sqlite_db.tmp;
```

| i  |
|---:|
| 42 |

```sql
ROLLBACK;
SELECT * FROM sqlite_db.tmp;
```

| i |
|--:|
|   |

> Deprecated The old `sqlite_attach` function is deprecated. It is recommended to switch over to the new [`ATTACH` syntax]({% link docs/2.0/sql/statements/attach.md %}).

## Compatibility

The SQLite extension can read databases written by [Turso](https://turso.tech/), a Rust rewrite of SQLite.

## Settings

The `sqlite` extension adds the following [settings]({% link docs/2.0/configuration/overview.md %}).

<!-- Start of section generated by scripts/generate_config_docs.py; edit the extension's setting descriptions instead -->

| Name | Description | Type | Default value |
|----|--------|--|---|
| [`sqlite_all_varchar`](#sqlite_all_varchar) | Load all SQLite columns as VARCHAR columns | `BOOLEAN` | `false` |
| [`sqlite_disable_multithreaded_scans`](#sqlite_disable_multithreaded_scans) | Make all scans over the SQLite DB to be performed using a single worker thread | `BOOLEAN` | `false` |
| [`sqlite_enable_filter_pushdown`](#sqlite_enable_filter_pushdown) | Whether or not to use filter pushdown | `BOOLEAN` | `true` |
| [`sqlite_enable_remote_pushdown`](#sqlite_enable_remote_pushdown) | Whether or not to push down whole queries and statements into SQLite for newly attached databases. | `BOOLEAN` | `false` |
| [`sqlite_keep_database_open`](#sqlite_keep_database_open) | Keep one SQLite handle open per attached on-disk database until DETACH, so that closing a transaction's handle does not checkpoint and remove the WAL every time. | `BOOLEAN` | `false` |

<!-- End of section generated by scripts/generate_config_docs.py -->

### `sqlite_all_varchar`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Load all SQLite columns as VARCHAR columns

* Type: `BOOLEAN`
* Default: `false`
<!-- End of setting description -->

When `sqlite_all_varchar` is `true`, all columns of SQLite tables are read as `VARCHAR`.
The type conversions described in [Data Types](#data-types) are skipped, so a value that does not match the declared type of its column does not raise a Mismatch Type Error.

The setting is used each time a SQL statement reads a table of an attached SQLite database, and each time `sqlite_scan` is called.
A change also affects databases that are already attached.

### `sqlite_disable_multithreaded_scans`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Make all scans over the SQLite DB to be performed using a single worker thread

* Type: `BOOLEAN`
* Default: `false`
<!-- End of setting description -->

By default, a scan of a table in an attached SQLite database file can be split over several threads.
This only happens for a read-only SQL statement that runs in its own transaction, when [`threads`]({% link docs/2.0/configuration/overview.md %}#threads) is more than 1.
When `sqlite_disable_multithreaded_scans` is `true`, every scan uses a single thread.

The setting is used each time a SQL statement scans a table.

### `sqlite_enable_filter_pushdown`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Whether or not to use filter pushdown

* Type: `BOOLEAN`
* Default: `true`
<!-- End of setting description -->

When `sqlite_enable_filter_pushdown` is `true`, filters on the columns of an attached SQLite table are sent to SQLite with the scan.
SQLite then returns only the rows that match.
Filters that SQLite cannot evaluate as DuckDB does, such as filters on `DOUBLE` columns, are evaluated in DuckDB.
In the output of `EXPLAIN`, the filters sent to SQLite are listed under `Filters` of the `Sqlite Scan` operator.

When `sqlite_enable_filter_pushdown` is `false`, all filters are evaluated in DuckDB.
The setting is used each time a SQL statement scans a table.

### `sqlite_enable_remote_pushdown`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Whether or not to push down whole queries and statements into SQLite for newly attached databases. Read when the database is attached

* Type: `BOOLEAN`
* Default: `false`
<!-- End of setting description -->

When `sqlite_enable_remote_pushdown` is `true`, DuckDB sends whole queries and SQL statements on an attached SQLite database to SQLite, not only the scans of its tables.
In the output of `EXPLAIN`, such a query is a `Sqlite Query` operator, with the SQL that SQLite runs.

The setting is used when a SQLite database is attached: a change only affects databases attached after it.

### `sqlite_keep_database_open`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Keep one SQLite handle open per attached on-disk database until DETACH, so that closing a transaction's handle does not checkpoint and remove the WAL every time. Read when the database is attached

* Type: `BOOLEAN`
* Default: `false`
<!-- End of setting description -->

By default, every transaction on an attached SQLite database file opens its own SQLite connection, and closes it when the transaction ends.
In WAL [journal mode](#attach-options), SQLite checkpoints the database when its last connection is closed, and removes the WAL file.
So by default, this happens after every transaction.

When `sqlite_keep_database_open` is `true`, one more connection stays open until the database is detached.
The WAL file then stays in place, and SQLite's automatic checkpoints keep it from growing without bound.
The last checkpoint happens at `DETACH`.

The setting is used when a SQLite database is attached: a change only affects databases attached after it.
It does not apply to in-memory and remote databases.
