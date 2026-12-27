---
layout: docu
redirect_from:
- /docs/extensions/httpfs/https
- /docs/stable/extensions/httpfs/https
- /docs/stable/core_extensions/httpfs/https
- /docs/current/core_extensions/httpfs/https
- /docs/lts/core_extensions/httpfs/https
- /docs/preview/core_extensions/httpfs/https
title: HTTP(S) Support
---

With the `httpfs` extension, it is possible to directly query files over the HTTP(S) protocol. This works for all files supported by DuckDB or its various extensions, and provides read-only access.

```sql
SELECT *
FROM 'https://domain.tld/file.extension';
```

## Partial Reading

For CSV files, files will be downloaded entirely in most cases, due to the row-based nature of the format.
For Parquet files, DuckDB supports [partial reading]({% link docs/2.0/data/parquet/overview.md %}#partial-reading), i.e., it can use a combination of the Parquet metadata and [HTTP range requests](https://developer.mozilla.org/en-US/docs/Web/HTTP/Range_requests) to only download the parts of the file that are actually required by the query. For example, the following query will only read the Parquet metadata and the data for the `column_a` column:

```sql
SELECT column_a
FROM 'https://domain.tld/file.parquet';
```

In some cases, no actual data needs to be read at all as they only require reading the metadata:

```sql
SELECT count(*)
FROM 'https://domain.tld/file.parquet';
```

DuckDB's own [database format]({% link docs/2.0/internals/storage.md %}) supports partial reading just as well as Parquet. Because the format is block-based and stores per-column and per-row-group statistics, DuckDB uses HTTP range requests to fetch only the blocks required by a query when a remote database file is attached read-only:

```sql
ATTACH 'https://domain.tld/file.duckdb' AS db (READ_ONLY);
SELECT column_a
FROM db.tbl;
```

As with Parquet, queries that only need the metadata, such as `count(*)`, do not read any table data.

## Scanning Multiple Files

Scanning multiple files over HTTP(S) is also supported:

```sql
SELECT *
FROM read_parquet([
    'https://domain.tld/file1.parquet',
    'https://domain.tld/file2.parquet'
]);
```

## Authenticating

To authenticate for an HTTP(S) endpoint, create an `HTTP` secret using the [Secrets Manager]({% link docs/2.0/configuration/secrets_manager.md %}):

```sql
CREATE SECRET http_auth (
    TYPE http,
    BEARER_TOKEN '⟨token⟩'
);
```

Or:

```sql
CREATE SECRET http_auth (
    TYPE http,
    EXTRA_HTTP_HEADERS MAP {
        'Authorization': 'Bearer ⟨token⟩'
    }
);
```

## HTTP Proxy

DuckDB supports HTTP proxies.

You can add an HTTP proxy using the [Secrets Manager]({% link docs/2.0/configuration/secrets_manager.md %}):

```sql
CREATE SECRET http_proxy (
    TYPE http,
    HTTP_PROXY '⟨http_proxy_url⟩',
    HTTP_PROXY_USERNAME '⟨username⟩',
    HTTP_PROXY_PASSWORD '⟨password⟩'
);
```

You can also set the scope for an HTTP proxy using the `SCOPE` keyword.

```sql
CREATE SECRET http_proxy (
    TYPE HTTP,
    SCOPE ['⟨https://duckdb.org⟩', '⟨https://some-other-website.org⟩'],
    HTTP_PROXY '⟨http_proxy_url⟩',
    HTTP_PROXY_USERNAME '⟨username⟩',
    HTTP_PROXY_PASSWORD '⟨password⟩'
);
```

Alternatively, you can add it via [configuration options]({% link docs/2.0/configuration/pragmas.md %}):

```sql
SET http_proxy = '⟨http_proxy_url⟩';
SET http_proxy_username = '⟨username⟩';
SET http_proxy_password = '⟨password⟩';
```

Note: You cannot set a proxy scope using the configurations options.

## Using a Custom Certificate File

To use the `httpfs` extension with a custom certificate file, set the following [configuration options]({% link docs/2.0/configuration/pragmas.md %}) prior to loading the extension:

```sql
LOAD httpfs;
SET ca_cert_file = '⟨certificate_file⟩';
SET enable_server_cert_verification = true;
```

If you would like to disable SSL verification for all HTTP requests using an HTTP secret you can do so with the following statement:

```sql
CREATE SECRET disable_ssl (
    TYPE HTTP,
    VERIFY_SSL 0
);
```

To enable it again for one specific endpoint, you can take advantage of the scope parameter:

```sql
CREATE SECRET enable_ssl_for_your_website (
    TYPE HTTP,
    SCOPE 'https://⟨your-website.com⟩',
    VERIFY_SSL 1
);
```

## Throttled Request Retries

A throttled request is a request that the server answers with HTTP status `429` or `503`.
DuckDB retries a throttled request up to five more times than [`http_retries`]({% link docs/2.0/configuration/overview.md %}#http_retries) allows.
When `http_retries` is `0`, DuckDB does not retry throttled requests either.

Each retry is charged to a per-host retry quota.
By default, DuckDB refuses a retry when the quota of its host is empty.
Two settings change how DuckDB retries throttled requests:

* [`http_retry_quota_throttled`]({% link docs/2.0/configuration/overview.md %}#http_retry_quota_throttled): when `false`, an empty quota does not refuse the retry of a throttled request. The retry is still charged to the quota. Retries after other errors are still refused when the quota is empty.
* [`http_retry_throttled_wait_ms`]({% link docs/2.0/configuration/overview.md %}#http_retry_throttled_wait_ms): the smallest base wait, in milliseconds, of the back-off between retries of a throttled request. Throttled retries back off from the larger of `http_retry_throttled_wait_ms` and [`http_retry_wait_ms`]({% link docs/2.0/configuration/overview.md %}#http_retry_wait_ms).

The following example lets DuckDB retry throttled requests when the quota is empty, with a base wait of at least 1000 milliseconds:

```sql
SET http_retry_quota_throttled = false;
SET http_retry_throttled_wait_ms = 1000;
```
