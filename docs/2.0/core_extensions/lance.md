---
github_repository: https://github.com/lance-format/lance-duckdb
layout: docu
redirect_from:
- /community_extensions/extensions/lance
- /docs/stable/core_extensions/lance
- /docs/current/core_extensions/lance
- /docs/lts/core_extensions/lance
- /docs/preview/core_extensions/lance
title: Lance Extension
---

The `lance` extension adds support for reading and writing Lance tables. [Lance](https://github.com/lance-format/lance/) is a modern lakehouse format optimized for ML/AI workloads, with native cloud storage support.

## Installing and Loading

You can install the `lance` extension from DuckDB's core extensions repository and load it using the following commands:

```sql
INSTALL AND LOAD lance;
```

## Usage

- [Full SQL reference](https://github.com/lance-format/lance-duckdb/blob/main/docs/sql.md)
- [Cloud storage reference](https://github.com/lance-format/lance-duckdb/blob/main/docs/cloud.md)

### Query a Lance Dataset

Local file:

```sql
SELECT *
FROM '⟨path/to/dataset.lance⟩'
LIMIT 10;
```

S3:

```sql
SELECT *
FROM 's3://⟨bucket/path/to/out.lance⟩'
LIMIT 10;
```

To access object store URIs (e.g., `s3://...`), configure a `TYPE lance` secret using the [Secrets Manager]({% link docs/2.0/sql/statements/create_secret.md %}):

```sql
CREATE SECRET (
    TYPE lance,
    PROVIDER credential_chain,
    SCOPE 's3://bucket/'
);

SELECT *
FROM 's3://⟨bucket/path/to/out.lance⟩'
LIMIT 10;
```

### Write a Lance Dataset

Use the [`COPY ... TO ...` statement]({% link docs/2.0/sql/statements/copy.md %}#copy--to) to materialize query results as a Lance dataset.

```sql
-- Create/overwrite a Lance dataset from a query
COPY (
    SELECT 1::BIGINT AS id, 'a'::VARCHAR AS s
    UNION ALL
    SELECT 2::BIGINT AS id, 'b'::VARCHAR AS s
) TO '⟨path/to/dataset.lance⟩' (
    FORMAT lance,
    MODE 'overwrite'
);

-- Read it back via the replacement scan
SELECT count(*) FROM '⟨path/to/dataset.lance⟩';

-- Append more rows to an existing dataset
COPY (
    SELECT 3::BIGINT AS id, 'c'::VARCHAR AS s
) TO '⟨path/to/dataset.lance⟩' (
    FORMAT lance,
    MODE 'append'
);

-- Optionally create an empty dataset (schema only)
COPY (
    SELECT 1::BIGINT AS id, 'x'::VARCHAR AS s
    WITH NO DATA
) TO 'path/to/empty.lance' (
    FORMAT lance,
    MODE 'overwrite',
    WRITE_EMPTY_FILE true
);
```

To write to `s3://...` paths, configure a `TYPE lance` secret for that scope using the [Secrets Manager]({% link docs/2.0/sql/statements/create_secret.md %}):

```sql
CREATE SECRET (
    TYPE lance,
    PROVIDER credential_chain,
    SCOPE 's3://⟨bucket⟩/'
);

COPY (SELECT 1 AS id)
TO 's3://⟨bucket/path/to/out.lance⟩'
(FORMAT lance, MODE 'overwrite');
```

### Create a Lance Dataset via `CREATE TABLE` (Directory Namespace)

When you [`ATTACH`]({% link docs/2.0/sql/statements/attach.md %}) a directory as a Lance namespace, you can create new datasets using `CREATE TABLE` (schema-only)
or `CREATE TABLE AS SELECT` (CTAS). The dataset is written to `⟨namespace_root⟩/⟨table_name.lance⟩`{:.language-sql .highlight}.

```sql
ATTACH '⟨path/to/dir⟩' AS lance_ns (TYPE lance);

-- Schema-only (creates an empty dataset)
CREATE TABLE lance_ns.main.my_empty (id BIGINT, s VARCHAR);

-- CTAS (writes query results)
CREATE TABLE lance_ns.main.my_dataset AS
    SELECT 1::BIGINT AS id, 'a'::VARCHAR AS s
    UNION ALL
    SELECT 2::BIGINT AS id, 'b'::VARCHAR AS s;

SELECT count(*) FROM lance_ns.main.my_dataset;
```

### Vector Search

```sql
-- Search a vector column, returning distances in `_distance` (smaller is closer)
SELECT id, label, _distance
FROM lance_vector_search(
    '⟨path/to/dataset.lance⟩', 'vec',
    [0.1, 0.2, 0.3, 0.4]::FLOAT[4],
    k = 5,
    prefilter = true
)
ORDER BY _distance ASC;
```

See the [SQL reference for full parameter documentation](https://github.com/lance-format/lance-duckdb/blob/main/docs/sql.md#search).

### Full-Text Search (FTS)

```sql
-- Search a text column, returning BM25-like scores in `_score`
SELECT id, text, _score
FROM lance_fts(
    '⟨path/to/dataset.lance⟩',
    'text',
    'puppy',
    k = 10,
    prefilter = true
)
ORDER BY _score DESC;
```

See the [SQL reference for full parameter documentation](https://github.com/lance-format/lance-duckdb/blob/main/docs/sql.md#search).

### Hybrid Search (Vector + FTS)

```sql
-- Combine vector and text scores, returning `_hybrid_score` in addition to `_distance` / `_score`
SELECT id, _hybrid_score, _distance, _score
FROM lance_hybrid_search('⟨path/to/dataset.lance⟩',
                         'vec', [0.1, 0.2, 0.3, 0.4]::FLOAT[4],
                         'text', 'puppy',
                         k = 10, prefilter = false,
                         alpha = 0.5, oversample_factor = 4)
ORDER BY _hybrid_score DESC;
```

## Limitations

The `lance` extension is currently available for the following [platforms]({% link docs/2.0/dev/building/overview.md %}#platforms):

* `linux_amd64`
* `linux_arm64`
* `osx_arm64`
* `windows_amd64`

## Settings

The `lance` extension adds the following [settings]({% link docs/2.0/configuration/overview.md %}).

<!-- Start of section generated by scripts/generate_config_docs.py; edit the extension's setting descriptions instead -->

| Name | Description | Type | Default value |
|----|--------|--|---|
| [`lance_deferred_materialization`](#lance_deferred_materialization) | Enable deferred materialization for heavy columns when filter pushdown fails | `BOOLEAN` | `true` |
| [`lance_namespace_query_table`](#lance_namespace_query_table) | Route REST namespace table scans through the Lance Namespace query_table API. | `BOOLEAN` | `true` |

<!-- End of section generated by scripts/generate_config_docs.py -->

### `lance_deferred_materialization`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Enable deferred materialization for heavy columns when filter pushdown fails

* Type: `BOOLEAN`
* Default: `true`
<!-- End of setting description -->

`lance_deferred_materialization` applies to scans of Lance datasets with a filter that DuckDB cannot push down into the Lance scan.
DuckDB evaluates such a filter after the scan.
When `lance_deferred_materialization` is `true`, the scan first reads only the columns that are not heavy.
DuckDB then evaluates the filter.
The scan reads the heavy columns only for the rows that pass the filter.

A column is heavy when its data on disk takes more than 1024 bytes per row on average.
Where the dataset has no size statistics for a column, the column type decides.
`BLOB` and `MAP` columns are examples of heavy columns by type.
A column that the filter uses is never deferred.

When the filter is pushed down into the Lance scan, the Lance scan defers heavy columns itself.
`lance_deferred_materialization` has no effect then.

The `Lance Deferred Materialization` entry of the Lance scan in the output of `EXPLAIN ANALYZE` shows whether heavy columns were deferred.
The `Lance Deferred Columns` entry lists the deferred columns.

`lance_deferred_materialization` is used each time a SQL statement scans a Lance dataset.

### `lance_namespace_query_table`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Route REST namespace table scans through the Lance Namespace query_table API. Disable to open the underlying dataset directly, e.g., against namespace servers that do not implement query_table

* Type: `BOOLEAN`
* Default: `true`
<!-- End of setting description -->

`lance_namespace_query_table` applies to tables of a Lance REST namespace.
A REST namespace is attached with `ATTACH ... (TYPE lance, ENDPOINT ...)`.
When `lance_namespace_query_table` is `true`, DuckDB scans such a table through the `query_table` API of the namespace server.
DuckDB pushes the projection of the query into the request.
DuckDB also pushes the supported filters, and the `LIMIT` with its `OFFSET`.
When `lance_namespace_query_table` is `false`, DuckDB opens the dataset of the table directly.
The namespace server then only resolves the location of the dataset.
A direct scan needs access to the storage that holds the dataset.

Setting `lance_namespace_query_table` to `false` is needed for a namespace server that does not implement `query_table`.
Tables of a directory namespace are always scanned directly.
See the [REST namespace reference](https://github.com/lance-format/lance-duckdb/blob/main/docs/rest.md) of the extension.

`lance_namespace_query_table` is used each time a SQL statement scans a table of a REST namespace.
