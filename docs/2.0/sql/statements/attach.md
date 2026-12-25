---
layout: docu
railroad: statements/attach.js
redirect_from:
- /docs/sql/statements/attach
- /docs/stable/sql/statements/attach
- /docs/current/sql/statements/attach
- /docs/lts/sql/statements/attach
- /docs/preview/sql/statements/attach
title: ATTACH and DETACH Statements
---

DuckDB allows attaching to and detaching from database files.

## Examples

Attach the database `file.db` with the alias inferred from the name (`file`):

```sql
ATTACH 'file.db';
```

Attach the database `file.db` with an explicit alias (`file_db`):

```sql
ATTACH 'file.db' AS file_db;
```

Attach the database `file.db` in read only mode:

```sql
ATTACH 'file.db' (READ_ONLY);
```

Attach the database `file.db` with a block size of 16 kB:

```sql
ATTACH 'file.db' (BLOCK_SIZE 16_384);
```

Attach the database `file.db` with a row group size of 2048 rows:

```sql
ATTACH 'file.db' (ROW_GROUP_SIZE 2048);
```

Attach the database `file.db` with WAL writes disabled for improved performance:

```sql
ATTACH 'file.db' (RECOVERY_MODE no_wal_writes);
```

Attach a SQLite database for reading and writing (see the [`sqlite` extension]({% link docs/2.0/core_extensions/sqlite.md %}) for more information):

```sql
ATTACH 'sqlite_file.db' AS sqlite_db (TYPE sqlite);
```

Attach the database `file.db` if inferred database alias `file` does not yet exist:

```sql
ATTACH IF NOT EXISTS 'file.db';
```

Attach the database `file.db` if explicit database alias `file_db` does not yet exist:

```sql
ATTACH IF NOT EXISTS 'file.db' AS file_db;
```

Attach the database `file2.db` as alias `file_db` detaching and replacing the existing alias if it exists:

```sql
ATTACH OR REPLACE 'file2.db' AS file_db;
```

Create a table in the attached database with alias `file`:

```sql
CREATE TABLE file.new_table (i INTEGER);
```

Detach the database with alias `file`:

```sql
DETACH file;
```

Show a list of all attached databases:

```sql
SHOW DATABASES;
```

Change the default database that is used to the database `file`:

```sql
USE file;
```

## `ATTACH`

The `ATTACH` statement adds a new database file to the catalog that can be read from and written to.
Note that attachment definitions are not persisted between sessions: when a new session is launched, you have to re-attach to all databases.

### `ATTACH` Syntax

<div id="rrdiagram1"></div>

`ATTACH` allows DuckDB to operate on multiple database files, and allows for transfer of data between different database files.

`ATTACH` supports HTTP and S3 endpoints. For these, it creates a read-only connection by default.
Therefore, the following two commands are equivalent:

```sql
ATTACH 'https://blobs.duckdb.org/databases/stations.duckdb' AS stations_db;
ATTACH 'https://blobs.duckdb.org/databases/stations.duckdb' AS stations_db (READ_ONLY);
```

Similarly, the following two commands connecting to S3 are equivalent:

```sql
ATTACH 's3://⟨blobs-duckdb⟩/databases/stations.duckdb' AS stations_db;
ATTACH 's3://⟨blobs-duckdb⟩/databases/stations.duckdb' AS stations_db (READ_ONLY);
```

### Explicit Storage Versions

