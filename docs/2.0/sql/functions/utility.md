---
layout: docu
redirect_from:
- /docs/sql/functions/utility
- /docs/stable/sql/functions/utility
- /docs/test/functions/utility
- /docs/current/sql/functions/utility
- /docs/lts/sql/functions/utility
- /docs/preview/sql/functions/utility
title: Utility Functions
---

<!-- markdownlint-disable MD001 -->

## Scalar Utility Functions

The functions below are difficult to categorize into specific function types and are broadly useful.

| Name | Description |
|:--|:-------|
| [`alias(column)`](#aliascolumn) | Return the name of the column. |
| [`can_cast_implicitly(source_value, target_value)`](#can_cast_implicitlysource_value-target_value) | Whether or not we can implicitly cast from the types of the source value to the target value. |
| [`checkpoint(database)`](#checkpointdatabase) | Synchronize WAL with file for (optional) database without interrupting transactions. |
| [`coalesce(expr, ...)`](#coalesceexpr-) | Return the first expression that evaluates to a non-`NULL` value. Accepts 1 or more parameters. Each expression can be a column, literal value, function result, or many others. |
| [`constant_or_null(arg1, arg2)`](#constant_or_nullarg1-arg2) | If `arg2` is `NULL`, return `NULL`. Otherwise, return `arg1`. |
| [`count_if(x)`](#count_ifx) | Aggregate function; returns the number of rows where the `BOOLEAN` argument `x` is `true`. |
| [`create_sort_key(parameters...)`](#create_sort_keyparameters) | Constructs a binary-comparable sort key based on a set of input parameters and sort qualifiers. |
| [`current_catalog()`](#current_catalog) | Return the name of the currently active catalog. Default is memory. |
| [`current_connection_id()`](#current_connection_id) | Returns the identifier of the current connection as a `UBIGINT`. |
| [`current_database()`](#current_database) | Return the name of the currently active database. |
| [`current_query()`](#current_query) | Return the current query as a string. |
| [`current_query_id()`](#current_query_id) | Returns the identifier of the current query as a `UBIGINT`. |
| [`current_schema()`](#current_schema) | Return the name of the currently active schema. Default is main. |
| [`current_schemas(boolean)`](#current_schemasboolean) | Return list of schemas. Pass a parameter of `true` to include implicit schemas. |
| [`current_setting('setting_name')`](#current_settingsetting_name) | Return the current value of the configuration setting. |
| [`current_transaction_id()`](#current_transaction_id) | Returns the identifier of the current transaction as a `UBIGINT`. Returns the same value as [`txid_current()`](#txid_current). |
| [`currval('sequence_name')`](#currvalsequence_name) | Return the current value of the sequence. Note that `nextval` must be called at least once prior to calling `currval`. |
| [`duckdb_format_sql(sql[, config])`](#duckdb_format_sqlsql-config) | Formats the `sql` string, e.g., by placing each clause on a separate line and normalizing the case of keywords. The optional `config` is a `MAP(VARCHAR, VARCHAR)` with the keys `'indent_size'`, `'inline_threshold'`, and `'keyword_case'` (`'upper'`, `'lower'`, or `'preserve'`). Provided by the `autocomplete` extension. |
| [`error(message)`](#errormessage) | Throws the given error `message`. |
| [`equi_width_bins(min, max, bincount, nice := false)`](#equi_width_binsmin-max-bincount-nice--false) | Returns the upper boundaries of a partition of the interval `[min, max]` into `bin_count` equal-sized subintervals (for use with, e.g., [`histogram`]({% link docs/2.0/sql/functions/aggregates.md %}#histogramarg-boundaries)). If `nice = true`, then `min`, `max`, and `bincount` may be adjusted to produce more aesthetically pleasing results. |
| [`force_checkpoint(database)`](#force_checkpointdatabase) | Synchronize WAL with file for (optional) database interrupting transactions. |
| [`gen_random_uuid()`](#gen_random_uuid) | Return a random UUID similar to this: `eeccb8c5-9943-b2bb-bb5e-222f4e14b687`. |
| [`get_block_size(database)`](#get_block_sizedatabase) | Returns the block size of the attached database with the given name. |
| [`get_type(expression)`](#get_typeexpression) | Returns the data type of the result of the `expression` as a value of type `TYPE`. |
| [`getenv(var)`](#getenvvar) | Returns the value of the environment variable `var`. Only available in the [command line client]({% link docs/2.0/clients/cli/overview.md %}). |
| [`getvariable('variable_name')`](#getvariablevariable_name) | Returns the value of the SQL variable named `variable_name`, or `NULL` if it is not set. |
| [`hash(value)`](#hashvalue) | Returns a `UBIGINT` with a hash of `value`. The used hash function may change across DuckDB versions.|
| [`icu_sort_key(string, collator)`](#icu_sort_keystring-collator) | Surrogate [sort key](https://unicode-org.github.io/icu/userguide/collation/architecture.html#sort-keys) used to sort special characters according to the specific locale. Collator parameter is optional. Only available when the ICU extension is installed. |
| [`if(a, b, c)`](#ifa-b-c) | Ternary conditional operator. |
| [`ifnull(expr, other)`](#ifnullexpr-other) | A two-argument version of coalesce. |
| [`in_search_path(database_name, schema_name)`](#in_search_pathdatabase_name-schema_name) | Returns whether or not the given database and schema are in the search path. |
| [`is_histogram_other_bin(arg)`](#is_histogram_other_binarg) | Returns `true` when `arg` is the “catch-all element” of its datatype for the purpose of the [`histogram_exact`]({% link docs/2.0/sql/functions/aggregates.md %}#histogram_exactarg-elements) function, which is equal to the “right-most boundary” of its datatype for the purpose of the [`histogram`]({% link docs/2.0/sql/functions/aggregates.md %}#histogramarg-boundaries) function. |
| [`make_type(name, ...)`](#make_typename-) | Constructs a value of type `TYPE` from a type name and optional type parameters. |
| [`md5(string)`](#md5string) | Returns the MD5 hash of the `string` as a `VARCHAR`. |
| [`md5_number(string)`](#md5_numberstring) | Returns the MD5 hash of the `string` as a `UHUGEINT`. |
| [`md5_number_lower(string)`](#md5_number_lowerstring) | Returns the lower 64-bit segment of the MD5 hash of the `string` as a `UBIGINT`. |
| [`md5_number_upper(string)`](#md5_number_upperstring) | Returns the upper 64-bit segment of the MD5 hash of the `string` as a `UBIGINT`. |
| [`nextval('sequence_name')`](#nextvalsequence_name) | Return the following value of the sequence. |
| [`nullif(a, b)`](#nullifa-b) | Return `NULL` if `a = b`, else return `a`. Equivalent to `CASE WHEN a = b THEN NULL ELSE a END`. |
| [`parse_formatted_bytes(string)`](#parse_formatted_bytesstring) | Parse a human-readable byte size string (e.g., `'16 KiB'`) into a `UBIGINT` number of bytes. Throws an error on invalid input. |
| [`pg_typeof(expression)`](#pg_typeofexpression) | Returns the lower case name of the data type of the result of the expression. For PostgreSQL compatibility. |
| [`query(`*`query_string`*`)`](#queryquery_string) | Table function that parses and executes the query defined in *`query_string`*. Only constant strings are allowed. Warning: this function allows invoking arbitrary queries, potentially altering the database state. |
| [`query_table(`*`tbl_name`*`)`](#query_tabletbl_name) | Table function that returns the table given in *`tbl_name`*. |
| [`query_table(`*`tbl_names`*`, [`*`by_name`*`])`](#query_tabletbl_names-by_name) | Table function that returns the union of tables given in *`tbl_names`*. If the optional *`by_name`* parameter is set to `true`, it uses [`UNION ALL BY NAME`]({% link docs/2.0/sql/query_syntax/setops.md %}#union-all-by-name) semantics. |
| [`read_blob(source)`](#read_blobsource) | Returns the content from `source` (a filename, a list of filenames, or a glob pattern) as a `BLOB`. See the [`read_blob` guide]({% link docs/2.0/guides/file_formats/read_file.md %}#read_blob) for more details. |
| [`read_text(source)`](#read_textsource) | Returns the content from `source` (a filename, a list of filenames, or a glob pattern) as a `VARCHAR`. The file content is first validated to be valid UTF-8. If `read_text` attempts to read a file with invalid UTF-8 an error is thrown suggesting to use `read_blob` instead. See the [`read_text` guide]({% link docs/2.0/guides/file_formats/read_file.md %}#read_text) for more details. |
| [`replace_type(value, source_type, target_type)`](#replace_typevalue-source_type-target_type) | Recursively casts every field of `value` that has type `source_type` to `target_type`. The types are supplied as `NULL`-typed values, e.g., `NULL::VARCHAR`. |
| [`sha1(string)`](#sha1string) | Returns a `VARCHAR` with the SHA-1 hash of the `string`. |
| [`sha256(string)`](#sha256string) | Returns a `VARCHAR` with the SHA-256 hash of the `string`. |
| [`sleep_ms(milliseconds)`](#sleep_msmilliseconds) | Pause execution for the specified number of milliseconds. Returns `NULL`. |
| [`stats(expression)`](#statsexpression) | Returns a `VARIANT` with statistics about the expression. Expression can be a column, constant, or SQL expression. |
| [`txid_current()`](#txid_current) | Returns the current transaction's identifier, a `UBIGINT` value. It will assign a new one if the current transaction does not have one already. |
| [`typeof(expression)`](#typeofexpression) | Returns the name of the data type of the result of the expression. |
| [`uuid()`](#uuid) | Return a random UUID (UUIDv4) similar to this: `eeccb8c5-9943-b2bb-bb5e-222f4e14b687`. |
| [`uuidv4()`](#uuidv4) | Return a random UUID (UUIDv4) similar to this: `eeccb8c5-9943-b2bb-bb5e-222f4e14b687`. |
| [`uuidv7()`](#uuidv7) | Return a random UUIDv7 similar to this: `81964ebe-00b1-7e1d-b0f9-43c29b6fb8f5`. |
| [`uuid_extract_timestamp(uuidv7)`](#uuid_extract_timestampuuidv7) | Extracts `TIMESTAMP WITH TIME ZONE` from a UUIDv7 value. |
| [`uuid_extract_version(uuid)`](#uuid_extract_versionuuid) | Extracts UUID version (`4` or `7`). |
| [`vector_type(expression)`](#vector_typeexpression) | Returns the [vector type]({% link docs/2.0/internals/vector.md %}#vector-format) of the result of `expression` as a `VARCHAR`, e.g., `CONSTANT_VECTOR` or `FLAT_VECTOR`. |
| [`version()`](#version) | Return the currently active version of DuckDB in this format. |

#### `alias(column)`

<div class="nostroke_table"></div>

| **Description** | Return the name of the column. |
| **Example** | `alias(column1)` |
| **Result** | `column1` |

#### `can_cast_implicitly(source_value, target_value)`

<div class="nostroke_table"></div>

| **Description** | Whether or not we can implicitly cast from the types of the source value to the target value. |
| **Example** | `can_cast_implicitly(1::BIGINT, 1::SMALLINT)` |
| **Result** | `false` |

#### `checkpoint(database)`

<div class="nostroke_table"></div>

| **Description** | Synchronize WAL with file for (optional) database without interrupting transactions. |
| **Example** | `checkpoint(my_db)` |
| **Result** | success Boolean |

#### `coalesce(expr, ...)`

<div class="nostroke_table"></div>

| **Description** | Return the first expression that evaluates to a non-`NULL` value. Accepts 1 or more parameters. Each expression can be a column, literal value, function result, or many others. |
| **Example** | `coalesce(NULL, NULL, 'default_string')` |
| **Result** | `default_string` |

#### `constant_or_null(arg1, arg2)`

<div class="nostroke_table"></div>

| **Description** | If `arg2` is `NULL`, return `NULL`. Otherwise, return `arg1`. |
| **Example** | `constant_or_null(42, NULL)` |
| **Result** | `NULL` |

#### `count_if(x)`

<div class="nostroke_table"></div>

| **Description** | Aggregate function; returns the number of rows where the `BOOLEAN` argument `x` is `true`. |
| **Example** | `count_if(42 > 0)` |
| **Result** | 1 |

#### `create_sort_key(parameters...)`

<div class="nostroke_table"></div>

| **Description** | Constructs a binary-comparable sort key based on a set of input parameters and sort qualifiers. |
| **Example** | `create_sort_key('abc', 'ASC NULLS FIRST');` |
| **Result** | `\x02bcd\x00` |

#### `current_catalog()`

<div class="nostroke_table"></div>

| **Description** | Return the name of the currently active catalog. Default is memory. |
| **Example** | `current_catalog()` |
| **Result** | `memory` |

<!-- ref: duckdb/duckdb-web#8004 -->
#### `current_connection_id()`

<div class="nostroke_table"></div>

| **Description** | Returns the identifier of the current connection as a `UBIGINT`. |
| **Example** | `current_connection_id()` |
| **Result** | various |

#### `current_database()`

<div class="nostroke_table"></div>

| **Description** | Return the name of the currently active database. |
| **Example** | `current_database()` |
| **Result** | `memory` |

#### `current_query()`

<div class="nostroke_table"></div>

| **Description** | Return the current query as a string. |
| **Example** | `current_query()` |
| **Result** | `SELECT current_query();` |

#### `current_query_id()`

<div class="nostroke_table"></div>

| **Description** | Returns the identifier of the current query as a `UBIGINT`. |
| **Example** | `current_query_id()` |
| **Result** | various |

#### `current_schema()`

<div class="nostroke_table"></div>

| **Description** | Return the name of the currently active schema. Default is main. |
| **Example** | `current_schema()` |
| **Result** | `main` |

#### `current_schemas(boolean)`

<div class="nostroke_table"></div>

| **Description** | Return list of schemas. Pass a parameter of `true` to include implicit schemas. |
| **Example** | `current_schemas(true)` |
| **Result** | `['temp', 'main', 'pg_catalog']` |

#### `current_setting('setting_name')`

<div class="nostroke_table"></div>

| **Description** | Return the current value of the configuration setting. |
| **Example** | `current_setting('access_mode')` |
| **Result** | `automatic` |

<!-- ref: duckdb/duckdb-web#8004 -->
#### `current_transaction_id()`

<div class="nostroke_table"></div>

| **Description** | Returns the identifier of the current transaction as a `UBIGINT`. Returns the same value as [`txid_current()`](#txid_current). |
| **Example** | `current_transaction_id()` |
| **Result** | various |

#### `currval('sequence_name')`

<div class="nostroke_table"></div>

| **Description** | Return the current value of the sequence. Note that `nextval` must be called at least once prior to calling `currval`. |
| **Example** | `currval('my_sequence_name')` |
| **Result** | `1` |

#### `duckdb_format_sql(sql[, config])`

<div class="nostroke_table"></div>

| **Description** | Formats the `sql` string, e.g., by placing each clause on a separate line and normalizing the case of keywords. The optional `config` is a `MAP(VARCHAR, VARCHAR)` with the keys `'indent_size'`, `'inline_threshold'`, and `'keyword_case'` (`'upper'`, `'lower'`, or `'preserve'`). Provided by the `autocomplete` extension. |
| **Example** | `duckdb_format_sql('select a,b from tbl where x=1')` |
| **Result** | `SELECT a, b\nFROM tbl\nWHERE x = 1` (where `\n` denotes a newline) |

#### `error(message)`

<div class="nostroke_table"></div>

| **Description** | Throws the given error `message`. |
| **Example** | `error('access_mode')` |

#### `equi_width_bins(min, max, bincount, nice := false)`

<div class="nostroke_table"></div>

| **Description** | Returns the upper boundaries of a partition of the interval `[min, max]` into `bin_count` equal-sized subintervals (for use with, e.g., [`histogram`]({% link docs/2.0/sql/functions/aggregates.md %}#histogramarg-boundaries)). If `nice = true`, then `min`, `max`, and `bincount` may be adjusted to produce more aesthetically pleasing results.  |
| **Example** | `equi_width_bins(0.1, 2.7, 4, true)` |
| **Result** | `[0.5, 1.0, 1.5, 2.0, 2.5, 3.0]` |

#### `force_checkpoint(database)`

<div class="nostroke_table"></div>

| **Description** | Synchronize WAL with file for (optional) database interrupting transactions. |
| **Example** | `force_checkpoint(my_db)` |
| **Result** | success Boolean |

#### `gen_random_uuid()`

<div class="nostroke_table"></div>

| **Description** | Return a random UUID (UUIDv4) similar to this: `eeccb8c5-9943-b2bb-bb5e-222f4e14b687`. |
| **Example** | `gen_random_uuid()` |
| **Result** | various |

#### `get_block_size(database)`

<div class="nostroke_table"></div>

| **Description** | Returns the block size of the attached database with the given name. |
| **Example** | `get_block_size('file_db')` |
| **Result** | `262144` |

#### `get_type(expression)`

<div class="nostroke_table"></div>

| **Description** | Returns the data type of the result of the `expression` as a value of type `TYPE`. |
| **Example** | `get_type([1, 2])` |
| **Result** | `INTEGER[]` |

#### `getenv(var)`

| **Description** | Returns the value of the environment variable `var`. Only available in the [command line client]({% link docs/2.0/clients/cli/overview.md %}). |
| **Example** | `getenv('HOME')` |
| **Result** | `/path/to/user/home` |

#### `getvariable('variable_name')`

| **Description** | Returns the value of the SQL variable named `variable_name`, or `NULL` if it is not set. See the [`SET VARIABLE` statement]({% link docs/2.0/sql/statements/set_variable.md %}) for more details. |
| **Example** | `getvariable('my_var')` |
| **Result** | various |

#### `hash(value)`

<div class="nostroke_table"></div>

| **Description** | Returns a `UBIGINT` with the hash of the `value`. The used hash function may change across DuckDB versions. |
| **Example** | `hash('🦆')` |
| **Result** | `4164431626903154684` |

#### `icu_sort_key(string, collator)`

<div class="nostroke_table"></div>

| **Description** | Surrogate [sort key](https://unicode-org.github.io/icu/userguide/collation/architecture.html#sort-keys) used to sort special characters according to the specific locale. Collator parameter is optional. Only available when the ICU extension is installed. |
| **Example** | `icu_sort_key('ö', 'DE')` |
| **Result** | `470145960106` |

#### `if(a, b, c)`

<div class="nostroke_table"></div>

| **Description** | Ternary conditional operator; returns b if a, else returns c. Equivalent to `CASE WHEN a THEN b ELSE c END`. |
| **Example** | `if(2 > 1, 3, 4)` |
| **Result** | `3` |

#### `ifnull(expr, other)`

<div class="nostroke_table"></div>

| **Description** | A two-argument version of coalesce. |
| **Example** | `ifnull(NULL, 'default_string')` |
| **Result** | `default_string` |

#### `in_search_path(database_name, schema_name)`

<div class="nostroke_table"></div>

| **Description** | Returns whether or not the given database and schema are in the search path. |
| **Example** | `in_search_path('memory', 'main')` |
| **Result** | `true` |

#### `is_histogram_other_bin(arg)`

<div class="nostroke_table"></div>

| **Description** | Returns `true` when `arg` is the “catch-all element” of its datatype for the purpose of the [`histogram_exact`]({% link docs/2.0/sql/functions/aggregates.md %}#histogram_exactarg-elements) function, which is equal to the “right-most boundary” of its datatype for the purpose of the [`histogram`]({% link docs/2.0/sql/functions/aggregates.md %}#histogramarg-boundaries) function. |
| **Example** | `is_histogram_other_bin('')` |
| **Result** | `true` |

#### `make_type(name, ...)`

<div class="nostroke_table"></div>

| **Description** | Constructs a value of type `TYPE` from a type name and optional type parameters. |
| **Example** | `make_type('DECIMAL', 10, 2)` |
| **Result** | `DECIMAL(10,2)` |

#### `md5(string)`

<div class="nostroke_table"></div>

| **Description** | Returns the MD5 hash of the `string` as a `VARCHAR`. |
| **Example** | `md5('abc')` |
| **Result** | `900150983cd24fb0d6963f7d28e17f72` |

#### `md5_number(string)`

<div class="nostroke_table"></div>

| **Description** | Returns the MD5 hash of the `string` as a `UHUGEINT`. |
| **Example** | `md5_number('abc')` |
| **Result** | `152195979970564155685860391459828531600` |

#### `md5_number_lower(string)`

<div class="nostroke_table"></div>

| **Description** | Returns the lower 8 bytes of the MD5 hash of `string` as a `UBIGINT`. |
| **Example** | `md5_number_lower('abc')` |
| **Result** | `8250560606382298838` |

#### `md5_number_upper(string)`

<div class="nostroke_table"></div>

| **Description** | Returns the upper 8 bytes of the MD5 hash of `string` as a `UBIGINT`. |
| **Example** | `md5_number_upper('abc')` |
| **Result** | `12704604231530709392` |

#### `nextval('sequence_name')`

<div class="nostroke_table"></div>

| **Description** | Return the following value of the sequence. |
| **Example** | `nextval('my_sequence_name')` |
| **Result** | `2` |

#### `nullif(a, b)`

<div class="nostroke_table"></div>

| **Description** | Return `NULL` if a = b, else return a. Equivalent to `CASE WHEN a = b THEN NULL ELSE a END`. |
| **Example** | `nullif(1+1, 2)` |
| **Result** | `NULL` |

#### `parse_formatted_bytes(string)`

<div class="nostroke_table"></div>

| **Description** | Parse a human-readable byte size string (e.g., `'16 KiB'`) into a `UBIGINT` number of bytes. Throws an error on invalid input. |
| **Example** | `parse_formatted_bytes('1.5 GiB')` |
| **Result** | `1610612736` |

#### `pg_typeof(expression)`

<div class="nostroke_table"></div>

| **Description** | Returns the lower case name of the data type of the result of the expression. For PostgreSQL compatibility. |
| **Example** | `pg_typeof('abc')` |
| **Result** | `varchar` |

#### `query(query_string)`

<div class="nostroke_table"></div>

| **Description** | Table function that parses and executes the query defined in `query_string`. Only constant strings are allowed. Warning: this function allows invoking arbitrary queries, potentially altering the database state. |
| **Example** | `query('SELECT 42 AS x')` |
| **Result** | `42` |

#### `query_table(tbl_name)`

<div class="nostroke_table"></div>

| **Description** | Table function that returns the table given in `tbl_name`. |
| **Example** | `query_table('t1')` |
| **Result** | (the rows of `t1`) |

#### `query_table(tbl_names, [by_name])`

<div class="nostroke_table"></div>

| **Description** | Table function that returns the union of tables given in `tbl_names`. If the optional `by_name` parameter is set to `true`, it uses [`UNION ALL BY NAME`]({% link docs/2.0/sql/query_syntax/setops.md %}#union-all-by-name) semantics. |
| **Example** | `query_table(['t1', 't2'])` |
| **Result** | (the union of the two tables) |

#### `read_blob(source)`

<div class="nostroke_table"></div>

| **Description** | Returns the content from `source` (a filename, a list of filenames, or a glob pattern) as a `BLOB`. See the [`read_blob` guide]({% link docs/2.0/guides/file_formats/read_file.md %}#read_blob) for more details. |
| **Example** | `read_blob('hello.bin')` |
| **Result** | `hello\x0A` |

#### `read_text(source)`

<div class="nostroke_table"></div>

| **Description** | Returns the content from `source` (a filename, a list of filenames, or a glob pattern) as a `VARCHAR`. The file content is first validated to be valid UTF-8. If `read_text` attempts to read a file with invalid UTF-8 an error is thrown suggesting to use `read_blob` instead. See the [`read_text` guide]({% link docs/2.0/guides/file_formats/read_file.md %}#read_text) for more details. |
| **Example** | `read_text('hello.txt')` |
| **Result** | `hello\n` |

#### `replace_type(value, source_type, target_type)`

<div class="nostroke_table"></div>

| **Description** | Recursively casts every field of `value` that has type `source_type` to `target_type`. The source and target types are supplied as `NULL`-typed values, e.g., `NULL::VARCHAR`. Useful for converting the field types of a deeply nested value (e.g., a `STRUCT` or `LIST`) in one call. |
| **Example** | `replace_type([{'a': '42'}], NULL::VARCHAR, NULL::INTEGER)` |
| **Result** | `[{'a': 42}]` |

#### `sha1(string)`

<div class="nostroke_table"></div>

| **Description** | Returns a `VARCHAR` with the SHA-1 hash of the `string`. |
| **Example** | `sha1('🦆')` |
| **Result** | `949bf843dc338be348fb9525d1eb535d31241d76` |

#### `sha256(string)`

<div class="nostroke_table"></div>

| **Description** | Returns a `VARCHAR` with the SHA-256 hash of the `string`. |
| **Example** | `sha256('🦆')` |
| **Result** | `d7a5c5e0d1d94c32218539e7e47d4ba9c3c7b77d61332fb60d633dde89e473fb` |

#### `sleep_ms(milliseconds)`

<div class="nostroke_table"></div>

| **Description** | Pause execution for the specified number of milliseconds. Returns `NULL`. |
| **Example** | `sleep_ms(500)` |
| **Result** | `NULL` |

#### `stats(expression)`

<div class="nostroke_table"></div>

| **Description** | Returns a `VARIANT` with statistics about the expression. Expression can be a column, constant, or SQL expression. |
| **Example** | `stats(5)` |
| **Result** | `{'approx_unique': 1, 'has_no_null': true, 'has_null': false, 'max': 5, 'min': 5}` |

#### `txid_current()`

<div class="nostroke_table"></div>

| **Description** | Returns the current transaction's identifier, a `UBIGINT` value. It will assign a new one if the current transaction does not have one already. |
| **Example** | `txid_current()` |
| **Result** | various |

#### `typeof(expression)`

<div class="nostroke_table"></div>

| **Description** | Returns the name of the data type of the result of the expression. |
| **Example** | `typeof('abc')` |
| **Result** | `VARCHAR` |

#### `uuid()`

<div class="nostroke_table"></div>

| **Description** | Return a random UUID (UUIDv4) similar to this: `eeccb8c5-9943-b2bb-bb5e-222f4e14b687`. |
| **Example** | `uuid()` |
| **Result** | various |

#### `uuidv4()`

| **Description** | Return a random UUID (UUIDv4) similar to this: `eeccb8c5-9943-b2bb-bb5e-222f4e14b687`. |
| **Example** | `uuidv4()` |
| **Result** | various |

#### `uuidv7()`

| **Description** | Return a random UUIDv7 similar to this: `81964ebe-00b1-7e1d-b0f9-43c29b6fb8f5`. |
| **Example** | `uuidv7()` |
| **Result** | various |

#### `uuid_extract_timestamp(uuidv7)`

| **Description** | Extracts `TIMESTAMP WITH TIME ZONE` from a UUIDv7 value. |
| **Example** | `uuid_extract_timestamp(uuidv7())` |
| **Result** | `2025-04-19 15:51:20.07+00` |

#### `uuid_extract_version(uuid)`

| **Description** | Extracts UUID version (`4` or `7`). |
| **Example** | `uuid_extract_version(uuidv7())` |
| **Result** | `7` |

<!-- ref: duckdb/duckdb-web#8004 -->
#### `vector_type(expression)`

<div class="nostroke_table"></div>

| **Description** | Returns the [vector type]({% link docs/2.0/internals/vector.md %}#vector-format) of the result of `expression` as a `VARCHAR`, e.g., `CONSTANT_VECTOR` or `FLAT_VECTOR`. |
| **Example** | `vector_type(42)` |
| **Result** | `CONSTANT_VECTOR` |

#### `version()`

<div class="nostroke_table"></div>

| **Description** | Return the currently active version of DuckDB in this format. |
| **Example** | `version()` |
| **Result** | various |

## Utility Table Functions

A [table function]({% link docs/2.0/sql/query_syntax/from.md %}#table-functions) is used in place of a table in a `FROM` clause.

| Name | Description |
|:--|:-------|
| [`create_external_resource(type, ...)`](#create_external_resourcetype-) | Provisions an underlying resource of an external resource type, or adopts one by its handle, without creating a resource registration. See [External Resources]({% link docs/2.0/resources/resource_registrations.md %}#create_external_resource). |
| [`deregister_external_resource(name)`](#deregister_external_resourcename) | Removes a resource registration, without tearing down its underlying resource. See [External Resources]({% link docs/2.0/resources/resource_registrations.md %}#deregister_external_resource). |
| [`destroy_external_resource(deleter_function, payload)`](#destroy_external_resourcedeleter_function-payload) | Tears down an underlying resource by running a deleter binding. See [External Resources]({% link docs/2.0/resources/resource_registrations.md %}#destroy_external_resource). |
| [`generate_series([start,] stop[, step])`](#generate_seriesstart-stop-step) | Returns a table of values between `start` and `stop` (inclusive), incrementing by `step`. |
| [`glob(search_path)`](#globsearch_path) | Return filenames found at the location indicated by the *search_path* in a single column named `file`. The *search_path* may contain [glob pattern matching syntax]({% link docs/2.0/sql/functions/pattern_matching.md %}). |
| [`range([start,] stop[, step])`](#rangestart-stop-step) | Returns a table of values between `start` and `stop` (exclusive), incrementing by `step`. |
| [`register_external_resource(type, name, handle, ...)`](#register_external_resourcetype-name-handle-) | Creates a resource registration from the given values, without calling a lifecycle callback. See [External Resources]({% link docs/2.0/resources/resource_registrations.md %}#register_external_resource). |
| [`register_external_resource_type(name, ...)`](#register_external_resource_typename-) | Registers an external resource type. See [External Resources]({% link docs/2.0/resources/resource_types.md %}#register_external_resource_type). |
| [`repeat(value, count)`](#repeatvalue-count) | Returns a table with `count` rows, each containing `value`. |
| [`repeat_row(varargs, num_rows)`](#repeat_rowvarargs-num_rows) | Returns a table with `num_rows` rows, each containing the fields defined in `varargs`. |
| [`sql_tokenize(sql)`](#sql_tokenizesql) | Splits the `sql` string into tokens. Returns a table with the columns `start` (the byte offset of the token), `token_type` (e.g., `KEYWORD`, `IDENTIFIER`, `NUMBER_LITERAL`), and `word`. Provided by the `autocomplete` extension. |
| [`unnest(list)`](#unnestlist) | Returns a table with one row per element of `list`. |

<!-- ref: duckdb/duckdb-web#8028 -->
The `duckdb_%` metadata table functions, such as `duckdb_tables()`, are documented on the [DuckDB_% Metadata Functions page]({% link docs/2.0/sql/meta/duckdb_table_functions.md %}).

#### `create_external_resource(type, ...)`

<!-- ref: duckdb/duckdb#23731 duckdb/duckdb-web#7003 duckdb/duckdb#23736 duckdb/duckdb-web#7004 -->

<div class="nostroke_table"></div>

| **Description** | Provisions an underlying resource of an external resource type, or adopts one by its handle, without creating a resource registration. See [External Resources]({% link docs/2.0/resources/resource_registrations.md %}#create_external_resource). |

#### `deregister_external_resource(name)`

<!-- ref: duckdb/duckdb#23731 duckdb/duckdb-web#7003 duckdb/duckdb#23736 duckdb/duckdb-web#7004 -->

<div class="nostroke_table"></div>

| **Description** | Removes a resource registration, without tearing down its underlying resource. See [External Resources]({% link docs/2.0/resources/resource_registrations.md %}#deregister_external_resource). |

#### `destroy_external_resource(deleter_function, payload)`

<!-- ref: duckdb/duckdb#23731 duckdb/duckdb-web#7003 duckdb/duckdb#23736 duckdb/duckdb-web#7004 -->

<div class="nostroke_table"></div>

| **Description** | Tears down an underlying resource by running a deleter binding. See [External Resources]({% link docs/2.0/resources/resource_registrations.md %}#destroy_external_resource). |

#### `generate_series([start,] stop[, step])`

<div class="nostroke_table"></div>

| **Description** | Returns a table of values between `start` and `stop`, incrementing by `step`. The `stop` parameter is inclusive, and the `start` and `step` arguments are optional. See the [list variant]({% link docs/2.0/sql/functions/list.md %}#generate_series) for the available argument combinations. |
| **Example** | `generate_series(5)` |
| **Result** | 6 rows: `0, 1, 2, 3, 4, 5` |

#### `glob(search_path)`

<div class="nostroke_table"></div>

| **Description** | Return filenames found at the location indicated by the *search_path* in a single column named `file`. The *search_path* may contain [glob pattern matching syntax]({% link docs/2.0/sql/functions/pattern_matching.md %}). |
| **Example** | `glob('*')` |
| **Result** | (table of filenames) |

#### `range([start,] stop[, step])`

<div class="nostroke_table"></div>

| **Description** | Returns a table of values between `start` and `stop`, incrementing by `step`. The `stop` parameter is exclusive, and the `start` and `step` arguments are optional. See the [list variant]({% link docs/2.0/sql/functions/list.md %}#range) for the available argument combinations. |
| **Example** | `range(2, 5)` |
| **Result** | 3 rows: `2, 3, 4` |

#### `register_external_resource(type, name, handle, ...)`

<!-- ref: duckdb/duckdb#23731 duckdb/duckdb-web#7003 duckdb/duckdb#23736 duckdb/duckdb-web#7004 -->

<div class="nostroke_table"></div>

| **Description** | Creates a resource registration from the given values, without calling a lifecycle callback. See [External Resources]({% link docs/2.0/resources/resource_registrations.md %}#register_external_resource). |

#### `register_external_resource_type(name, ...)`

<!-- ref: duckdb/duckdb#23731 duckdb/duckdb-web#7003 duckdb/duckdb#23736 duckdb/duckdb-web#7004 -->

<div class="nostroke_table"></div>

| **Description** | Registers an external resource type. See [External Resources]({% link docs/2.0/resources/resource_types.md %}#register_external_resource_type). |

#### `repeat(value, count)`

<div class="nostroke_table"></div>

| **Description** | Returns a table with `count` rows, each containing `value`. |
| **Example** | `repeat('foo', 3)` |
| **Result** | 3 rows of `'foo'` |

#### `repeat_row(varargs, num_rows)`

<div class="nostroke_table"></div>

| **Description** | Returns a table with `num_rows` rows, each containing the fields defined in `varargs`. |
| **Example** | `repeat_row(1, 2, 'foo', num_rows = 3)` |
| **Result** | 3 rows of `1, 2, 'foo'` |

#### `sql_tokenize(sql)`

<div class="nostroke_table"></div>

| **Description** | Splits the `sql` string into tokens. Returns a table with the columns `start` (the byte offset of the token), `token_type` (e.g., `KEYWORD`, `IDENTIFIER`, `NUMBER_LITERAL`), and `word`. Provided by the `autocomplete` extension. |
| **Example** | `sql_tokenize('SELECT 42 AS x')` |
| **Result** | 4 rows: `(0, KEYWORD, SELECT), (7, NUMBER_LITERAL, 42), (10, KEYWORD, AS), (13, IDENTIFIER, x)` |

#### `unnest(list)`

<div class="nostroke_table"></div>

| **Description** | Returns a table with one row per element of `list`. See [Unnesting]({% link docs/2.0/sql/query_syntax/unnest.md %}) for details, including recursive unnesting of nested lists and structs. |
| **Example** | `unnest([1, 2, 3])` |
| **Result** | 3 rows: `1, 2, 3` |
