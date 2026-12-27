---
layout: docu
redirect_from:
- /docs/guides/performance/how-to-tune-workloads
- /docs/guides/performance/how_to_tune_workloads
- /docs/stable/guides/performance/how_to_tune_workloads
- /docs/current/guides/performance/how_to_tune_workloads
- /docs/lts/guides/performance/how_to_tune_workloads
- /docs/preview/guides/performance/how_to_tune_workloads
title: Tuning Workloads
how_to_topic: performance
---

DuckDB aims to perform well out of the box, so most workloads do not require any tuning.
When tuning is worthwhile, there is no single configuration or magic number that is optimal for every workload: the right settings depend on what you are optimizing for and on the characteristics of your data, hardware, and environment.
Rather than copying a fixed value, identify which of the concerns below match your workload, apply the corresponding change, and measure its effect.

| If your priority is… | Consider | Covered in |
|:--|:--|:--|
| Loading or exporting data larger than memory | Disabling `preserve_insertion_order` | [The `preserve_insertion_order` option](#the-preserve_insertion_order-option) |
| Using all available cores | Row group sizing and the `threads` setting | [Parallelism](#parallelism-multi-core-processing) |
| Processing data larger than memory | Configuring the spill-to-disk directory | [Larger-than-memory workloads](#larger-than-memory-workloads-out-of-core-processing) |
| Diagnosing a slow query | Inspecting the query plan | [Profiling](#profiling) |
| Running the same query many times with different parameters | Prepared statements | [Prepared statements](#prepared-statements) |
| Reading files over a slow or unreliable network | Tuning asynchronous I/O and minimizing IO | [Querying remote files](#querying-remote-files) |
| Running many small queries | Reusing a single connection | [Best practices for using connections](#best-practices-for-using-connections) |

The rest of this page covers each of these areas in detail. See the [configuration reference]({% link docs/2.0/configuration/overview.md %}) for the full list of available settings.

## The `preserve_insertion_order` Option

When importing or exporting datasets (from/to the Parquet or CSV formats), which are much larger than the available memory, an out of memory error may occur:

```console
Out of Memory Error: failed to allocate data of size ... (.../... used)
```

In these cases, consider setting the [`preserve_insertion_order` configuration option]({% link docs/2.0/configuration/overview.md %}#preserve_insertion_order) to `false`:

```sql
SET preserve_insertion_order = false;
```

This allows the system to re-order any results that do not contain `ORDER BY` clauses, potentially reducing memory usage.
For details on which operations preserve row order and which do not, see the [Order Preservation page]({% link docs/2.0/sql/dialect/order_preservation.md %}).

## Parallelism (Multi-Core Processing)

### The Effect of Row Groups on Parallelism

DuckDB parallelizes the workload based on _[row groups]({% link docs/2.0/internals/storage.md %}#row-groups),_ i.e., groups of rows that are stored together at the storage level.
The default row group size in DuckDB's database format is 122,880 rows.
Parallelism starts at the level of row groups, therefore, for a query to run on _k_ threads, it needs to scan at least _k_ \* 122,880 rows.

The row group size can be specified as an option of the [`ATTACH` statement]({% link docs/2.0/sql/statements/attach.md %}):

```sql
ATTACH '/tmp/somefile.db' AS db (ROW_GROUP_SIZE 16384);
```

The [performance considerations when choosing `ROW_GROUP_SIZE` for Parquet files]({% link docs/2.0/data/parquet/tips.md %}#selecting-a-row_group_size) apply verbatim to DuckDB's own database format.

### Too Many Threads

Note that in certain cases DuckDB may launch _too many threads_ (e.g., due to HyperThreading), which can lead to slowdowns. In these cases, it’s worth manually limiting the number of threads using [`SET threads = X`{:.language-sql .highlight}]({% link docs/2.0/configuration/pragmas.md %}#threads).

## Larger-than-Memory Workloads (Out-of-Core Processing)

A key strength of DuckDB is support for larger-than-memory workloads, i.e., it is able to process datasets that are larger than the available system memory (also known as _out-of-core processing_).
It can also run queries where the intermediate results cannot fit into memory.
This section explains the prerequisites, scope, and known limitations of larger-than-memory processing in DuckDB.

### Spilling to Disk

Larger-than-memory workloads are supported by spilling to disk.
With the default configuration, DuckDB creates the `⟨database_file_name⟩.tmp`{:.language-sql .highlight} temporary directory (in persistent mode) or the `.tmp`{:.language-sql .highlight} directory (in in-memory mode). This directory can be changed using the [`temp_directory` configuration option]({% link docs/2.0/configuration/pragmas.md %}#temp-directory-for-spilling-data-to-disk), e.g.:

```sql
SET temp_directory = '/path/to/temp_dir.tmp/';
```

### Blocking Operators

Some operators cannot output a single row until the last row of their input has been seen.
These are called _blocking operators_ as they require their entire input to be buffered,
and are the most memory-intensive operators in relational database systems.
The main blocking operators are the following:

- _grouping:_ [`GROUP BY`]({% link docs/2.0/sql/query_syntax/groupby.md %})
- _joining:_ [`JOIN`]({% link docs/2.0/sql/query_syntax/from.md %}#joins)
- _sorting:_ [`ORDER BY`]({% link docs/2.0/sql/query_syntax/orderby.md %})
- _windowing:_ [`OVER ... (PARTITION BY ... ORDER BY ...)`]({% link docs/2.0/sql/functions/window_functions.md %})

DuckDB supports larger-than-memory processing for all of these operators.

### Limitations

DuckDB strives to always complete workloads even if they are larger-than-memory.
That said, there are some limitations at the moment:

- If multiple blocking operators appear in the same query, DuckDB may still throw an out-of-memory exception due to the complex interplay of these operators.
- Some [aggregate functions]({% link docs/2.0/sql/functions/aggregates.md %}), such as `string_agg()`, do not support offloading to disk.
- [Aggregate functions that use sorting]({% link docs/2.0/sql/functions/aggregates.md %}#order-by-clause-in-aggregate-functions) are holistic, i.e., they need all inputs before the aggregation can start. As DuckDB cannot yet offload some complex intermediate aggregate states to disk, these functions can cause an out-of-memory exception when run on large datasets.

## Profiling

If your queries are not performing as well as expected, it’s worth studying their query plans:

- Use [`EXPLAIN`]({% link docs/2.0/guides/meta/explain.md %}) to print the physical query plan without running the query.
- Use [`EXPLAIN ANALYZE`]({% link docs/2.0/guides/meta/explain_analyze.md %}) to run and profile the query. This will show the CPU time that each step in the query takes. Note that due to multi-threading, adding up the individual times will be larger than the total query processing time.

Query plans can point to the root of performance issues. A few general directions:

- Avoid nested loop joins in favor of hash joins.
- A scan that does not include a filter pushdown for a filter condition that is later applied performs unnecessary IO. Try rewriting the query to apply a pushdown.
- Bad join orders where the cardinality of an operator explodes to billions of tuples should be avoided at all costs.

## Prepared Statements

[Prepared statements]({% link docs/2.0/sql/query_syntax/prepared_statements.md %}) can improve performance when running the same query many times, but with different parameters. When a statement is prepared, it completes several of the initial portions of the query execution process (parsing, planning, etc.) and caches their output. When it is executed, those steps can be skipped, improving performance. This is beneficial mostly for repeatedly running small queries (with a runtime of < 100ms) with different sets of parameters.

Note that it is not a primary design goal for DuckDB to quickly execute many small queries concurrently. Rather, it is optimized for running larger, less frequent queries.

## Querying Remote Files

Starting with version 2.0, DuckDB uses [asynchronous I/O]({% link docs/2.0/data/io.md %}#asynchronous-io) when reading Parquet files, uncompressed, seekable UTF-8 CSV files, and DuckDB database files (e.g., attached over HTTPS or S3), as well as when Parquet and CSV files are read through data lake formats such as DuckLake. For these formats, DuckDB keeps multiple requests in flight automatically, so there is no need to raise the number of threads. If the defaults do not saturate your network bandwidth, tune the [`async_threads` and `read_ahead_depth` settings]({% link docs/2.0/data/io.md %}#tuning) instead.

Other formats, such as JSON files and compressed CSV files, still use synchronous I/O: each DuckDB thread can make at most one HTTP request at a time. If a query on such files must make many small requests over the network, increasing DuckDB's [`threads` setting]({% link docs/2.0/configuration/pragmas.md %}#threads) to larger than the total number of CPU cores (approx. 2-5 times CPU cores) can improve parallelism and performance.

### Avoid Reading Unnecessary Data

The main bottleneck in workloads reading remote files is likely to be the IO. This means that minimizing the unnecessarily read data can be highly beneficial.

Some basic SQL tricks can help with this:

- Avoid `SELECT *`. Instead, only select columns that are actually used. DuckDB will try to only download the data it actually needs.
- Apply filters on remote Parquet files when possible. DuckDB can use these filters to reduce the amount of data that is scanned.
- Either [sort]({% link docs/2.0/sql/query_syntax/orderby.md %}) or [partition]({% link docs/2.0/data/partitioning/partitioned_writes.md %}) data by columns that are regularly used for filters: this increases the effectiveness of the filters in reducing IO.

To inspect how much remote data is transferred for a query, [`EXPLAIN ANALYZE`]({% link docs/2.0/guides/meta/explain_analyze.md %}) can be used to print out the total number of requests and total data transferred for queries on remote files.

### Caching

Starting with version 1.3.0, DuckDB supports caching remote data. To inspect the content of the external file cache, run:

```sql
FROM duckdb_external_file_cache();
```

The external file cache follows the `Cache-Control` headers of HTTP responses: data from a response marked `no-store`, `no-cache`, or `private`, or from a response that is already stale (e.g., `max-age=0`), is not reused. Object stores often send such headers on authenticated reads. For example, Google Cloud Storage returns `Cache-Control: private, max-age=0` for every read of a non-public object, so by default, these files are read from the object store again on every query.

To reuse cached data regardless of these headers, set `enable_external_file_cache` explicitly, even though it is enabled by default:

```sql
SET enable_external_file_cache = true;
```

Cached data is still validated against the remote file as configured by the `validate_external_file_cache` setting.

> Warning The external file cache is shared by all connections of a database instance. Only set this option if every connection may read the cached files, e.g., because all connections use the same credentials.

## Best Practices for Using Connections

DuckDB will perform best when reusing the same database connection many times. Disconnecting and reconnecting on every query will incur some overhead, which can reduce performance when running many small queries. DuckDB also caches some data and metadata in memory, and that cache is lost when the last open connection is closed. Frequently, a single connection will work best, but a connection pool may also be used.

Using multiple connections can parallelize some operations, although it is typically not necessary. DuckDB does attempt to parallelize as much as possible within each individual query, but it is not possible to parallelize in all cases. Making multiple connections can process more operations concurrently. This can be more helpful if DuckDB is not CPU limited, but instead bottlenecked by another resource like network transfer speed.

## Persistent vs. In-Memory Tables

DuckDB supports [lightweight compression techniques]({% post_url 2022-10-28-lightweight-compression %}). By default, compression is only applied on persistent (on-disk) databases and not on in-memory tables.

In some cases, this can result in counter-intuitive performance results where queries are faster on on-disk tables compared to in-memory ones. Let's take Q1 of the [TPC-H workload]({% link docs/2.0/core_extensions/tpch.md %}) for example on the SF30 dataset:

```sql
CALL dbgen(sf = 30);
.timer on
PRAGMA tpch(1);
```

We run this script using three DuckDB prompts:

| Database setup              | DuckDB prompt                                               | Execution time |
| --------------------------- | ----------------------------------------------------------- | -------------: |
| In-memory DB (uncompressed) | `duckdb`                                                    |         0.23 s |
| In-memory DB (compressed)   | `duckdb -cmd "ATTACH ':memory:' AS db (COMPRESS); USE db;"` |         0.15 s |
| Persistent DB (compressed)  | `duckdb tpch-sf30.db`                                       |         0.15 s |

We can observe that the compressed databases are about 1.5× faster compared to the uncompressed in-memory database.

> Compression is applied when the data is checkpointed. For the compressed in-memory database, run an explicit [`CHECKPOINT`]({% link docs/2.0/sql/statements/checkpoint.md %}) after loading the data (in the example above, after the `CALL dbgen(sf = 30);` statement).

<!--
Note on in-memory compression in DuckDB v2.0.0 (observed on 2026-11-03, to be clarified with the core team):

* In v1.4.5, an in-memory database attached with the COMPRESS option compresses the data on load,
  while the default in-memory database never compresses its data, not even after a CHECKPOINT.
* In v2.0.0, neither of them compresses the data on load: the data stays uncompressed until a CHECKPOINT,
  which then compresses the data in both cases. That is, the COMPRESS option seems to have no effect.
* Without the CHECKPOINT, the compressed in-memory setup in the table above runs TPC-H Q1 in 0.23 s,
  the same as the uncompressed one.

This contradicts docs/2.0/internals/storage.md, docs/2.0/sql/statements/checkpoint.md,
and the description of the COMPRESS option in docs/2.0/sql/statements/attach.md.
If the behavior is intended, update these pages. If it is a regression, remove the CHECKPOINT note above once it is fixed.

To reproduce, run microbenchmarks/ub-in-memory-vs-persistent.sh or the following statements:

ATTACH ':memory:' AS db (COMPRESS);
USE db;
CREATE TABLE t AS SELECT range AS i, range % 10 AS j FROM range(10_000_000);
SELECT DISTINCT compression FROM pragma_storage_info('t');
CHECKPOINT;
SELECT DISTINCT compression FROM pragma_storage_info('t');

The first query returns Uncompressed, the second one returns BitPacking and Constant.
-->

