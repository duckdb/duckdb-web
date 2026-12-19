---
layout: docu
redirect_from:
- /docs/sql/duckdb_table_functions
- /docs/sql/meta/duckdb_table_functions
- /docs/stable/sql/meta/duckdb_table_functions
- /docs/current/sql/meta/duckdb_table_functions
- /docs/lts/sql/meta/duckdb_table_functions
- /docs/preview/sql/meta/duckdb_table_functions
tested: true
title: DuckDB_% Metadata Functions
---

DuckDB offers a collection of table functions that provide metadata about the current database. These functions reside in the `main` schema and their names are prefixed with `duckdb_`.

The resultset returned by a `duckdb_` table function may be used just like an ordinary table or view. For example, you can use a `duckdb_` function call in the `FROM` clause of a `SELECT` statement, and you may refer to the columns of its returned resultset elsewhere in the statement, for example in the `WHERE` clause.

Table functions are still functions, and you should write parentheses after the function name to call it to obtain its returned resultset:

```sql
SELECT * FROM duckdb_settings();
```

Alternatively, you may execute table functions also using the `CALL`-syntax:

```sql
CALL duckdb_settings();
```

In this case too, the parentheses are mandatory.

> For some of the `duckdb_%` functions, there is also an identically named view available, which also resides in the `main` schema. Typically, these views do a `SELECT` on the `duckdb_` table function with the same name, while filtering out those objects that are marked as internal. We mention it here, because if you accidentally omit the parentheses in your `duckdb_` table function call, you might still get a result, but from the identically named view.

Example:

The `duckdb_views()` _table function_ returns all views, including those marked internal:

```sql
SELECT * FROM duckdb_views();
```

The `duckdb_views` _view_ returns views that are not marked as internal:

```sql
SELECT * FROM duckdb_views;
```

## `duckdb_approx_database_count`

The `duckdb_approx_database_count()` function returns the approximate number of database files that are [attached]({% link docs/2.0/sql/statements/attach.md %}) to the DuckDB instance. In-memory databases are not counted.

| Column | Description | Type |
|:-|:---|:-|
| `approx_count` | The approximate number of attached database files. | `UBIGINT` |

## `duckdb_available_metrics`

> New The `duckdb_available_metrics()` function was introduced in DuckDB 2.0.0.

The `duckdb_available_metrics()` function lists the metrics that can be collected by the [profiler]({% link docs/2.0/dev/profiling.md %}), e.g., using the `tracked_metrics` setting.

| Column | Description | Type |
|:-|:---|:-|
| `metric_name` | The name of the metric, e.g., `query.cpu_time`. | `VARCHAR` |
| `metric_type` | The type of the metric's value, e.g., `double`, `uint64`, `string`, or `map`. | `VARCHAR` |
| `description` | Human readable text that describes the metric. | `VARCHAR` |
| `unit` | The unit of the metric, e.g., `seconds` or `rows`. Empty for unitless metrics. | `VARCHAR` |

## `duckdb_columns`

The `duckdb_columns()` function provides metadata about the columns of the [tables]({% link docs/2.0/sql/statements/create_table.md %}) available in the DuckDB instance.