[DuckDB 1.2.0 introduced the `STORAGE_VERSION` option]({% post_url 2025-02-05-announcing-duckdb-120 %}#explicit-storage-versions), which allows explicitly specifying the storage version.
This setting specifies the minimum DuckDB version that should be able to read the database file. When database files are written with this option, the resulting files cannot be opened by older DuckDB versions than the specified version. They can be read by the specified version and all newer versions of DuckDB.

Since DuckDB 2.0.0, new database files use the latest storage version by default (equivalent to `STORAGE_VERSION 'latest'`), so they cannot be read by older DuckDB versions. Therefore, the main use of this option is to create database files that remain readable by older DuckDB versions:

```sql
ATTACH 'file.db' (STORAGE_VERSION 'v1.5.0');
```

You can check the storage version of attached databases using the `tags` column of the `duckdb_databases()` function:

```sql
SELECT database_name, tags
FROM duckdb_databases();
```

For more information on upgrading to DuckDB 2.0.0, see the [migration guide]({% link docs/2.0/operations_manual/migration.md %}#storage-format). For more details on storage versions, see the [“Storage” page]({% link docs/2.0/internals/storage.md %}#explicit-storage-versions).

### Database Encryption

DuckDB supports database encryption. By default, it uses [AES encryption](https://en.wikipedia.org/wiki/Advanced_Encryption_Standard) with a key length of 256 bits using the recommended [GCM](https://en.wikipedia.org/wiki/Galois/Counter_Mode) mode. The encryption covers the main database file, the write-ahead-log (WAL) file, and even temporary files. To attach to an encrypted database, use the `ATTACH` statement with an `ENCRYPTION_KEY`.

```sql
ATTACH 'encrypted.db' AS enc_db (ENCRYPTION_KEY 'quack_quack');
```

To encrypt data, DuckDB can use either the built-in `mbedtls` library or the OpenSSL library from the [`httpfs` extension]({% link docs/2.0/core_extensions/httpfs/overview.md %}). Note that the OpenSSL versions are much faster due to hardware acceleration, so make sure to load the `httpfs` for good encryption performance:

```sql
LOAD httpfs;
ATTACH 'encrypted.db' AS enc_db (ENCRYPTION_KEY 'quack_quack'); -- will be faster thanks to httpfs
```

To change the AES mode to [CBC](<https://en.wikipedia.org/wiki/Block_cipher_mode_of_operation#Cipher_block_chaining_(CBC)>) or [CTR](<https://en.wikipedia.org/wiki/Block_cipher_mode_of_operation#Counter_(CTR)>), use the `ENCRYPTION_CIPHER` option:

```sql
ATTACH 'encrypted.db' AS enc_db (ENCRYPTION_KEY 'quack_quack', ENCRYPTION_CIPHER 'CBC');
ATTACH 'encrypted.db' AS enc_db (ENCRYPTION_KEY 'quack_quack', ENCRYPTION_CIPHER 'CTR');
```

Database encryption implies using [storage version](#explicit-storage-versions) 1.4.0 or later.

### Expressions in Paths and Options

> New Using expressions for the database path was introduced in DuckDB 2.0. In earlier versions, the path had to be a string literal.

The database path and the [option values](#options) can be arbitrary scalar expressions rather than string literals. DuckDB evaluates these expressions while binding the `ATTACH` statement, so you can build them from [variables]({% link docs/2.0/sql/statements/set_variable.md %}), [environment variables]({% link docs/2.0/sql/functions/utility.md %}#getenvvar), or string concatenation. This keeps credentials and environment-specific identifiers, such as account numbers, out of your SQL scripts.

Read the database path from a variable:

```sql
SET VARIABLE db_path = 'file.db';
ATTACH getvariable('db_path') AS file_db;
```

Build the path by concatenating a variable, for example an account number read from the environment:

```sql
SET VARIABLE account_id = '123456789012';
ATTACH 'account_' || getvariable('account_id') || '.db' AS account_db;
```

Read the path from an environment variable using `getenv()`, which is available in the [CLI client]({% link docs/2.0/clients/cli/overview.md %}) only:

```sql
ATTACH getenv('DATABASE_PATH') AS env_db;
```

The path expression must not evaluate to `NULL`.

### Options

Zero or more copy options may be provided within parentheses following the `ATTACH` statement. Parameter values can be passed in with or without wrapping in single quotes. Arbitrary expressions may be used for parameter values.

| Name                | Description                                                                                                                 | Type      | Default value |
| ------------------- | --------------------------------------------------------------------------------------------------------------------------- | --------- | ------------- |
| `READ_ONLY`         | Attach the database in read-only mode. Use `READ_WRITE` (the default) to attach in read-write mode.                         | `BOOLEAN` | `false`       |
| `COMPRESS`          | Whether the database is compressed. Only applicable for in-memory databases.                                                | `VARCHAR` | `false`       |
| `TYPE`              | The type of the attached database, e.g., `DUCKDB`, `SQLITE`, `POSTGRES`, `MYSQL`. If omitted, the type is deduced from the path. See [Database Type](#database-type).                         | `VARCHAR` | `DUCKDB`      |
| `DEFAULT_TABLE`     | The table that is queried when the attached database is referenced directly by its catalog name (e.g., `FROM ⟨db⟩`).        | `VARCHAR` | -             |
| `BLOCK_SIZE`        | The block size of a new database file. Must be a power of two and within [16384, 262144]. Cannot be set for existing files. | `UBIGINT` | `262144`      |
| `ROW_GROUP_SIZE`    | The row group size of a new database file.                                                                                  | `UBIGINT` | `122880`      |
| `STORAGE_VERSION`   | The version of the storage used.                                                                                            | `VARCHAR` | `latest`      |
| `ENCRYPTION_KEY`    | The encryption key used for encrypting the database.                                                                        | `VARCHAR` | -             |
| `ENCRYPTION_CIPHER` | The encryption cipher used for encrypting the database (`CBC`, `CTR`, or `GCM`).                                             | `VARCHAR` | -             |
| `RECOVERY_MODE`     | Recovery mode for the database. `no_wal_writes` disables WAL writes, improving performance at the cost of crash recovery.   | `VARCHAR` | -             |

> The options above apply when attaching DuckDB and SQLite database files. Attaching a database managed by another system accepts additional type-specific options, such as `SECRET` and `SCHEMA`. See the relevant extension page for the full list: [PostgreSQL]({% link docs/2.0/core_extensions/postgres/overview.md %}), [MySQL]({% link docs/2.0/core_extensions/mysql.md %}), and [Iceberg]({% link docs/2.0/core_extensions/iceberg/iceberg_options.md %}#attach-options).

### Database Type

The `TYPE` option specifies which storage engine backs the attached database. The type name is case-insensitive. Native DuckDB storage uses `DUCKDB` (the default). Other types are provided by extensions, for example `SQLITE` (via the [`sqlite` extension]({% link docs/2.0/core_extensions/sqlite.md %})), `POSTGRES` (via the [`postgres` extension]({% link docs/2.0/core_extensions/postgres/overview.md %})), and `MYSQL` (via the [`mysql` extension]({% link docs/2.0/core_extensions/mysql.md %})). If the extension that provides the type is not already loaded, it is [autoloaded]({% link docs/2.0/extensions/overview.md %}#autoloading-extensions).

When `TYPE` is not specified, DuckDB deduces the type from the path in two steps:

1. If the path begins with a recognized scheme prefix followed by a colon, such as `sqlite:file.db`, `postgres:dbname=postgres`, or `mysql:db=mysql`, the scheme determines the type. The prefix must be at least two characters long and must not be followed by `//`, so URLs such as `https://…` are not treated as type prefixes.
2. Otherwise, DuckDB inspects the file contents. A SQLite header selects the `SQLITE` type, and a DuckDB database file uses the native `DUCKDB` type.

> Warning Passing `TYPE DUCKDB` explicitly fixes the type to native DuckDB storage and disables the path-based deduction described above. If you attach a path that carries a scheme prefix for another engine but also pass `TYPE DUCKDB`, the prefix is ignored and the statement does not have the intended effect.

### Attaching Data Files Directly

A Parquet, CSV, or JSON file can be attached directly, not only a DuckDB database file. This creates a database that exposes the file through two views: one named `file` and one named after the database alias.

```sql
ATTACH 'people.parquet' AS people;
SELECT * FROM people.file;
SELECT * FROM people.people;
```

Both views are defined as `SELECT * FROM '⟨path⟩'`, so the data is read from the file each time a view is queried. Because the views wrap the file rather than a stored table, they are read-only. To change the data, write a new file.

### `ATTACH TO EXTERNAL RESOURCE`

<!-- ref: duckdb/duckdb#23736 duckdb/duckdb-web#7004 -->

> New Attaching external resources was introduced in DuckDB 2.0.0.

`ATTACH TO` attaches the endpoint of an [underlying resource]({% link docs/2.0/resources/overview.md %}#terms) as a database. It has two forms:

```sql
ATTACH TO NEW TEMPORARY EXTERNAL RESOURCE ⟨type⟩ [(⟨create_option⟩ [⟨value⟩], ...)] AS ⟨alias⟩ [(⟨attach_option⟩ [⟨value⟩], ...)];
ATTACH TO EXTERNAL RESOURCE ⟨name⟩ AS ⟨alias⟩ [(⟨attach_option⟩ [⟨value⟩], ...)];
```

> Note `ATTACH TO … EXTERNAL RESOURCE` is refused when [`enable_external_access`]({% link docs/2.0/configuration/overview.md %}#enable_external_access) is `false`. See [Restrictions]({% link docs/2.0/resources/overview.md %}#restrictions).

The alias is required. `⟨type⟩` is the name of a registered external resource type; `⟨name⟩` is the name of a resource registration. Options before `AS` are passed to the create callback of the external resource type; options after it apply to the attached database. An option that the endpoint already sets, such as `READ_ONLY` or `TYPE`, cannot also be given. See [Lifecycle Callbacks]({% link docs/2.0/resources/resource_types.md %}#lifecycle-callbacks).

`ATTACH TO NEW TEMPORARY EXTERNAL RESOURCE` provisions an underlying resource for this attachment, without a resource registration, and [`DETACH`](#detach) tears it down again:

```sql
CREATE MACRO m_create(p) AS TABLE SELECT MAP {'id': 'm1'} AS handle;
CREATE MACRO m_status(h) AS TABLE
    SELECT 'ready' AS state, MAP {'uri': ':memory:', 'attached_db_type': 'duckdb'} AS result;
CREATE MACRO m_destroy(h) AS TABLE SELECT 'gone' AS status;
CALL register_external_resource_type(
    'mem@local',
    kind := 'catalog',
    create_function := 'm_create',
    status_function := 'm_status',
    destroy_function := 'm_destroy'
);
ATTACH TO NEW TEMPORARY EXTERNAL RESOURCE 'mem@local' AS db;
SELECT database_name FROM duckdb_databases() WHERE database_name = 'db';
```

| database_name |
|---------------|
| db            |

`ATTACH TO EXTERNAL RESOURCE` attaches the underlying resource of a resource registration created with [`CREATE EXTERNAL RESOURCE`]({% link docs/2.0/sql/statements/create_external_resource.md %}) or [`REGISTER EXTERNAL RESOURCE`]({% link docs/2.0/sql/statements/register_external_resource.md %}). It calls the status callback with the handle of the resource registration, and attaches the endpoint the status callback reports then; when it reports `failed`, the attachment is refused. `DETACH` leaves the resource registration in place, and [`DESTROY EXTERNAL RESOURCE`]({% link docs/2.0/sql/statements/destroy_external_resource.md %}) tears the underlying resource down and detaches the database:

```sql
CREATE MACRO b_create(p) AS TABLE SELECT MAP {'id': 'b1'} AS handle;
CREATE MACRO b_status(h) AS TABLE
    SELECT 'ready' AS state, MAP {'uri': ':memory:', 'attached_db_type': 'duckdb'} AS result;
CREATE MACRO b_destroy(h) AS TABLE SELECT 'gone' AS status;
CALL register_external_resource_type(
    'mem@local',
    kind := 'catalog',
    create_function := 'b_create',
    status_function := 'b_status',
    destroy_function := 'b_destroy'
);
CREATE EXTERNAL RESOURCE 'mem@local' AS shared;
ATTACH TO EXTERNAL RESOURCE shared AS db;
DETACH db;
SELECT name FROM (SHOW EXTERNAL RESOURCES);
```

| name   |
|--------|
| shared |

## `DETACH`

The `DETACH` statement allows previously attached database files to be closed and detached, releasing any locks held on the database file.

Note that it is not possible to detach from the default database: if you would like to do so, issue the [`USE` statement]({% link docs/2.0/sql/statements/use.md %}) to change the default database to another one. For example, if you are connected to a persistent database, you may change to an in-memory database by issuing:

```sql
ATTACH ':memory:' AS memory_db;
USE memory_db;
```

> Warning Closing the connection, e.g., invoking the [`close()` function in Python]({% link docs/2.0/clients/python/connection.md %}#closing-connections), does not release the locks held on the database files as the file handles are held by the main DuckDB instance (in Python's case, the `duckdb` module).

### `DETACH` Syntax

<div id="rrdiagram2"></div>

## Name Qualification

The fully qualified name of catalog objects contains the _catalog_, the _schema_, and the _name_ of the object. For example:

Attach the database `new_db`:

```sql
ATTACH 'new_db.db';
```

Create the schema `my_schema` in the database `new_db`:

```sql
CREATE SCHEMA new_db.my_schema;
```

Create the table `my_table` in the schema `my_schema`:

```sql
CREATE TABLE new_db.my_schema.my_table (col INTEGER);
```

Refer to the column `col` inside the table `my_table`:

```sql
SELECT new_db.my_schema.my_table.col FROM new_db.my_schema.my_table;
```

Note that often the fully qualified name is not required. When a name is not fully qualified, the system looks for which entries to reference using the _catalog search path_. The default catalog search path includes the system catalog, the temporary catalog, and the initially attached database together with the `main` schema.

Also note the rules on [identifiers and database names in particular]({% link docs/2.0/sql/dialect/keywords_and_identifiers.md %}#database-names).

### Default Database and Schema

When a table is created without any qualifications, the table is created in the default schema of the default database. The default database is the database that is launched when the system is created – and the default schema is `main`.

Create the table `my_table` in the default database:

```sql
CREATE TABLE my_table (col INTEGER);
```

### Changing the Default Database and Schema

The default database and schema can be changed using the `USE` command.

Set the default database schema to `new_db.main`:

```sql
USE new_db;
```

Set the default database schema to `new_db.my_schema`:

```sql
USE new_db.my_schema;
```

### Resolving Conflicts

When providing only a single qualification, the system can interpret this as _either_ a catalog _or_ a schema, as long as there are no conflicts. For example:

```sql
ATTACH 'new_db.db';
CREATE SCHEMA my_schema;
```

Creates the table `new_db.main.tbl`:

```sql
CREATE TABLE new_db.tbl (i INTEGER);
```

Creates the table `default_db.my_schema.tbl`:

```sql
CREATE TABLE my_schema.tbl (i INTEGER);
```

If we create a conflict (i.e., we have both a schema and a catalog with the same name) the system requests that a fully qualified path is used instead:

```sql
CREATE SCHEMA new_db;
CREATE TABLE new_db.tbl (i INTEGER);
```

```console
Binder Error:
Ambiguous reference to catalog or schema "new_db" - use a fully qualified path like "memory.new_db"
```

### Changing the Catalog Search Path

The catalog search path can be adjusted by setting the `search_path` configuration option, which uses a comma-separated list of values that will be on the search path. The following example demonstrates searching in two databases:

```sql
ATTACH ':memory:' AS db1;
ATTACH ':memory:' AS db2;
CREATE table db1.tbl1 (i INTEGER);
CREATE table db2.tbl2 (j INTEGER);
```

Reference the tables using their fully qualified name:

```sql
SELECT * FROM db1.tbl1;
SELECT * FROM db2.tbl2;
```

Or set the search path and reference the tables using their name:

```sql
SET search_path = 'db1,db2';
SELECT * FROM tbl1;
SELECT * FROM tbl2;
```

## Transactional Semantics

When running queries on multiple databases, the system opens separate transactions per database. The transactions are started _lazily_ by default – when a given database is referenced for the first time in a query, a transaction for that database will be started. `SET immediate_transaction_mode = true`{:.language-sql .highlight} can be toggled to change this behavior to eagerly start transactions in all attached databases instead.

While multiple transactions can be active at a time – the system only supports _writing_ to a single attached database in a single transaction. If you try to write to multiple attached databases in a single transaction the following error will be thrown:

```console
Attempting to write to database "db2" in a transaction that has already modified database "db1" -
a single transaction can only write to a single attached database.
```

The reason for this restriction is that the system does not maintain atomicity for transactions across attached databases. Transactions are only atomic _within_ each database file. By restricting the global transaction to write to only a single database file the atomicity guarantees are maintained.
