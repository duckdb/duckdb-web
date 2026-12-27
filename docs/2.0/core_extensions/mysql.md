---
github_repository: https://github.com/duckdb/duckdb-mysql
layout: docu
redirect_from:
- /docs/extensions/mysql
- /docs/stable/extensions/mysql
- /docs/stable/core_extensions/mysql
- /docs/current/core_extensions/mysql
- /docs/lts/core_extensions/mysql
- /docs/preview/core_extensions/mysql
title: MySQL Extension
---

The `mysql` extension allows DuckDB to directly read and write data from/to a running MySQL instance. The data can be queried directly from the underlying MySQL database. Data can be loaded from MySQL tables into DuckDB tables, or vice versa.

## Installing and Loading

To install the `mysql` extension, run:

```sql
INSTALL mysql;
```

The extension is loaded automatically upon first use. If you prefer to load it manually, run:

```sql
LOAD mysql;
```

## Reading Data from MySQL

To make a MySQL database accessible to DuckDB use the [`ATTACH` command]({% link docs/2.0/sql/statements/attach.md %}) with the `mysql` or the `mysql_scanner` type:

```sql
ATTACH 'host=localhost user=root port=0 database=mysql' AS mysqldb (TYPE mysql);
USE mysqldb;
```

> Warning Avoid including credentials, such as a password, directly in the connection string. If a connection error occurs, the full connection string, including your credentials, may appear in the resulting error message. For better security, store credentials using [secrets]({% link docs/2.0/configuration/secrets_manager.md %}) instead, as described in [Configuring via Secrets](#configuring-via-secrets).

### Configuration

The connection string determines the parameters for how to connect to MySQL as a set of `key=value` pairs. Any options not provided are replaced by their default values, as per the table below. Connection information can also be specified with [environment variables](https://dev.mysql.com/doc/refman/8.3/en/environment-variables.html). If no option is provided explicitly, the MySQL extension tries to read it from an environment variable.

<div class="monospace_table"></div>

| Setting     | Default        | Environment variable |
|-------------|----------------|----------------------|
| database    | NULL           | MYSQL_DATABASE       |
| host        | localhost      | MYSQL_HOST           |
| password    |                | MYSQL_PWD            |
| port        | 0              | MYSQL_TCP_PORT       |
| socket      | NULL           | MYSQL_UNIX_PORT      |
| user        | _current user_ | MYSQL_USER           |
| ssl_mode    | preferred      |                      |
| ssl_ca      |                |                      |
| ssl_capath  |                |                      |
| ssl_cert    |                |                      |
| ssl_cipher  |                |                      |
| ssl_crl     |                |                      |
| ssl_crlpath |                |                      |
| ssl_key     |                |                      |

### Configuring via Secrets

MySQL connection information can also be specified with [secrets](/docs/configuration/secrets_manager). The following syntax can be used to create a secret.

```sql
CREATE SECRET (
    TYPE mysql,
    HOST '127.0.0.1',
    PORT 0,
    DATABASE mysql,
    USER 'mysql',
    PASSWORD ''
);
```

The information from the secret will be used when `ATTACH` is called. We can leave the connection string empty to use all of the information stored in the secret.

```sql
ATTACH '' AS mysql_db (TYPE mysql);
```

We can use the connection string to override individual options. For example, to connect to a different database while still using the same credentials, we can override only the database name in the following manner.

```sql
ATTACH 'database=my_other_db' AS mysql_db (TYPE mysql);
```

By default, created secrets are temporary. Secrets can be persisted using the [`CREATE PERSISTENT SECRET` command]({% link docs/2.0/configuration/secrets_manager.md %}#persistent-secrets). Persistent secrets can be used across sessions.

#### Managing Multiple Secrets

Named secrets can be used to manage connections to multiple MySQL database instances. Secrets can be given a name upon creation.

```sql
CREATE SECRET mysql_secret_one (
    TYPE mysql,
    HOST '127.0.0.1',
    PORT 0,
    DATABASE mysql,
    USER 'mysql',
    PASSWORD ''
);
```

The secret can then be explicitly referenced using the `SECRET` parameter in the `ATTACH`.

```sql
ATTACH '' AS mysql_db_one (TYPE mysql, SECRET mysql_secret_one);
```

### SSL Connections

The [`ssl` connection parameters](https://dev.mysql.com/doc/refman/8.4/en/using-encrypted-connections.html) can be used to make SSL connections. Below is a description of the supported parameters.

| Setting     | Description                                                                                                                                      |
|-------------|--------------------------------------------------------------------------------------------------------------------------------------------------|
| ssl_mode    | The security state to use for the connection to the server: `disabled, required, verify_ca, verify_identity or preferred` (default: `preferred`) |
| ssl_ca      | The path name of the Certificate Authority (CA) certificate file                                                                                 |
| ssl_capath  | The path name of the directory that contains trusted SSL CA certificate files                                                                    |
| ssl_cert    | The path name of the client public key certificate file                                                                                          |
| ssl_cipher  | The list of permissible ciphers for SSL encryption                                                                                               |
| ssl_crl     | The path name of the file containing certificate revocation lists                                                                                |
| ssl_crlpath | The path name of the directory that contains files containing certificate revocation lists                                                       |
| ssl_key     | The path name of the client private key file                                                                                                     |

### Reading MySQL Tables

The tables in the MySQL database can be read as if they were normal DuckDB tables, but the underlying data is read directly from MySQL at query time.

```sql
SHOW ALL TABLES;
```

<div class="monospace_table"></div>

|      name       |
|-----------------|
| signed_integers |

```sql
SELECT * FROM signed_integers;
```

<div class="monospace_table"></div>

|  t   |   s    |    m     |      i      |          b           |
|-----:|-------:|---------:|------------:|---------------------:|
| -128 | -32768 | -8388608 | -2147483648 | -9223372036854775808 |
| 127  | 32767  | 8388607  | 2147483647  | 9223372036854775807  |
| NULL | NULL   | NULL     | NULL        | NULL                 |

It might be desirable to create a copy of the MySQL databases in DuckDB to prevent the system from re-reading the tables from MySQL continuously, particularly for large tables.

Data can be copied over from MySQL to DuckDB using standard SQL, for example:

```sql
CREATE TABLE duckdb_table AS FROM mysqlscanner.mysql_table;
```

## Writing Data to MySQL

In addition to reading data from MySQL, create tables, ingest data into MySQL, and make other modifications to a MySQL database using standard SQL queries.

This allows you to use DuckDB to, for example, export data that is stored in a MySQL database to Parquet, or read data from a Parquet file into MySQL.

Below is a brief example of how to create a new table in MySQL and load data into it.

```sql
ATTACH 'host=localhost user=root port=0 database=mysqlscanner' AS mysql_db (TYPE mysql);
CREATE TABLE mysql_db.tbl (id INTEGER, name VARCHAR);
INSERT INTO mysql_db.tbl VALUES (42, 'DuckDB');
```

Many operations on MySQL tables are supported. All these operations directly modify the MySQL database, and the result of subsequent operations can then be read using MySQL.
Note that if modifications are not desired, `ATTACH` can be run with the `READ_ONLY` property which prevents making modifications to the underlying database. For example:

```sql
ATTACH 'host=localhost user=root port=0 database=mysqlscanner' AS mysql_db (TYPE mysql, READ_ONLY);
```

## Supported Operations

Below is a list of supported operations.

### `CREATE TABLE`

```sql
CREATE TABLE mysql_db.tbl (id INTEGER, name VARCHAR);
```

### `INSERT INTO`

```sql
INSERT INTO mysql_db.tbl VALUES (42, 'DuckDB');
```

### `SELECT`

```sql
SELECT * FROM mysql_db.tbl;
```

| id |  name  |
|---:|--------|
| 42 | DuckDB |

### `COPY`

```sql
COPY mysql_db.tbl TO 'data.parquet';
COPY mysql_db.tbl FROM 'data.parquet';
```

You may also create a full copy of the database using the [`COPY FROM DATABASE` statement]({% link docs/2.0/sql/statements/copy.md %}#copy-from-database--to):

```sql
COPY FROM DATABASE mysql_db TO my_duckdb_db;
```

### `UPDATE`

```sql
UPDATE mysql_db.tbl
SET name = 'Woohoo'
WHERE id = 42;
```

### `DELETE`

```sql
DELETE FROM mysql_db.tbl
WHERE id = 42;
```

### `ALTER TABLE`

```sql
ALTER TABLE mysql_db.tbl
ADD COLUMN k INTEGER;
```

### `DROP TABLE`

```sql
DROP TABLE mysql_db.tbl;
```

### `CREATE VIEW`

```sql
CREATE VIEW mysql_db.v1 AS SELECT 42;
```

### `CREATE SCHEMA` and `DROP SCHEMA`

```sql
CREATE SCHEMA mysql_db.s1;
CREATE TABLE mysql_db.s1.integers (i INTEGER);
INSERT INTO mysql_db.s1.integers VALUES (42);
SELECT * FROM mysql_db.s1.integers;
```

| i  |
|---:|
| 42 |

```sql
DROP SCHEMA mysql_db.s1;
```

### Transactions

```sql
CREATE TABLE mysql_db.tmp (i INTEGER);
BEGIN;
INSERT INTO mysql_db.tmp VALUES (42);
SELECT * FROM mysql_db.tmp;
```

This returns:

| i  |
|---:|
| 42 |

```sql
ROLLBACK;
SELECT * FROM mysql_db.tmp;
```

This returns an empty table.

> The DDL statements are not transactional in MySQL.

## Running SQL Queries in MySQL

### The `mysql_query` Table Function

The `mysql_query` table function allows you to run arbitrary read queries within an attached database. `mysql_query` takes the name of the attached MySQL database to execute the query in, as well as the SQL query to execute. The result of the query is returned. Single-quote strings are escaped by repeating the single quote twice.

```sql
mysql_query(attached_database::VARCHAR, query::VARCHAR)
```

For example:

```sql
ATTACH 'host=localhost database=mysql' AS mysqldb (TYPE mysql);
SELECT * FROM mysql_query('mysqldb', 'SELECT * FROM cars LIMIT 3');
```

### The `mysql_execute` Function

The `mysql_execute` function allows running arbitrary queries within MySQL, including statements that update the schema and content of the database.

```sql
ATTACH 'host=localhost database=mysql' AS mysqldb (TYPE mysql);
CALL mysql_execute('mysqldb', 'CREATE TABLE my_table (i INTEGER)');
```

### Routing a Session to MySQL

> New As of DuckDB 2.0, you can route an entire session to an attached MySQL database with the [`CONNECT` statement]({% link docs/2.0/sql/statements/connect.md %}). While connected, the remote pushdown optimizer ships queries directly to the MySQL server instead of pulling tables over the wire, and `DISCONNECT` returns the session to the local database.

## Schema Cache

To avoid having to continuously fetch schema data from MySQL, DuckDB keeps schema information – such as the names of tables, their columns, etc. – cached. If changes are made to the schema through a different connection to the MySQL instance, such as new columns being added to a table, the cached schema information might be outdated. In this case, the function `mysql_clear_cache` can be executed to clear the internal caches.

```sql
CALL mysql_clear_cache();
```

## Settings

The `mysql` extension adds the following [settings]({% link docs/2.0/configuration/overview.md %}).

<!-- Start of section generated by scripts/generate_config_docs.py; edit the extension's setting descriptions instead -->

| Name | Description | Type | Default value |
|----|--------|--|---|
| [`mysql_bit1_as_boolean`](#mysql_bit1_as_boolean) | Whether or not to convert BIT(1) columns to BOOLEAN | `BOOLEAN` | `true` |
| [`mysql_enable_filter_pushdown`](#mysql_enable_filter_pushdown) | Whether or not to use filter pushdown | `BOOLEAN` | `true` |
| [`mysql_enable_remote_pushdown`](#mysql_enable_remote_pushdown) | Whether or not to use remote pushdown | `BOOLEAN` | `true` |
| [`mysql_enable_transactions`](#mysql_enable_transactions) | Whether to run 'START TRANSACTION'/'COMMIT'/'ROLLBACK' on MySQL connections | `BOOLEAN` | `true` |
| [`mysql_incomplete_dates_as_nulls`](#mysql_incomplete_dates_as_nulls) | Whether to return DATEs with zero month or day as NULLs | `BOOLEAN` | `false` |
| [`mysql_pool_acquire_mode`](#mysql_pool_acquire_mode) | How to acquire connections from the pool | `VARCHAR` | `force` |
| [`mysql_pool_connection_idle_timeout_millis`](#mysql_pool_connection_idle_timeout_millis) | Maximum time in milliseconds a connection can sit idle in the cache before being closed (default: 60000 - disabled) | `UBIGINT` | `60000` |
| [`mysql_pool_connection_max_lifetime_millis`](#mysql_pool_connection_max_lifetime_millis) | Maximum age in milliseconds of a pooled connection since it was first opened. | `UBIGINT` | `0` |
| [`mysql_pool_enable_reaper_thread`](#mysql_pool_enable_reaper_thread) | Whether to run a dedicated thread that periodically scans the pool and removes expired connections (default: true) | `BOOLEAN` | `true` |
| [`mysql_pool_enable_thread_local_cache`](#mysql_pool_enable_thread_local_cache) | Enable thread-local connection caching for faster same-thread connection reuse (default: false) | `BOOLEAN` | `false` |
| [`mysql_pool_health_check_query`](#mysql_pool_health_check_query) | The query that is used to check that the connection is healthy. | `VARCHAR` |  |
| [`mysql_pool_size`](#mysql_pool_size) | Maximum number of connections per MySQL catalog (default: min(cpu_count, 4 &lt;= cpu_count * 1.5 &lt;= 32)) | `UBIGINT` | 1.5 × # CPU cores (min. 4, max. 32) |
| [`mysql_pool_wait_timeout_millis`](#mysql_pool_wait_timeout_millis) | Timeout in milliseconds when waiting for a connection from the pool (default: 30000) | `UBIGINT` | `30000` |
| [`mysql_session_time_zone`](#mysql_session_time_zone) | Value to use as a session time zone for newly opened connections to MySQL server | `VARCHAR` |  |
| [`mysql_time_as_time`](#mysql_time_as_time) | Whether or not to convert MySQL's TIME columns to DuckDB's TIME | `BOOLEAN` | `false` |
| [`mysql_tinyint1_as_boolean`](#mysql_tinyint1_as_boolean) | Whether or not to convert TINYINT(1) columns to BOOLEAN | `BOOLEAN` | `true` |

<!-- End of section generated by scripts/generate_config_docs.py -->

### Type Conversion

The following settings decide which DuckDB type DuckDB uses for some MySQL column types.
A change of one of these settings clears the [schema cache](#schema-cache) of all attached MySQL databases.
The change therefore also affects MySQL databases that are already attached.

#### `mysql_bit1_as_boolean`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Whether or not to convert BIT(1) columns to BOOLEAN

* Type: `BOOLEAN`
* Default: `true`
<!-- End of setting description -->

When `mysql_bit1_as_boolean` is `true`, DuckDB reads MySQL columns of type `BIT(1)` as `BOOLEAN`.
When `mysql_bit1_as_boolean` is `false`, DuckDB reads such columns as `BLOB`.

#### `mysql_incomplete_dates_as_nulls`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Whether to return DATEs with zero month or day as NULLs

* Type: `BOOLEAN`
* Default: `false`
<!-- End of setting description -->

MySQL can store dates whose month or day is zero, such as `2026-01-00`.
When `mysql_incomplete_dates_as_nulls` is `false`, reading such a date raises an error.
When `mysql_incomplete_dates_as_nulls` is `true`, DuckDB returns `NULL` for such a date.

DuckDB always returns `NULL` for the zero date `0000-00-00`.

#### `mysql_time_as_time`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Whether or not to convert MySQL's TIME columns to DuckDB's TIME

* Type: `BOOLEAN`
* Default: `false`
<!-- End of setting description -->

A MySQL `TIME` value can lie between `-838:59:59` and `838:59:59`.
A DuckDB `TIME` value lies within one day.
When `mysql_time_as_time` is `false`, DuckDB therefore reads MySQL columns of type `TIME` as `VARCHAR`.
When `mysql_time_as_time` is `true`, DuckDB reads such columns as `TIME`.

#### `mysql_tinyint1_as_boolean`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Whether or not to convert TINYINT(1) columns to BOOLEAN

* Type: `BOOLEAN`
* Default: `true`
<!-- End of setting description -->

When `mysql_tinyint1_as_boolean` is `true`, DuckDB reads MySQL columns of type `TINYINT(1)` as `BOOLEAN`.
When `mysql_tinyint1_as_boolean` is `false`, DuckDB reads such columns as `TINYINT`.
An unsigned `TINYINT(1)` column is then read as `UTINYINT`.


### Query Execution

#### `mysql_enable_filter_pushdown`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Whether or not to use filter pushdown

* Type: `BOOLEAN`
* Default: `true`
<!-- End of setting description -->

When `mysql_enable_filter_pushdown` is `true`, DuckDB sends the filters on the columns of an attached MySQL table to MySQL with the scan.
MySQL then returns only the rows that match these filters.
Filters that MySQL cannot evaluate as DuckDB does are evaluated in DuckDB.
When `mysql_enable_filter_pushdown` is `false`, DuckDB evaluates all filters itself.

`mysql_enable_filter_pushdown` is used each time a SQL statement scans a MySQL table.

#### `mysql_enable_remote_pushdown`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Whether or not to use remote pushdown 

* Type: `BOOLEAN`
* Default: `true`
<!-- End of setting description -->

When `mysql_enable_remote_pushdown` is `true`, DuckDB sends whole queries and SQL statements on an attached MySQL database to MySQL.
Queries and SQL statements that MySQL does not support are executed in DuckDB.
When `mysql_enable_remote_pushdown` is `false`, DuckDB sends only the scans of the tables to MySQL.
`UPDATE` and `DELETE` statements are always sent to MySQL as a whole, whatever the value of `mysql_enable_remote_pushdown`.
In the output of `EXPLAIN`, a query that is sent to MySQL appears as a call of the `mysql_query` function.

DuckDB does not send queries to MySQL when [`default_collation`]({% link docs/2.0/configuration/overview.md %}#default_collation) is set globally.
When `default_collation` is set only for the session, such a query raises a `Binder Error`.

`mysql_enable_remote_pushdown` is used when a MySQL database is attached.
A change of `mysql_enable_remote_pushdown` only affects MySQL databases attached after the change.

#### `mysql_enable_transactions`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Whether to run 'START TRANSACTION'/'COMMIT'/'ROLLBACK' on MySQL connections

* Type: `BOOLEAN`
* Default: `true`
<!-- End of setting description -->

When `mysql_enable_transactions` is `true`, DuckDB runs `START TRANSACTION` on the MySQL connection of a DuckDB transaction before the first query.
DuckDB then runs `COMMIT` or `ROLLBACK` on that connection when the DuckDB transaction ends.
On a MySQL database that is attached with `READ_ONLY`, DuckDB runs `START TRANSACTION READ ONLY` instead.

When `mysql_enable_transactions` is `false`, DuckDB runs none of these statements.
A `ROLLBACK` in DuckDB then does not undo changes in MySQL.

`mysql_enable_transactions` is used each time a DuckDB transaction starts to use an attached MySQL database.

#### `mysql_session_time_zone`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Value to use as a session time zone for newly opened connections to MySQL server

* Type: `VARCHAR`
* Default: empty
<!-- End of setting description -->

When `mysql_session_time_zone` is set, DuckDB sets the MySQL session time zone with `SET TIME_ZONE`.
DuckDB does so each time a DuckDB transaction takes a connection from the pool.
The value is a MySQL time zone value, such as `'+00:00'`.
MySQL uses the session time zone to convert `TIMESTAMP` values.

When `mysql_session_time_zone` is empty, DuckDB does not set the session time zone.
The connection then uses the time zone of the MySQL server.

`mysql_session_time_zone` is used each time a DuckDB transaction starts to use an attached MySQL database.


### Connection Pool

DuckDB keeps a pool of connections for each attached MySQL database.
A DuckDB transaction takes a connection from the pool.
The settings in this section are used when a MySQL database is attached.
A change of one of these settings only affects MySQL databases attached after the change.
The `mysql_configure_pool` table function changes the pool of a MySQL database that is already attached.

#### `mysql_pool_acquire_mode`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
How to acquire connections from the pool: 'force' (always connect, ignore pool limit), 'wait' (block until available), 'try' (fail immediately if unavailable) (default: force)

* Type: `VARCHAR`
* Default: `force`
<!-- End of setting description -->

`mysql_pool_acquire_mode` decides what happens when a transaction needs a connection and the pool has no connection available.
The values are:

* `'force'`: DuckDB opens a new connection, beyond the limit of [`mysql_pool_size`](#mysql_pool_size).
* `'wait'`: DuckDB waits until a connection is available, for at most [`mysql_pool_wait_timeout_millis`](#mysql_pool_wait_timeout_millis) milliseconds.
* `'try'`: the transaction fails at once.

The value is not case-sensitive.
Setting any other value raises an error.
The values `'wait'` and `'try'` require a `mysql_pool_size` greater than `0`.

#### `mysql_pool_connection_idle_timeout_millis`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Maximum time in milliseconds a connection can sit idle in the cache before being closed (default: 60000 - disabled)

* Type: `UBIGINT`
* Default: `60000`
<!-- End of setting description -->

A connection that has been idle in the pool for longer than `mysql_pool_connection_idle_timeout_millis` milliseconds is closed.
The [reaper thread](#mysql_pool_enable_reaper_thread) closes such connections.

#### `mysql_pool_connection_max_lifetime_millis`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Maximum age in milliseconds of a pooled connection since it was first opened. When exceeded, the connection is closed instead of being returned to the cache (default: 0 - disabled)

* Type: `UBIGINT`
* Default: `0`
<!-- End of setting description -->

`mysql_pool_connection_max_lifetime_millis` is the longest time, in milliseconds, that a connection is kept after it was opened.
An older connection is closed instead of being returned to the pool.
The [reaper thread](#mysql_pool_enable_reaper_thread) also closes such connections while they are in the pool.
When `mysql_pool_connection_max_lifetime_millis` is `0`, the age of a connection is not limited.

#### `mysql_pool_enable_reaper_thread`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Whether to run a dedicated thread that periodically scans the pool and removes expired connections (default: true)

* Type: `BOOLEAN`
* Default: `true`
<!-- End of setting description -->

When `mysql_pool_enable_reaper_thread` is `true`, DuckDB runs a thread that regularly checks the pool.
The thread closes the connections that exceed [`mysql_pool_connection_idle_timeout_millis`](#mysql_pool_connection_idle_timeout_millis) or [`mysql_pool_connection_max_lifetime_millis`](#mysql_pool_connection_max_lifetime_millis).

#### `mysql_pool_enable_thread_local_cache`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Enable thread-local connection caching for faster same-thread connection reuse (default: false)

* Type: `BOOLEAN`
* Default: `false`
<!-- End of setting description -->

When `mysql_pool_enable_thread_local_cache` is `true`, the pool also keeps connections per thread.
A transaction on the same thread can then reuse such a connection faster.

#### `mysql_pool_health_check_query`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
The query that is used to check that the connection is healthy. 'mysql_ping()' is used instead of  query if this parameter is empty (default)

* Type: `VARCHAR`
* Default: empty
<!-- End of setting description -->

The pool checks whether a connection is healthy before the pool keeps the connection.
When `mysql_pool_health_check_query` is empty, the pool checks the connection with the MySQL client function `mysql_ping()`.
When `mysql_pool_health_check_query` is set, the pool runs this query on the connection instead, for example `'SELECT 1'`.
A connection on which the query fails is not kept in the pool.

#### `mysql_pool_size`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Maximum number of connections per MySQL catalog (default: min(cpu_count, 4 &lt;= cpu_count * 1.5 &lt;= 32))

* Type: `UBIGINT`
* Default: 1.5 × # CPU cores (min. 4, max. 32)
<!-- End of setting description -->

`mysql_pool_size` is the maximum number of connections in the pool of an attached MySQL database.
The default is 1.5 times the number of CPU threads.
The default is at least 4 and at most 32.

When `mysql_pool_size` is `0`, DuckDB opens a new connection for each transaction.
`mysql_pool_size` can only be `0` when [`mysql_pool_acquire_mode`](#mysql_pool_acquire_mode) is `'force'`.

#### `mysql_pool_wait_timeout_millis`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Timeout in milliseconds when waiting for a connection from the pool (default: 30000)

* Type: `UBIGINT`
* Default: `30000`
<!-- End of setting description -->

`mysql_pool_wait_timeout_millis` is the longest time, in milliseconds, that a transaction waits for a connection from the pool.
`mysql_pool_wait_timeout_millis` is used when [`mysql_pool_acquire_mode`](#mysql_pool_acquire_mode) is `'wait'`.