| Column | Description | Type |
|:-|:---|:-|
| `database_name` | The name of the database that contains the column object. | `VARCHAR` |
| `database_oid` | Internal identifier of the database that contains the column object. | `BIGINT` |
| `schema_name` | The SQL name of the schema that contains the table object that defines this column. | `VARCHAR` |
| `schema_oid` | Internal identifier of the schema object that contains the table of the column. | `BIGINT` |
| `table_name` | The SQL name of the table that defines the column. | `VARCHAR` |
| `table_oid` | Internal identifier (name) of the table object that defines the column. | `BIGINT` |
| `column_name` | The SQL name of the column. | `VARCHAR` |
| `column_index` | The unique position of the column within its table. | `INTEGER` |
| `comment` | A comment created by the [`COMMENT ON` statement]({% link docs/2.0/sql/statements/comment_on.md %}). | `VARCHAR` |
| `internal` | `true` if this column is built-in, `false` if it is user-defined. | `BOOLEAN` |
| `column_default` | The default value of the column (expressed in SQL)| `VARCHAR` |
| `is_nullable` | `true` if the column can hold `NULL` values; `false` if the column cannot hold `NULL`-values. | `BOOLEAN` |
| `data_type` | The name of the column data type. | `VARCHAR` |
| `data_type_id` | The internal identifier of the column data type. | `BIGINT` |
| `character_maximum_length` | Always `NULL`. DuckDB [text types]({% link docs/2.0/sql/data_types/text.md %}) do not enforce a value length restriction based on a length type parameter. | `INTEGER` |
| `numeric_precision` | The number of units (in the base indicated by `numeric_precision_radix`) used for storing column values. For integral and approximate numeric types, this is the number of bits. For decimal types, this is the number of digit positions. | `INTEGER` |
| `numeric_precision_radix` | The number-base of the units in the `numeric_precision` column. For integral and approximate numeric types, this is `2`, indicating the precision is expressed as a number of bits. For the `decimal` type this is `10`, indicating the precision is expressed as a number of decimal positions. | `INTEGER` |
| `numeric_scale` | Applicable to `decimal` type. Indicates the maximum number of fractional digits (i.e., the number of digits that may appear after the decimal separator). | `INTEGER` |
| `tags` | A map of string key–value pairs. Available as of DuckDB 2.0.0. | `MAP(VARCHAR, VARCHAR)` |
| `is_generated` | `true` if the column is a [generated column]({% link docs/2.0/sql/statements/create_table.md %}#generated-columns), `false` otherwise. Available as of DuckDB 2.0.0. | `BOOLEAN` |
| `generation_expression` | If the column is a generated column, the expression used to compute it; `NULL` otherwise. Available as of DuckDB 2.0.0. | `VARCHAR` |

The [`information_schema.columns`]({% link docs/2.0/sql/meta/information_schema.md %}#columns-columns) system view provides a more standardized way to obtain metadata about database columns, but the `duckdb_columns` function also returns metadata about DuckDB internal objects. (In fact, `information_schema.columns` is implemented as a query on top of `duckdb_columns()`)

## `duckdb_connection_count`

The `duckdb_connection_count()` function returns the number of open [connections]({% link docs/2.0/connect/overview.md %}) to the DuckDB instance.

| Column | Description | Type |
|:-|:---|:-|
| `count` | The number of open connections. | `UBIGINT` |

## `duckdb_constraints`

The `duckdb_constraints()` function provides metadata about the [constraints]({% link docs/2.0/sql/constraints.md %}) available in the DuckDB instance.

| Column | Description | Type |
|:-|:---|:-|
| `database_name` | The name of the database that contains the constraint. | `VARCHAR` |
| `database_oid` | Internal identifier of the database that contains the constraint. | `BIGINT` |
| `schema_name` | The SQL name of the schema that contains the table on which the constraint is defined. | `VARCHAR` |
| `schema_oid` | Internal identifier of the schema object that contains the table on which the constraint is defined. | `BIGINT` |
| `table_name` | The SQL name of the table on which the constraint is defined. | `VARCHAR` |
| `table_oid` | Internal identifier (name) of the table object on which the constraint is defined. | `BIGINT` |
| `constraint_index` | Indicates the position of the constraint as it appears in its table definition. | `BIGINT` |
| `constraint_type` | Indicates the type of constraint. Applicable values are `CHECK`, `FOREIGN KEY`, `PRIMARY KEY`, `NOT NULL`, `UNIQUE`. | `VARCHAR` |
| `constraint_text` | The definition of the constraint expressed as a SQL-phrase. (Not necessarily a complete or syntactically valid DDL-statement.)| `VARCHAR` |
| `expression` | If constraint is a check constraint, the definition of the condition being checked, otherwise `NULL`. | `VARCHAR` |
| `constraint_column_indexes` | An array of table column indexes referring to the columns that appear in the constraint definition. | `BIGINT[]` |
| `constraint_column_names` | An array of table column names appearing in the constraint definition. | `VARCHAR[]` |
| `constraint_name` | The name of the constraint. | `VARCHAR` |
| `referenced_table` | The table referenced by the constraint. | `VARCHAR` |
| `referenced_column_names` | The column names referenced by the constraint. | `VARCHAR[]` |

The [`information_schema.referential_constraints`]({% link docs/2.0/sql/meta/information_schema.md %}#referential_constraints-referential-constraints) and [`information_schema.table_constraints`]({% link docs/2.0/sql/meta/information_schema.md %}#table_constraints-table-constraints) system views provide a more standardized way to obtain metadata about constraints, but the `duckdb_constraints` function also returns metadata about DuckDB internal objects. (In fact, `information_schema.referential_constraints` and `information_schema.table_constraints` are implemented as a query on top of `duckdb_constraints()`)

## `duckdb_coordinate_systems`

The `duckdb_coordinate_systems()` function lists the available [coordinate reference systems]({% link docs/2.0/sql/data_types/geometry.md %}#how-are-coordinate-reference-systems-stored-in-duckdb) (CRS) for use with the [`GEOMETRY`]({% link docs/2.0/sql/data_types/geometry.md %}) data type.

| Column | Description | Type |
|:-|:---|:-|
| `database_name` | The name of the database that stores the CRS definition. | `VARCHAR` |
| `database_oid` | Internal identifier of the database that stores the CRS definition. | `BIGINT` |
| `schema_name` | The SQL name of the schema that stores the CRS definition. | `VARCHAR` |
| `schema_oid` | Internal identifier of the schema that stores the CRS definition. | `BIGINT` |
| `crs_oid` | Unique internal identifier for the CRS. | `BIGINT` |
| `crs_name` | A unique name that identifies the CRS. (Typically, this value is identical to the `auth_name` and `auth_code`, separated by a colon) | `VARCHAR` |
| `auth_name` | The name of the authority that defined the CRS. | `VARCHAR` |
| `auth_code` | The code that defined the CRS within its authority. | `VARCHAR` |
| `projjson` | The projjson encoding of the CRS. | `VARCHAR` |
| `wkt2_2019` | The Well-Known Text (WKT) representation of the CRS. | `VARCHAR` |

This function lists both built-in CRSs as well as the ones that are installed by extensions (such as the [`SPATIAL`]({% link docs/2.0/core_extensions/spatial/overview.md %}) extension.

## `duckdb_databases`

The `duckdb_databases()` function lists the databases that are accessible from within the current DuckDB process.
Apart from the database associated at startup, the list also includes databases that were [attached]({% link docs/2.0/sql/statements/attach.md %}) later on to the DuckDB process.

| Column | Description | Type |
|:-|:---|:-|
| `database_name` | The name of the database, or the alias if the database was attached using an ALIAS-clause. | `VARCHAR` |
| `database_oid` | The internal identifier of the database. | `BIGINT` |
| `path` | The file path associated with the database. | `VARCHAR` |
| `comment` | A comment created by the [`COMMENT ON` statement]({% link docs/2.0/sql/statements/comment_on.md %}). | `VARCHAR` |
| `tags` | A map of string key–value pairs. | `MAP(VARCHAR, VARCHAR)` |
| `internal` | `true` indicates a system or built-in database. `false` indicates a user-defined database. | `BOOLEAN` |
| `type` | The type indicates the type of RDBMS implemented by the attached database. For DuckDB databases, that value is `duckdb`. | `VARCHAR` |
| `readonly` | Denotes whether the database is read-only. | `BOOLEAN` |
| `encrypted` | `true` if the database file is [encrypted]({% link docs/2.0/sql/statements/attach.md %}#database-encryption), `false` otherwise. | `BOOLEAN` |
| `cipher` | The cipher the database file is encrypted with (`CBC`, `CTR`, or `GCM`), or `NULL`. | `VARCHAR` |
| `options` | The options used in the `ATTACH` statement, as a map of option names to their string values. | `MAP(VARCHAR, VARCHAR)` |

## `duckdb_dependencies`

The `duckdb_dependencies()` function provides metadata about the [dependencies]({% link docs/2.0/sql/statements/drop.md %}#dependencies-of-dropped-objects) between the objects in the DuckDB instance.

| Column | Description | Type |
|:--|:------|:-|
| `classid` | Always 0| `BIGINT` |
| `objid` | The internal id of the object. | `BIGINT` |
| `objsubid` | Always 0| `INTEGER` |
| `refclassid` | Always 0| `BIGINT` |
| `refobjid` | The internal id of the dependent object. | `BIGINT` |
| `refobjsubid` | Always 0| `INTEGER` |
| `deptype` | The type of dependency. Either regular (n) or automatic (a). | `VARCHAR` |

## `duckdb_dialects`

> New The `duckdb_dialects()` function was introduced in DuckDB 2.0.0.

The `duckdb_dialects()` function lists the SQL dialects that are registered in the DuckDB instance, e.g., by extensions. The [`current_dialect` setting]({% link docs/2.0/configuration/overview.md %}#local-configuration-options) selects the dialect that the parser uses.

| Column | Description | Type |
|:-|:---|:-|
| `dialect_name` | The name of the dialect. | `VARCHAR` |

## `duckdb_eviction_queues`

> New The `duckdb_eviction_queues()` function was introduced in DuckDB 2.0.0.

The `duckdb_eviction_queues()` function lists the eviction queues of the buffer manager: the queues of buffers that DuckDB can evict from memory, e.g., by [spilling them to disk]({% link docs/2.0/guides/performance/how_to_tune_workloads.md %}#spilling-to-disk). Each queue type has one or more queues.

| Column | Description | Type |
|:-|:---|:-|
| `queue_index` | The position of the queue, counted over all queue types, starting at 0. | `BIGINT` |
| `queue_type` | The kind of buffers the queue holds: `BLOCK_AND_EXTERNAL_FILE`, `MANAGED_BUFFER`, or `TINY_BUFFER`. | `VARCHAR` |
| `approximate_size` | The approximate number of entries in the queue. | `BIGINT` |
| `dead_nodes` | The number of entries in the queue that no longer refer to a buffer that can be evicted. | `BIGINT` |
| `total_insertions` | The number of entries that have been inserted into the queue. | `BIGINT` |

## `duckdb_extension_repositories`

> New The `duckdb_extension_repositories()` function was introduced in DuckDB 2.0.0.

The `duckdb_extension_repositories()` function provides metadata about the [extension repositories]({% link docs/2.0/extensions/extension_repositories.md %}) known to the DuckDB instance, including the built-in ones (e.g., `core`, `core_nightly`, and `community`) and those created with `CREATE EXTENSION REPOSITORY`.

| Column | Description | Type |
|:-|:---|:-|
| `repository_name` | The name of the repository. | `VARCHAR` |
| `prefix` | The URL prefix (or path) from which extensions are installed. | `VARCHAR` |
| `type` | The type of the repository: `CORE`, `COMMUNITY`, or `USER_PROVIDED`. | `VARCHAR` |
| `key_fingerprints` | The SHA-256 fingerprints of the public keys pinned for the repository. `NULL` for built-in repositories. | `VARCHAR[]` |
| `public_keys` | The public keys pinned for the repository. `NULL` for built-in repositories. | `VARCHAR[]` |
| `host` | The host name of the extension repository. If the extension repository was registered by its host name, with `CREATE EXTENSION REPOSITORY ⟨host_name⟩`, this is the host name given in that statement. If the extension repository was registered with a `PREFIX` clause, or is a built-in extension repository, `host` is `NULL`. Available as of DuckDB 2.0.1. | `VARCHAR` |

## `duckdb_extensions`

The `duckdb_extensions()` function provides metadata about the [extensions]({% link docs/2.0/extensions/overview.md %}) available in the DuckDB instance.

An extension that is installed from more than one repository has one row per repository, so the same `extension_name` can appear multiple times with a different `installed_from`.

| Column | Description | Type |
|:--|:------|:-|
| `extension_name` | The name of the extension. | `VARCHAR` |
| `loaded` | `true` if the extension is loaded, `false` if it's not loaded. | `BOOLEAN` |
| `installed` | `true` if the extension is installed, `false` if it's not installed. | `BOOLEAN` |
| `install_path` | `(BUILT-IN)` if the extension is built-in, otherwise, the filesystem path where the binary that implements the extension resides. | `VARCHAR` |
| `description` | Human readable text that describes the extension's functionality. | `VARCHAR` |
| `aliases` | List of alternative names for this extension. | `VARCHAR[]` |
| `extension_version` | The version of the extension (`vX.Y.Z` for stable versions and 6-character hash for unstable versions). | `VARCHAR` |
| `install_mode` | The installation mode that was used to install the extension: `UNKNOWN`, `REPOSITORY`, `CUSTOM_PATH`, `STATICALLY_LINKED`, `NOT_INSTALLED`, `NULL`. | `VARCHAR` |
| `installed_from` | Name of the extension repository the extension was installed from, e.g., `community` or `core_nightly`. The empty string denotes the `core` extension repository. For extensions from a [custom extension repository]({% link docs/2.0/extensions/extension_repositories.md %}#using-an-extension-repository), this is the name of the extension repository. | `VARCHAR` |
| `signature_key_fingerprint` | The SHA-256 fingerprint of the public key that verified the extension when it was installed. `NULL` if no fingerprint is available, e.g., for built-in extensions. Available as of DuckDB 2.0.0. | `VARCHAR` |

## `duckdb_external_file_cache`

The `duckdb_external_file_cache()` function lists the contents of the [external file cache]({% link docs/2.0/guides/performance/how_to_tune_workloads.md %}#caching), which holds data that DuckDB has read from remote files. Each row is a cached range of a file.

| Column | Description | Type |
|:-|:---|:-|
| `path` | The path of the cached file. | `VARCHAR` |
| `nr_bytes` | The number of bytes in the cached range. | `BIGINT` |
| `location` | The position in the file where the cached range starts. | `BIGINT` |
| `loaded` | `true` if the cached range is in memory. | `BOOLEAN` |
| `spilled` | `true` if the cached range has been spilled to disk. Available as of DuckDB 2.0.0. | `BOOLEAN` |

## `duckdb_external_resource_types`

<!-- ref: duckdb/duckdb#23731 duckdb/duckdb-web#7003 -->

> New The `duckdb_external_resource_types()` function was introduced in DuckDB 2.0.0.

The `duckdb_external_resource_types()` function lists the registered [external resource types]({% link docs/2.0/resources/resource_types.md %}). [`SHOW EXTERNAL RESOURCE TYPES`]({% link docs/2.0/sql/statements/show.md %}#show-external-resource-types-statement) returns the same rows.

| Column | Description | Type |
|:-|:---|:-|
| `name` | The name of the external resource type. | `VARCHAR` |
| `kind` | The [kind]({% link docs/2.0/resources/resource_types.md %}#external-resource-type-kinds) of the external resource type, e.g., `catalog`. | `VARCHAR` |
| `create_function` | The name of the create callback. | `VARCHAR` |
| `status_function` | The name of the status callback, `NULL` if not set. | `VARCHAR` |
| `destroy_function` | The name of the destroy callback, `NULL` if not set. | `VARCHAR` |
| `resolve_function` | The name of the resolve callback, `NULL` if not set. | `VARCHAR` |
| `list_function` | The name of the list callback, `NULL` if not set. | `VARCHAR` |
| `origin` | `user` for an external resource type registered by calling [`register_external_resource_type`]({% link docs/2.0/resources/resource_types.md %}#register_external_resource_type), `extension` for one registered by an extension. | `VARCHAR` |

```sql
CREATE MACRO bucket_create(p) AS TABLE SELECT MAP {'bucket': 'scratch'} AS handle;
CREATE MACRO bucket_destroy(h) AS TABLE SELECT 'gone' AS status;
CALL register_external_resource_type(
    'scratch_bucket',
    kind := 'storage',
    create_function := 'bucket_create',
    destroy_function := 'bucket_destroy'
);
SELECT name, kind, create_function, destroy_function, origin FROM duckdb_external_resource_types();
```

| name           | kind    | create_function | destroy_function | origin |
|----------------|---------|-----------------|------------------|--------|
| scratch_bucket | storage | bucket_create   | bucket_destroy   | user   |

## `duckdb_external_resources`

<!-- ref: duckdb/duckdb#23731 duckdb/duckdb-web#7003 duckdb/duckdb#28398 duckdb/duckdb-web#7677 -->

> New The `duckdb_external_resources()` function was introduced in DuckDB 2.0.0.

The `duckdb_external_resources()` function lists the [resource registrations]({% link docs/2.0/resources/resource_registrations.md %}) of the DuckDB instance. With `discover := true`, it also lists the underlying resources that the list callbacks of the external resource types report (see [Discovery]({% link docs/2.0/resources/resource_registrations.md %}#discovery)). Since DuckDB 2.0.1, `type := ⟨type⟩` limits the listing to one external resource type. [`SHOW [ALL] EXTERNAL RESOURCES`]({% link docs/2.0/sql/statements/show.md %}#show-external-resources-statement) is a query over this function.

Parameters:

| Parameter | Description | Type | Mandatory |
|:-|:---|:-|:-|
| `discover` | When `true`, also lists the underlying resources that the list callbacks report. | `BOOLEAN` | |
| `type` | Limits the listing to the external resource type with this name. Available as of DuckDB 2.0.1. | `VARCHAR` | |

Both parameters are given by name, as in `duckdb_external_resources(discover := true)`.

Columns:

| Column | Description | Type |
|:-|:---|:-|
| `name` | For a resource registration, its name; for an underlying resource reported by a list callback, the provider's name for it. | `VARCHAR` |
| `type` | The name of the external resource type. | `VARCHAR` |
| `managed` | `true` for a resource registration, `false` for an underlying resource reported by a list callback. | `BOOLEAN` |
| `state` | The state that the list callback reported; `NULL` for a resource registration. | `VARCHAR` |
| `reference` | The reference that the list callback reported; `NULL` for a resource registration. | `VARCHAR` |
| `uri` | The `uri` of the endpoint that the status callback reported when the resource registration was created. | `VARCHAR` |
| `attached_db_type` | The `attached_db_type` of that endpoint. | `VARCHAR` |
| `handle` | The handle of the underlying resource. | `MAP(VARCHAR, VARCHAR)` |

```sql
CALL register_external_resource(
    'mock@local',
    'r1',
    MAP {'id': 'abc'},
    uri := 'quack:localhost:9494',
    attached_db_type := 'quack'
);
SELECT name, type, managed, uri, attached_db_type, handle FROM duckdb_external_resources();
```

| name | type       | managed | uri                  | attached_db_type | handle   |
|------|------------|---------|----------------------|------------------|----------|
| r1   | mock@local | true    | quack:localhost:9494 | quack            | {id=abc} |

## `duckdb_functions`

The `duckdb_functions()` function provides metadata about the [functions]({% link docs/2.0/sql/functions/overview.md %}) (including macros) available in the DuckDB instance.

| Column | Description | Type |
|:-|:---|:-|
| `database_name` | The name of the database that contains this function. | `VARCHAR` |
| `database_oid` | Internal identifier of the database containing the function. | `VARCHAR` |
| `schema_name` | The SQL name of the schema where the function resides. | `VARCHAR` |
| `function_name` | The SQL name of the function. | `VARCHAR` |
| `alias_of` | The name of the function this is an alias of, or `NULL` if this is not an alias. | `VARCHAR` |
| `function_type` | The function kind. Value is one of: `table`, `scalar`, `aggregate`, `window`, `pragma`, `macro`, `table_macro` | `VARCHAR` |
| `description` | Description of this function, or `NULL` if none is registered. | `VARCHAR` |
| `comment` | A comment created by the [`COMMENT ON` statement]({% link docs/2.0/sql/statements/comment_on.md %}). | `VARCHAR` |
| `tags` | A map of string key–value pairs. | `MAP(VARCHAR, VARCHAR)` |
| `return_type` | The logical data type name of the returned value. Applicable for scalar and aggregate functions. | `VARCHAR` |
| `parameters` | If the function has parameters, the list of parameter names. | `VARCHAR[]` |
| `parameter_types` | If the function has parameters, a list of logical data type names corresponding to the parameter list. | `VARCHAR[]` |
| `varargs` | The name of the data type in case the function has a variable number of arguments, or `NULL` if the function does not have a variable number of arguments. | `VARCHAR` |
| `macro_definition` | If this is a [macro]({% link docs/2.0/sql/statements/create_macro.md %}), the SQL expression that defines it. | `VARCHAR` |
| `has_side_effects` | `false` if this is a pure function. `true` if this function changes the database state (like sequence functions `nextval()` and `curval()`). | `BOOLEAN` |
| `internal` | `true` if the function is built-in (defined by DuckDB or an extension), `false` if it was defined using the [`CREATE MACRO` statement]({% link docs/2.0/sql/statements/create_macro.md %}). | `BOOLEAN` |
| `extension_name` | The name of the extension that provides this function, or `NULL` if none. Available as of DuckDB 2.0.0. | `VARCHAR` |
| `function_oid` | The internal identifier for this function. | `BIGINT` |
| `examples` | Examples of using the function. Used to generate the documentation. | `VARCHAR[]` |
| `stability` | The stability of the function (`CONSISTENT`, `VOLATILE`, `CONSISTENT_WITHIN_QUERY`, or `NULL`) | `VARCHAR` |
| `categories` | Categories of the function. Used to generate the documentation. | `VARCHAR[]` |

## `duckdb_grammar_extensions`

> New The `duckdb_grammar_extensions()` function was introduced in DuckDB 2.0.0.

The `duckdb_grammar_extensions()` function lists the extensions to the SQL grammar of the [PEG parser]({% link docs/2.0/sql/peg_parser.md %}) that are currently registered, e.g., by extensions.

| Column | Description | Type |
|:-|:---|:-|
| `name` | The name of the grammar extension. | `VARCHAR` |
| `description` | Human readable text that describes the grammar extension. | `VARCHAR` |
| `active` | `true` if the grammar extension is active in the current connection, `false` otherwise. Available as of DuckDB 2.0.1. | `BOOLEAN` |

## `duckdb_indexes`

The `duckdb_indexes()` function provides metadata about secondary [indexes]({% link docs/2.0/sql/indexes.md %}) available in the DuckDB instance.

| Column | Description | Type |
|:-|:---|:-|
| `database_name` | The name of the database that contains this index. | `VARCHAR` |
| `database_oid` | Internal identifier of the database containing the index. | `BIGINT` |
| `schema_name` | The SQL name of the schema that contains the table with the secondary index. | `VARCHAR` |
| `schema_oid` | Internal identifier of the schema object. | `BIGINT` |
| `index_name` | The SQL name of this secondary index. | `VARCHAR` |
| `index_oid` | The object identifier of this index. | `BIGINT` |
| `table_name` | The name of the table with the index. | `VARCHAR` |
| `table_oid` | Internal identifier (name) of the table object. | `BIGINT` |
| `comment` | A comment created by the [`COMMENT ON` statement]({% link docs/2.0/sql/statements/comment_on.md %}). | `VARCHAR` |
| `tags` | A map of string key–value pairs. | `MAP(VARCHAR, VARCHAR)` |
| `is_unique` | `true` if the index was created with the `UNIQUE` modifier, `false` if it was not. | `BOOLEAN` |
| `is_primary` | Always `false`. | `BOOLEAN` |
| `expressions` | Always `NULL`. | `VARCHAR` |
| `sql` | The definition of the index, expressed as a `CREATE INDEX` SQL statement. | `VARCHAR` |

Note that `duckdb_indexes` only provides metadata about secondary indexes, i.e., those indexes created by explicit [`CREATE INDEX`]({% link docs/2.0/sql/statements/create_index.md %}#create-index) statements. Primary keys, foreign keys, and `UNIQUE` constraints are maintained using indexes, but their details are included in the `duckdb_constraints()` function.

## `duckdb_keywords`

The `duckdb_keywords()` function provides metadata about DuckDB's [keywords]({% link docs/2.0/sql/dialect/keywords_and_identifiers.md %}) and reserved words.

| Column | Description | Type |
|:-|:---|:-|
| `keyword_name` | The keyword. | `VARCHAR` |
| `keyword_category` | The category of the keyword: `reserved` (cannot be used as an identifier without quoting), `unreserved` (can be used as an identifier), `column_name` (usable as a column name but not as a type or function name), or `type_function` (usable as a type or function name but not as a column name). See [Keywords and Identifiers]({% link docs/2.0/sql/dialect/keywords_and_identifiers.md %}). | `VARCHAR` |

## `duckdb_live_query_metrics`

> New The `duckdb_live_query_metrics()` function was introduced in DuckDB 2.0.1.

The `duckdb_live_query_metrics()` function lists, per connection, the current values of the [profiling metrics]({% link docs/2.0/dev/profiling.md %}#metrics) of the query that the connection is running, or of its most recent query if it is idle.

| Column | Description | Type |
|:-|:---|:-|
| `connection_id` | The identifier of the connection. | `UBIGINT` |
| `metric_name` | The name of the metric, e.g., `query.cpu_time`. | `VARCHAR` |
| `metric_value` | The current value of the metric. | `VARIANT` |

## `duckdb_log_contexts`

The `duckdb_log_contexts()` function provides information on the contexts of DuckDB [log entries]({% link docs/2.0/operations_manual/logging/overview.md %}).

| Column | Description | Type |
|:-|:---|:-|
| `context_id` | The identifier of the context. The `context_id` column in the [`duckdb_logs`](#duckdb_logs) table is a foreign key that points to this column. | `UBIGINT` |
| `scope` | The scope of the context (`connection`, `database`, or `file_opener`). | `VARCHAR` |
| `connection_id` | The identifier of the connection. | `UBIGINT` |
| `transaction_id` | The identifier of the transaction. | `UBIGINT` |
| `query_id` | The identifier of the query. | `UBIGINT` |
| `thread_id` | The identifier of the thread. | `UBIGINT` |

## `duckdb_log_types`

The `duckdb_log_types()` function lists the log types registered in the current instance, including types registered by loaded extensions.
This function is available in development builds containing [duckdb/duckdb#29639](https://github.com/duckdb/duckdb/pull/29639).

| Column | Description | Type |
|:-------|:------------|:-----|
| `name` | Name accepted by `enable_logging`. The default log type has an empty name. | `VARCHAR` |
| `level` | Log level of the registered type. | `VARCHAR` |
| `is_structured` | Whether the type produces structured log messages. | `BOOLEAN` |
| `extension_name` | Name under which the registering extension was loaded, or `NULL` for built-in types. | `VARCHAR` |

## `duckdb_logs`

The `duckdb_logs()` function returns a table of DuckDB [log entries]({% link docs/2.0/operations_manual/logging/overview.md %}).

Parameters:

| Parameter | Description | Type | Mandatory |
|:-|:---|:-|:-|
| `denormalized_table` | When `true`, adds the columns of the log context to each entry. | `BOOLEAN` | |

`denormalized_table` is given by name, as in `duckdb_logs(denormalized_table := true)`.

Columns:

| Column | Description | Type |
|:-|:---|:-|
| `context_id` | The identifier of the context of the log entry. Foreign key to the [`duckdb_log_contexts`](#duckdb_log_contexts) table. | `UBIGINT` |
| `timestamp` | The timestamp of the log entry. | `TIMESTAMP WITH TIME ZONE` |
| `type` | The type of the log entry. | `VARCHAR` |
| `log_level` | The level of the log entry (`TRACE`, `DEBUG`, `INFO`, `WARN`, `ERROR`, or `FATAL`). | `VARCHAR` |
| `message` | The message of the log entry. | `VARCHAR` |

With `denormalized_table := true`, the columns `scope`, `connection_id`, `transaction_id`, `query_id`, and `thread_id` of [`duckdb_log_contexts`](#duckdb_log_contexts) follow `context_id`; see [Normalized vs. Denormalized Logging]({% link docs/2.0/operations_manual/logging/overview.md %}#normalized-vs-denormalized-logging).

See also: [`duckdb_logs_parsed()`](#duckdb_logs_parsed).

## `duckdb_logs_parsed`

The `duckdb_logs_parsed()` function returns the [log entries]({% link docs/2.0/operations_manual/logging/overview.md %}#structured-logging) of one log type, with the message of each entry parsed into columns.

The `duckdb_logs_parsed()` function is a table macro based on [`duckdb_logs()`](#duckdb_logs).

Parameters:

| Parameter | Description | Type | Mandatory |
|:-|:---|:-|:-|
| `log_type` | The log type, e.g., `FileSystem`, compared with `type` case-insensitively. Determines the columns that replace `message`. | `VARCHAR` | `true` |

`log_type` is given by position or by name, as in `duckdb_logs_parsed('FileSystem')`.

Columns:

| Column | Description | Type |
|:-|:---|:-|
| `context_id` | The identifier of the context of the log entry. | `UBIGINT` |
| `scope` | The scope of the context (`connection`, `database`, or `file_opener`). | `VARCHAR` |
| `connection_id` | The identifier of the connection. | `UBIGINT` |
| `transaction_id` | The identifier of the transaction. | `UBIGINT` |
| `query_id` | The identifier of the query. | `UBIGINT` |
| `thread_id` | The identifier of the thread. | `UBIGINT` |
| `timestamp` | The timestamp of the log entry. | `TIMESTAMP WITH TIME ZONE` |
| `type` | The type of the log entry. | `VARCHAR` |
| `log_level` | The level of the log entry. | `VARCHAR` |

The columns after `log_level` are the fields of the message of the log type given by `log_type`; see [Structured Logging]({% link docs/2.0/operations_manual/logging/overview.md %}#structured-logging).

## `duckdb_memory`

The `duckdb_memory()` function provides metadata about the memory use of DuckDB's buffer manager, including the data it has [spilled to disk]({% link docs/2.0/guides/performance/how_to_tune_workloads.md %}#spilling-to-disk).

| Column | Description | Type |
|:-|:---|:-|
| `tag` | The memory tag. It has one of the following values: `BASE_TABLE`, `HASH_TABLE`, `PARQUET_READER`, `CSV_READER`, `ORDER_BY`, `ART_INDEX`, `COLUMN_DATA`, `METADATA`, `OVERFLOW_STRINGS`, `IN_MEMORY_TABLE`, `ALLOCATOR`, `EXTENSION`. | `VARCHAR` |
| `memory_usage_bytes` | The memory used (in bytes). | `BIGINT` |
| `temporary_storage_bytes` | The disk storage used (in bytes). | `BIGINT` |

## `duckdb_optimizers`

The `duckdb_optimizers()` function provides metadata about the optimization rules (e.g., `expression_rewriter`, `filter_pushdown`) available in the DuckDB instance.
These can be selectively turned off using [`PRAGMA disabled_optimizers`]({% link docs/2.0/configuration/pragmas.md %}#selectively-disabling-optimizers).

| Column | Description | Type |
|:-|:---|:-|
| `name` | The name of the optimization rule. | `VARCHAR` |

## `duckdb_prepared_statements`

The `duckdb_prepared_statements()` function provides metadata about the [prepared statements]({% link docs/2.0/sql/query_syntax/prepared_statements.md %}) that exist in the current DuckDB session.

| Column | Description | Type |
|:-|:---|:-|
| `name` | The name of the prepared statement. | `VARCHAR` |
| `statement` | The SQL statement. | `VARCHAR` |
| `parameter_types` | The expected parameter types for the statement's parameters. Currently returns `UNKNOWN` for all parameters. | `VARCHAR[]` |
| `result_types` | The types of the columns in the table returned by the prepared statement. | `VARCHAR[]` |

## `duckdb_profiling_settings`

The `duckdb_profiling_settings()` function returns the current settings of the [profiler]({% link docs/2.0/dev/profiling.md %}).

The `duckdb_profiling_settings()` function is a table macro based on [`duckdb_settings()`](#duckdb_settings).

| Column | Description | Type |
|:-|:---|:-|
| `name` | The name of the profiling setting. | `VARCHAR` |
| `value` | The current value of the setting. | `VARCHAR` |
| `description` | A description of the setting. | `VARCHAR` |

## `duckdb_schemas`

The `duckdb_schemas()` function provides metadata about the [schemas]({% link docs/2.0/sql/statements/create_schema.md %}) available in the DuckDB instance.

| Column | Description | Type |
|:-|:---|:-|
| `oid` | Internal identifier of the schema object. | `BIGINT` |
| `database_name` | The name of the database that contains this schema. | `VARCHAR` |
| `database_oid` | Internal identifier of the database containing the schema. | `BIGINT` |
| `schema_name` | The SQL name of the schema. | `VARCHAR` |
| `comment` | A comment created by the [`COMMENT ON` statement]({% link docs/2.0/sql/statements/comment_on.md %}). | `VARCHAR` |
| `tags` | A map of string key–value pairs. | `MAP(VARCHAR, VARCHAR)` |
| `internal` | `true` if this is an internal (built-in) schema, `false` if this is a user-defined schema. | `BOOLEAN` |
| `sql` | Always `NULL`| `VARCHAR` |
| `parent_schema` | The name of the parent schema for a [nested schema]({% link docs/2.0/sql/statements/create_schema.md %}#nested-schemas), or `NULL`. Available as of DuckDB 2.0.0. | `VARCHAR` |
| `parent_schema_oid` | Internal identifier of the parent schema, or `NULL`. Available as of DuckDB 2.0.0. | `BIGINT` |

The [`information_schema.schemata`]({% link docs/2.0/sql/meta/information_schema.md %}#schemata-database-catalog-and-schema) system view provides a more standardized way to obtain metadata about database schemas.

## `duckdb_secret_type_parameters`

> New The `duckdb_secret_type_parameters()` function was introduced in DuckDB 2.0.0.

The `duckdb_secret_type_parameters()` function lists the parameters that each [secret type]({% link docs/2.0/configuration/secrets_manager.md %}#types-of-secrets) and [secret provider]({% link docs/2.0/configuration/secrets_manager.md %}#secret-providers) accepts.

| Column | Description | Type |
|:-|:---|:-|
| `type` | The name of the secret type, e.g., `s3`. | `VARCHAR` |
| `provider` | The secret provider, e.g., `config`. | `VARCHAR` |
| `name` | The name of the parameter. | `VARCHAR` |
| `parameter_type` | The data type of the parameter. | `VARCHAR` |
| `description` | A description of the parameter. Currently always `NULL`. | `VARCHAR` |

## `duckdb_secret_types`

The `duckdb_secret_types()` function lists the [secret types]({% link docs/2.0/configuration/secrets_manager.md %}#types-of-secrets) that are supported in the current DuckDB session.

| Column | Description | Type |
|:-|:---|:-|
| `type` | The name of the secret type, e.g., `s3`. | `VARCHAR` |
| `default_provider` | The default secret provider, e.g., `config`. | `VARCHAR` |
| `extension` | The extension that registered the secret type, e.g., `aws`. | `VARCHAR` |

## `duckdb_secrets`

The `duckdb_secrets()` function provides metadata about the [secrets]({% link docs/2.0/configuration/secrets_manager.md %}) available in the DuckDB instance.

Parameters:

| Parameter | Description | Type | Mandatory |
|:-|:---|:-|:-|
| `redact` | When `false`, `secret_string` shows the secret without redaction; this needs the `allow_unredacted_secrets` setting. The default is `true`. | `BOOLEAN` | |

`redact` is given by name, as in `duckdb_secrets(redact := false)`.

Columns:

| Column | Description | Type |
|:-|:---|:-|
| `name` | The name of the secret. | `VARCHAR` |
| `type` | The type of the secret, e.g., `S3`, `GCS`, `R2`, `AZURE`. | `VARCHAR` |
| `provider` | The provider of the secret. | `VARCHAR` |
| `persistent` | Denotes whether the secret is persistent. | `BOOLEAN` |
| `storage` | The backend for storing the secret. | `VARCHAR` |
| `scope` | The scope of the secret. | `VARCHAR[]` |
| `secret_string` | Returns the content of the secret as a string. Sensitive pieces of information, e.g., the access key, are redacted. | `VARCHAR` |

## `duckdb_sequences`

The `duckdb_sequences()` function provides metadata about the [sequences]({% link docs/2.0/sql/statements/create_sequence.md %}) available in the DuckDB instance.

| Column | Description | Type |
|:-|:---|:-|
| `database_name` | The name of the database that contains this sequence | `VARCHAR` |
| `database_oid` | Internal identifier of the database containing the sequence. | `BIGINT` |
| `schema_name` | The SQL name of the schema that contains the sequence object. | `VARCHAR` |
| `schema_oid` | Internal identifier of the schema object that contains the sequence object. | `BIGINT` |
| `sequence_name` | The SQL name that identifies the sequence within the schema. | `VARCHAR` |
| `sequence_oid` | The internal identifier of this sequence object. | `BIGINT` |
| `comment` | A comment created by the [`COMMENT ON` statement]({% link docs/2.0/sql/statements/comment_on.md %}). | `VARCHAR` |
| `tags` | A map of string key–value pairs. | `MAP(VARCHAR, VARCHAR)` |
| `temporary` | Whether this sequence is temporary. Temporary sequences are transient and only visible within the current connection. | `BOOLEAN` |
| `start_value` | The initial value of the sequence. This value will be returned when `nextval()` is called for the very first time on this sequence. | `BIGINT` |
| `min_value` | The minimum value of the sequence. | `BIGINT` |
| `max_value` | The maximum value of the sequence. | `BIGINT` |
| `increment_by` | The value that is added to the current value of the sequence to draw the next value from the sequence. | `BIGINT` |
| `cycle` | Whether the sequence should start over when drawing the next value would result in a value outside the range. | `BOOLEAN` |
| `last_value` | The last value drawn from the sequence using `nextval(...)`, or `NULL` if no value was ever drawn. | `BIGINT` |
| `sql` | The definition of this object, expressed as SQL DDL-statement. | `VARCHAR` |

Attributes like `temporary`, `start_value` etc. correspond to the various options available in the [`CREATE SEQUENCE`]({% link docs/2.0/sql/statements/create_sequence.md %}) statement and are documented there in full. Note that the attributes will always be filled out in the `duckdb_sequences` resultset, even if they were not explicitly specified in the `CREATE SEQUENCE` statement.

> 1. The `last_value` column contains the last value that was drawn from the sequence, or `NULL` if a value was never drawn from the sequence.
>
> 2. If the sequence cycles, then the sequence will start over from the boundary of its range, not necessarily from the value specified as start value.

## `duckdb_settings`

The `duckdb_settings()` function provides metadata about the [settings]({% link docs/2.0/configuration/overview.md %}) available in the DuckDB instance.

Parameters:

| Parameter | Description | Type | Mandatory |
|:-|:---|:-|:-|
| `debug` | When `true`, returns the debug settings instead of the regular ones. Available as of DuckDB 2.0.0. | `BOOLEAN` | |
| `deprecated` | When `true`, returns the deprecated settings instead of the regular ones. Available as of DuckDB 2.0.0. | `BOOLEAN` | |
| `include_all` | When `true`, returns every setting. Cannot be combined with `debug` or `deprecated`. Available as of DuckDB 2.0.0. | `BOOLEAN` | |

All parameters are given by name, as in `duckdb_settings(include_all := true)`.

Columns:

| Column | Description | Type |
|:-|:---|:-|
| `name` | Name of the setting. | `VARCHAR` |
| `value` | Current value of the setting. | `VARCHAR` |
| `description` | A description of the setting. | `VARCHAR` |
| `input_type` | The logical data type of the setting's value. | `VARCHAR` |
| `scope` | The scope of the setting (`LOCAL` or `GLOBAL`). | `VARCHAR` |
| `aliases` | The other names of the setting. Each alias also has a row of its own, with an empty `aliases` list. | `VARCHAR[]` |
| `typed_value` | The current value of the setting, with the setting's own data type. Available as of DuckDB 2.0.0. | `VARIANT` |

By default, `duckdb_settings()` returns only regular settings and omits debug-only and deprecated ones. The `debug` and `deprecated` parameters select which category to return instead: for example, `duckdb_settings(deprecated := true)` returns the deprecated settings and `duckdb_settings(debug := true)` returns the debug settings. To return every setting, pass `include_all := true`, which cannot be combined with the other two parameters:

```sql
SELECT * FROM duckdb_settings(include_all := true);
```

The various settings are described in the [configuration page]({% link docs/2.0/configuration/overview.md %}).

See also: [`duckdb_profiling_settings()`](#duckdb_profiling_settings).

## `duckdb_table_sample`

The `duckdb_table_sample()` function returns the [reservoir sample]({% link docs/2.0/sql/query_syntax/samples.md %}) of the rows of a table that DuckDB keeps as part of the table's statistics.

Parameters:

| Parameter | Description | Type | Mandatory |
|:-|:---|:-|:-|
| `table_name` | The name of the table, optionally qualified with its schema and database. | `VARCHAR` | `true` |

`table_name` is given by position, as in `duckdb_table_sample('my_table')`.

Columns:

The result has the columns of the table named by `table_name`, with their names and types.

## `duckdb_tables`

The `duckdb_tables()` function provides metadata about the [base tables]({% link docs/2.0/sql/statements/create_table.md %}) available in the DuckDB instance.

| Column | Description | Type |
|:-|:---|:-|
| `database_name` | The name of the database that contains this table | `VARCHAR` |
| `database_oid` | Internal identifier of the database containing the table. | `BIGINT` |
| `schema_name` | The SQL name of the schema that contains the base table. | `VARCHAR` |
| `schema_oid` | Internal identifier of the schema object that contains the base table. | `BIGINT` |
| `table_name` | The SQL name of the base table. | `VARCHAR` |
| `table_oid` | Internal identifier of the base table object. | `BIGINT` |
| `comment` | A comment created by the [`COMMENT ON` statement]({% link docs/2.0/sql/statements/comment_on.md %}). | `VARCHAR` |
| `tags` | A map of string key–value pairs. | `MAP(VARCHAR, VARCHAR)` |
| `internal` | `false` if this is a user-defined table. | `BOOLEAN` |
| `temporary` | Whether this is a temporary table. Temporary tables are not persisted and only visible within the current connection. | `BOOLEAN` |
| `has_primary_key` | `true` if this table object defines a `PRIMARY KEY`. | `BOOLEAN` |
| `estimated_size` | The estimated number of rows in the table. | `BIGINT` |
| `column_count` | The number of columns defined by this object. | `BIGINT` |
| `index_count` | The number of indexes associated with this table. This number includes all secondary indexes, as well as internal indexes generated to maintain `PRIMARY KEY` and/or `UNIQUE` constraints. | `BIGINT` |
| `check_constraint_count` | The number of check constraints active on columns within the table. | `BIGINT` |
| `sql` | The definition of this object, expressed as SQL [`CREATE TABLE`-statement]({% link docs/2.0/sql/statements/create_table.md %}). | `VARCHAR` |

The [`information_schema.tables`]({% link docs/2.0/sql/meta/information_schema.md %}#tables-tables-and-views) system view provides a more standardized way to obtain metadata about database tables that also includes views. But the resultset returned by `duckdb_tables` contains a few columns that are not included in `information_schema.tables`.

## `duckdb_temporary_files`

The `duckdb_temporary_files()` function provides metadata about the temporary files DuckDB has written to disk, to [offload data from memory]({% link docs/2.0/guides/performance/how_to_tune_workloads.md %}#spilling-to-disk). This function mostly exists for debugging and testing purposes.

| Column | Description | Type |
|:-|:---|:-|
| `path` | The name of the temporary file. | `VARCHAR` |
| `size` | The size in bytes of the temporary file. | `BIGINT` |

## `duckdb_triggers`

> New The `duckdb_triggers()` function was introduced in DuckDB 2.0.0.

The `duckdb_triggers()` function provides metadata about the [triggers]({% link docs/2.0/sql/statements/create_trigger.md %}) available in the DuckDB instance.

| Column | Description | Type |
|:-|:---|:-|
| `database_name` | The name of the database that contains the trigger. | `VARCHAR` |
| `database_oid` | Internal identifier of the database that contains the trigger. | `BIGINT` |
| `schema_name` | The SQL name of the schema that contains the trigger. | `VARCHAR` |
| `schema_oid` | Internal identifier of the schema that contains the trigger. | `BIGINT` |
| `trigger_name` | The SQL name of the trigger. | `VARCHAR` |
| `trigger_oid` | The object identifier of the trigger. | `BIGINT` |
| `table_name` | The name of the table the trigger is attached to. | `VARCHAR` |
| `action_timing` | When the trigger fires relative to the triggering statement, e.g., `AFTER`. | `VARCHAR` |
| `event_manipulation` | The event that fires the trigger: `INSERT`, `UPDATE`, or `DELETE`. | `VARCHAR` |
| `columns` | For `UPDATE OF ⟨column⟩, ...` triggers, the list of columns. Empty otherwise. | `VARCHAR[]` |
| `for_each` | The granularity of the trigger: `ROW` or `STATEMENT`. | `VARCHAR` |
| `comment` | A comment created by the [`COMMENT ON` statement]({% link docs/2.0/sql/statements/comment_on.md %}). | `VARCHAR` |
| `tags` | A map of string key–value pairs. | `MAP(VARCHAR, VARCHAR)` |
| `temporary` | `true` if this is a temporary trigger, `false` otherwise. | `BOOLEAN` |
| `sql` | The definition of the trigger expressed as SQL, i.e., a `CREATE TRIGGER` statement. | `VARCHAR` |

## `duckdb_types`

The `duckdb_types()` function provides metadata about the [data types]({% link docs/2.0/sql/data_types/overview.md %}) available in the DuckDB instance.

| Column | Description | Type |
|:-|:---|:-|
| `database_name` | The name of the database that contains this schema. | `VARCHAR` |
| `database_oid` | Internal identifier of the database that contains the data type. | `BIGINT` |
| `schema_name` | The SQL name of the schema containing the type definition. Always `main`. | `VARCHAR` |
| `schema_oid` | Internal identifier of the schema object. | `BIGINT` |
| `type_oid` | The internal identifier of the data type object. If `NULL`, then this is an alias of the type (as identified by the value in the `logical_type` column). | `BIGINT` |
| `type_name` | The name or alias of this data type. | `VARCHAR` |
| `type_size` | The number of bytes required to represent a value of this type in memory. | `BIGINT` |
| `logical_type` | The 'canonical' name of this data type. The same `logical_type` may be referenced by several types having different `type_name`s. | `VARCHAR` |
| `type_category` | The category to which this type belongs. Data types within the same category generally expose similar behavior when values of this type are used in expressions. For example, the `NUMERIC` type_category includes integers, decimals, and floating point numbers. | `VARCHAR` |
| `comment` | A comment created by the [`COMMENT ON` statement]({% link docs/2.0/sql/statements/comment_on.md %}). | `VARCHAR` |
| `tags` | A map of string key–value pairs. | `MAP(VARCHAR, VARCHAR)` |
| `internal` | Whether this is an internal (built-in) or a user object. | `BOOLEAN` |
| `extension_name` | The name of the extension that provides this type, or `NULL` if none. Available as of DuckDB 2.0.0. | `VARCHAR` |
| `labels` | Labels for categorizing types. Used for generating the documentation. | `VARCHAR[]` |
| `parameters` | The names of the parameters the type takes, e.g., in `DECIMAL(width, scale)`; empty for a type without parameters. A type with several forms has one row per form. Available as of DuckDB 2.0.0. | `VARCHAR[]` |
| `parameter_types` | The data types of the parameters in `parameters`. Available as of DuckDB 2.0.0. | `VARCHAR[]` |
| `varargs` | The data type of the variable number of parameters the type takes, or `NULL` if it takes a fixed number. Available as of DuckDB 2.0.0. | `VARCHAR` |

## `duckdb_variables`

The `duckdb_variables()` function provides metadata about the [SQL-level variables]({% link docs/2.0/sql/statements/set_variable.md %}) available in the DuckDB instance.

| Column | Description | Type |
|:-|:---|:-|
| `name` | The name of the variable, e.g., `x`. | `VARCHAR` |
| `value` | The value of the variable, e.g., `12`. | `VARCHAR` |
| `type` | The type of the variable, e.g., `INTEGER`. | `VARCHAR` |

## `duckdb_views`

The `duckdb_views()` function provides metadata about the [views]({% link docs/2.0/sql/statements/create_view.md %}) available in the DuckDB instance.

| Column | Description | Type |
|:-|:---|:-|
| `database_name` | The name of the database that contains this view. | `VARCHAR` |
| `database_oid` | Internal identifier of the database that contains this view. | `BIGINT` |
| `schema_name` | The SQL name of the schema where the view resides. | `VARCHAR` |
| `schema_oid` | Internal identifier of the schema object that contains the view. | `BIGINT` |
| `view_name` | The SQL name of the view object. | `VARCHAR` |
| `view_oid` | The internal identifier of this view object. | `BIGINT` |
| `comment` | A comment created by the [`COMMENT ON` statement]({% link docs/2.0/sql/statements/comment_on.md %}). | `VARCHAR` |
| `tags` | A map of string key–value pairs. | `MAP(VARCHAR, VARCHAR)` |
| `internal` | `true` if this is an internal (built-in) view, `false` if this is a user-defined view. | `BOOLEAN` |
| `temporary` | `true` if this is a temporary view. Temporary views are not persistent and are only visible within the current connection. | `BOOLEAN` |
| `column_count` | The number of columns defined by this view object. | `BIGINT` |
| `sql` | The definition of this object, expressed as SQL DDL-statement. | `VARCHAR` |
| `is_bound` | `true` if the column names and types of the view are known, i.e., the view has been bound, `false` otherwise. | `BOOLEAN` |

The [`information_schema.tables`]({% link docs/2.0/sql/meta/information_schema.md %}#tables-tables-and-views) system view provides a more standardized way to obtain metadata about database views that also includes base tables. But the resultset returned by `duckdb_views` contains also definitions of internal view objects as well as a few columns that are not included in `information_schema.tables`.
