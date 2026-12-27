---
github_repository: https://github.com/duckdb/duckdb-azure
layout: docu
redirect_from:
- /docs/extensions/azure
- /docs/stable/extensions/azure
- /docs/stable/core_extensions/azure
- /docs/current/core_extensions/azure
- /docs/lts/core_extensions/azure
- /docs/preview/core_extensions/azure
title: Azure Extension
---

The `azure` extension lets DuckDB read and write files in [Azure Blob Storage](https://azure.microsoft.com/en-us/products/storage/blobs) and Azure Data Lake Storage (ADLS) Gen2.

## Installing and Loading

The `azure` extension will be transparently [autoloaded]({% link docs/2.0/extensions/overview.md %}#autoloading-extensions) on first use from the official extension repository.
If you would like to install and load it manually, run:

```sql
INSTALL AND LOAD azure;
```

## Usage

Queries on private storage need a [secret](#authentication-with-secret). For a public container, a secret with the storage account name is enough (see the [`CONFIG` provider](#config-provider)), and a fully qualified path needs no secret at all. Then you can query Azure storage as follows:

### Azure Blob Storage

Allowed URI schemes: `az` or `azure`

```sql
SELECT count(*)
FROM 'az://⟨my_container⟩/⟨path⟩/⟨my_file⟩.⟨parquet_or_csv⟩';
```

Globs are also supported (see [Glob Patterns](#glob-patterns)):

```sql
SELECT *
FROM 'az://⟨my_container⟩/⟨path⟩/*.csv';
```

```sql
SELECT *
FROM 'az://⟨my_container⟩/⟨path⟩/**';
```

Or with a fully qualified path syntax:

```sql
SELECT count(*)
FROM 'az://⟨my_storage_account⟩.blob.core.windows.net/⟨my_container⟩/⟨path⟩/⟨my_file⟩.⟨parquet_or_csv⟩';
```

```sql
SELECT *
FROM 'az://⟨my_storage_account⟩.blob.core.windows.net/⟨my_container⟩/⟨path⟩/*.csv';
```

### Azure Data Lake Storage (ADLS)

Allowed URI schemes: `abfss` or `abfs` (both connect over HTTPS)

```sql
SELECT count(*)
FROM 'abfss://⟨my_filesystem⟩/⟨path⟩/⟨my_file⟩.⟨parquet_or_csv⟩';
```

Globs are also supported (see [Glob Patterns](#glob-patterns)):

```sql
SELECT *
FROM 'abfss://⟨my_filesystem⟩/⟨path⟩/*.csv';
```

```sql
SELECT *
FROM 'abfss://⟨my_filesystem⟩/⟨path⟩/**';
```

Or with a fully qualified path syntax:

```sql
SELECT count(*)
FROM 'abfss://⟨my_storage_account⟩.dfs.core.windows.net/⟨my_filesystem⟩/⟨path⟩/⟨my_file⟩.⟨parquet_or_csv⟩';
```

```sql
SELECT *
FROM 'abfss://⟨my_storage_account⟩.dfs.core.windows.net/⟨my_filesystem⟩/⟨path⟩/*.csv';
```

The fully qualified path can also use the `⟨my_filesystem⟩@⟨my_storage_account⟩`{:.language-sql .highlight} form:

```sql
SELECT count(*)
FROM 'abfss://⟨my_filesystem⟩@⟨my_storage_account⟩.dfs.core.windows.net/⟨path⟩/⟨my_file⟩.⟨parquet_or_csv⟩';
```

Since v2.0.1, a glob returns its paths in the form of the pattern: a pattern in the `⟨my_filesystem⟩@⟨my_storage_account⟩`{:.language-sql .highlight} form returns paths in that form, e.g., in the `filename` column of a read.

## Writing to Azure Blob Storage

You can write data directly to Azure Blob or ADLSv2 Storage using the [`COPY` statement]({% link docs/2.0/sql/statements/copy.md %}).

```sql
-- Write query results to a Parquet file on Blob Storage
COPY (SELECT * FROM my_table)
TO 'az://⟨my_container⟩/⟨path⟩/output.parquet';
```

```sql
-- Write a table to a CSV file on ADLSv2 Storage
COPY my_table
TO 'abfss://⟨my_filesystem⟩/⟨path⟩/output.csv';
```

You can also use fully qualified paths:

```sql
COPY my_table
TO 'az://⟨my_storage_account⟩.blob.core.windows.net/⟨my_container⟩/⟨path⟩/output.parquet';
```

Since v1.5.4, the extension buffers written data locally and uploads it in blocks of [`azure_write_block_size`](#azure_write_block_size) bytes (default: 8 MiB).
By default, the uploaded blocks are committed when the file is closed, so other readers see the new content only after the write completes.
To commit earlier, set [`azure_write_staged_blocks_per_commit`](#azure_write_staged_blocks_per_commit) to the number of blocks after which an intermediate commit happens.

> Warning An intermediate commit makes an incomplete file visible to readers. A Parquet file cannot be read until its footer is written at the end, so keep the default `0` for Parquet files and for Delta, Iceberg, or DuckLake tables.

### Writing Large Files

Azure limits a blob to 50,000 blocks.
With the default block size of 8 MiB, the largest file you can write is about 390 GiB.
To write larger files, increase [`azure_write_block_size`](#azure_write_block_size) (maximum: 4000 MiB, about 3.9 GiB). For example, to write files up to about 3 TiB:

```sql
SET azure_write_block_size = 64 * 1024 * 1024;
```

## Authentication

Authenticate with a [secret](#authentication-with-secret). The `SET` variables in [Authentication with Variables](#authentication-with-variables) still work but are deprecated.

### Authentication with Secret

Several [Secret Providers]({% link docs/2.0/configuration/secrets_manager.md %}#secret-providers) are available, described below. These rules apply to every provider:

* If you need to define different secrets for different storage accounts, containers, or directories, use the [`SCOPE` configuration]({% link docs/2.0/configuration/secrets_manager.md %}#creating-multiple-secrets-for-the-same-service-type). A scope matches paths by prefix, so end it with a slash (`SCOPE 'az://⟨my_storage_account⟩.blob.core.windows.net/'`{:.language-sql .highlight}) to keep it from matching names that only start the same way.
* With fully qualified paths, `ACCOUNT_NAME` is optional.
* For paths that are not fully qualified, the `ENDPOINT` attribute overrides the default endpoint (`blob.core.windows.net` for `az://` and `azure://`, `dfs.core.windows.net` for `abfss://` and `abfs://`).

#### `CONFIG` Provider

The default provider, `CONFIG` (i.e., user-configured), allows access to the storage account using a connection string or anonymously. For example:

```sql
CREATE SECRET secret1 (
    TYPE azure,
    CONNECTION_STRING '⟨connection_string⟩'
);
```

For anonymous access, give the storage account name:

```sql
CREATE SECRET secret2 (
    TYPE azure,
    PROVIDER config,
    ACCOUNT_NAME '⟨storage_account_name⟩'
);
```

#### `credential_chain` Provider

The `credential_chain` provider allows connecting using credentials automatically fetched by the Azure SDK via the Azure credential chain.
By default, the provider uses the Azure SDK's [`DefaultAzureCredential`](https://github.com/Azure/azure-sdk-for-cpp/blob/azure-identity_1.6.0/sdk/identity/azure-identity/README.md#defaultazurecredential) chain. The token is fetched at query time, not when the secret is created. For example:

```sql
CREATE SECRET secret3 (
    TYPE azure,
    PROVIDER credential_chain,
    ACCOUNT_NAME '⟨storage_account_name⟩'
);
```

DuckDB also allows specifying a specific chain using the `CHAIN` keyword. This takes a semicolon-separated list (`a;b;c`) of providers that will be tried in order. For example:

```sql
CREATE SECRET secret4 (
    TYPE azure,
    PROVIDER credential_chain,
    CHAIN 'cli;env',
    ACCOUNT_NAME '⟨storage_account_name⟩'
);
```

The possible values are:

* [`cli`](https://learn.microsoft.com/en-us/cli/azure/authenticate-azure-cli): the Azure CLI login
* [`managed_identity`](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)
* [`workload_identity`](https://learn.microsoft.com/en-us/entra/workload-id/workload-identities-overview), e.g., on AKS
* [`env`](https://github.com/Azure/azure-sdk-for-cpp/blob/azure-identity_1.6.0/sdk/identity/azure-identity/README.md#environment-variables): environment variables
* [`default`](https://github.com/Azure/azure-sdk-for-cpp/blob/azure-identity_1.6.0/sdk/identity/azure-identity/README.md#defaultazurecredential): the full default chain, used when no `CHAIN` is given

#### `MANAGED_IDENTITY` Provider

If the machine has one managed identity, the `credential_chain` provider uses it with no extra options. If it has several, use the `MANAGED_IDENTITY` provider and pick one with `CLIENT_ID`, `OBJECT_ID`, or `RESOURCE_ID`:

```sql
CREATE SECRET azure_mi (
    TYPE azure,
    PROVIDER managed_identity,
    ACCOUNT_NAME '⟨storage_account_name⟩',
    CLIENT_ID '⟨client_id⟩'
);
```

Give at most one of the three IDs. Without an ID, the provider uses the machine's default managed identity; unlike `credential_chain`, it does not try other credentials, such as the Azure CLI. With several identities and no ID, the Azure SDK decides which one is used, so set an ID.

#### `SERVICE_PRINCIPAL` Provider

The `SERVICE_PRINCIPAL` provider allows connecting using an [Azure Service Principal (SPN)](https://learn.microsoft.com/en-us/entra/architecture/service-accounts-principal).

With a client secret:

```sql
CREATE SECRET azure_spn (
    TYPE azure,
    PROVIDER service_principal,
    TENANT_ID '⟨tenant_id⟩',
    CLIENT_ID '⟨client_id⟩',
    CLIENT_SECRET '⟨client_secret⟩',
    ACCOUNT_NAME '⟨storage_account_name⟩'
);
```

Or with a certificate:

```sql
CREATE SECRET azure_spn_cert (
    TYPE azure,
    PROVIDER service_principal,
    TENANT_ID '⟨tenant_id⟩',
    CLIENT_ID '⟨client_id⟩',
    CLIENT_CERTIFICATE_PATH '⟨client_cert_path⟩',
    ACCOUNT_NAME '⟨storage_account_name⟩'
);
```

#### `ACCESS_TOKEN` Provider

The `ACCESS_TOKEN` provider allows connecting with an OAuth access token (bearer token) that you obtained outside of DuckDB:

```sql
CREATE SECRET azure_token (
    TYPE azure,
    PROVIDER access_token,
    ACCESS_TOKEN '⟨access_token⟩',
    ACCOUNT_NAME '⟨storage_account_name⟩'
);
```

> Warning The extension does not refresh the token. When it expires, run `CREATE OR REPLACE SECRET` with a new token; it takes effect on the next query.

#### Configuring a Proxy

To configure proxy information when using secrets, you can add `HTTP_PROXY`, `PROXY_USER_NAME`, and `PROXY_PASSWORD` in the secret definition. For example:

```sql
CREATE SECRET secret5 (
    TYPE azure,
    CONNECTION_STRING '⟨connection_string⟩',
    HTTP_PROXY 'http://localhost:3128',
    PROXY_USER_NAME '⟨proxy_user_name⟩',
    PROXY_PASSWORD '⟨proxy_password⟩'
);
```

> Note When you use secrets:
>
> * The `HTTP_PROXY` environment variable is still honored, unless the secret sets `HTTP_PROXY`.
> * The `SET` variables of [Authentication with Variables](#authentication-with-variables) are ignored.

### Authentication with Variables

> Deprecated Use [secrets](#authentication-with-secret) instead.

The extension authenticates with the settings in [Access without a Secret](#access-without-a-secret) when no secret matches the path.
The settings are set with `SET`:

```sql
SET ⟨setting_name⟩ = ⟨value⟩;
```

## Additional Information

### Logging

Since v1.5.2, the Azure extension writes its HTTP requests to the DuckDB [`HTTP` log]({% link docs/2.0/operations_manual/logging/overview.md %}). To inspect them:

```sql
CALL enable_logging('HTTP');
SELECT * FROM 'az://⟨my_container⟩/⟨path⟩/⟨my_file⟩.parquet';
SELECT request.type, request.url, response.status FROM duckdb_logs_parsed('HTTP');
```

Logged requests show the DuckDB `User-Agent` header.
The values of the `sig` query parameter and the `Authorization` header are replaced by `REDACTED`.
To change what is redacted, set [`azure_http_logging_redact_query_params`](#azure_http_logging_redact_query_params) and [`azure_http_logging_redact_headers`](#azure_http_logging_redact_headers).
A new value replaces the default list, so include `sig` or `Authorization` if you still want them redacted:

```sql
SET azure_http_logging_redact_headers = 'Authorization;x-ms-date';
```

> Warning The Azure extension applies only these settings, not DuckDB's `redact_http_logs` setting. To keep Azure requests out of the `HTTP` log, run `SET azure_http_logging = false;`.

The Azure extension relies on the Azure SDK to connect to Azure Blob storage and supports printing the SDK logs to the console.
To control the log level, set the [`AZURE_LOG_LEVEL`](https://github.com/Azure/azure-sdk-for-cpp/blob/main/sdk/core/azure-core/README.md#sdk-log-messages) environment variable.

For instance, to start the DuckDB CLI with verbose logs:

```batch
AZURE_LOG_LEVEL=verbose duckdb
```

```sql
CREATE SECRET myaccount (
    TYPE azure,
    PROVIDER credential_chain,
    SCOPE 'az://⟨my_storage_account⟩.blob.core.windows.net/'
);
SELECT count(*) FROM 'az://⟨my_storage_account⟩.blob.core.windows.net/⟨my_container⟩/⟨path⟩/⟨my_file⟩.parquet';
```

### Glob Patterns

> New The following rules apply to ADLS since DuckDB 2.0.1.

Blob Storage and ADLS match a glob one path component at a time, as the [`httpfs` extension]({% link docs/2.0/core_extensions/httpfs/s3api.md %}#globbing) does for S3:

* The pattern is split at each `/`. `*` matches any part of one name, never a `/`. `[abc]` and `[a-z]` match one character of the set, and `[!abc]` one character outside it. `\` makes the next character literal. A path is a glob only if it contains `*`, `[`, or `\`: `?` alone does not make it one, so `⟨path⟩/?.csv` names a file. In a glob, `?` matches any one character after the first wildcard, but may be taken literally before it; a set such as `[a-z0-9]` matches one character anywhere.
* `**` as a whole component matches zero or more directories, anywhere in the pattern and any number of times: `⟨path⟩/**` matches every file below `⟨path⟩`, and `⟨path⟩/**/*.csv` every CSV file below it, including those directly in `⟨path⟩`. Within a component, `**` is the same as `*`: `⟨path⟩/**.csv` matches only the CSV files directly in `⟨path⟩`.
* On ADLS, a glob returns files, never directories. On Blob Storage, it returns every blob whose name matches, including zero-byte blobs that tools create as directory markers (names ending in `/`). Names that start with a `.` match like any other name.
* A trailing `/` is ignored: `⟨path⟩/*/` is the same as `⟨path⟩/*`.
* A glob over a directory that does not exist matches nothing, but a container or filesystem that does not exist is an error. A path without wildcards matches if it is a file.
* Matching is case-sensitive, and the result is sorted by path.
* Repeated slashes count as one on ADLS: `⟨path⟩//*.csv` is the same as `⟨path⟩/*.csv`. On Blob Storage, the part of the pattern before the first wildcard is a literal name prefix, so `⟨path⟩//*.csv` matches only blobs whose names start with `⟨path⟩//`; after the first wildcard, repeated slashes count as one.

Reading a directory, e.g., `read_csv('abfss://⟨my_filesystem⟩/⟨path⟩')`{:.language-sql .highlight}, reads the CSV files below it at any depth, as with `⟨path⟩/**/*.csv`.

These rules differ from those of [local globs]({% link docs/2.0/sql/functions/pattern_matching.md %}#globbing): there, `?` alone makes a glob, a trailing `/` returns directories, `.` and `..` are resolved, and a pattern can contain only one `**`.

Before v2.0.1, ADLS globs worked differently: `*` also matched `/`, so `⟨path⟩/**.csv` returned the CSV files at any depth; a `**` followed by more components, such as `⟨path⟩/**/*.csv`, failed with an error, and so did reading a directory; a glob over a missing directory failed with an HTTP 404 (`PathNotFound`) error; and a pattern ending in `/` matched nothing.

### Difference between ADLS and Blob Storage

For glob patterns over many directories, prefer `abfss://`: the ADLS endpoint lists only the directories that match, while the Blob endpoint lists every file under the prefix and filters afterwards. The following example shows how a glob is performed through each endpoint.

Using the following filesystem:

```text
root
├── l_receiptmonth=1997-10
│   ├── l_shipmode=AIR
│   │   └── data_0.csv
│   ├── l_shipmode=SHIP
│   │   └── data_0.csv
│   └── l_shipmode=TRUCK
│       └── data_0.csv
├── l_receiptmonth=1997-11
│   ├── l_shipmode=AIR
│   │   └── data_0.csv
│   ├── l_shipmode=SHIP
│   │   └── data_0.csv
│   └── l_shipmode=TRUCK
│       └── data_0.csv
└── l_receiptmonth=1997-12
    ├── l_shipmode=AIR
    │   └── data_0.csv
    ├── l_shipmode=SHIP
    │   └── data_0.csv
    └── l_shipmode=TRUCK
        └── data_0.csv
```

The following query is performed through the Blob endpoint:

```sql
SELECT count(*)
FROM 'az://root/l_receiptmonth=1997-*/l_shipmode=SHIP/*.csv';
```

It will perform the following steps:

* List all the files with the prefix `root/l_receiptmonth=1997-`
    * `root/l_receiptmonth=1997-10/l_shipmode=SHIP/data_0.csv`
    * `root/l_receiptmonth=1997-10/l_shipmode=AIR/data_0.csv`
    * `root/l_receiptmonth=1997-10/l_shipmode=TRUCK/data_0.csv`
    * `root/l_receiptmonth=1997-11/l_shipmode=SHIP/data_0.csv`
    * `root/l_receiptmonth=1997-11/l_shipmode=AIR/data_0.csv`
    * `root/l_receiptmonth=1997-11/l_shipmode=TRUCK/data_0.csv`
    * `root/l_receiptmonth=1997-12/l_shipmode=SHIP/data_0.csv`
    * `root/l_receiptmonth=1997-12/l_shipmode=AIR/data_0.csv`
    * `root/l_receiptmonth=1997-12/l_shipmode=TRUCK/data_0.csv`
* Filter the result with the requested pattern `root/l_receiptmonth=1997-*/l_shipmode=SHIP/*.csv`
    * `root/l_receiptmonth=1997-10/l_shipmode=SHIP/data_0.csv`
    * `root/l_receiptmonth=1997-11/l_shipmode=SHIP/data_0.csv`
    * `root/l_receiptmonth=1997-12/l_shipmode=SHIP/data_0.csv`

Meanwhile, the same query can be performed through the datalake endpoint as follows:

```sql
SELECT count(*)
FROM 'abfss://root/l_receiptmonth=1997-*/l_shipmode=SHIP/*.csv';
```

This will perform the following steps:

* List all directories in `root/`
    * `root/l_receiptmonth=1997-10`
    * `root/l_receiptmonth=1997-11`
    * `root/l_receiptmonth=1997-12`
* Filter and list subdirectories: `root/l_receiptmonth=1997-10`, `root/l_receiptmonth=1997-11`, `root/l_receiptmonth=1997-12`
    * `root/l_receiptmonth=1997-10/l_shipmode=SHIP`
    * `root/l_receiptmonth=1997-10/l_shipmode=AIR`
    * `root/l_receiptmonth=1997-10/l_shipmode=TRUCK`
    * `root/l_receiptmonth=1997-11/l_shipmode=SHIP`
    * `root/l_receiptmonth=1997-11/l_shipmode=AIR`
    * `root/l_receiptmonth=1997-11/l_shipmode=TRUCK`
    * `root/l_receiptmonth=1997-12/l_shipmode=SHIP`
    * `root/l_receiptmonth=1997-12/l_shipmode=AIR`
    * `root/l_receiptmonth=1997-12/l_shipmode=TRUCK`
* Filter and list subdirectories: `root/l_receiptmonth=1997-10/l_shipmode=SHIP`, `root/l_receiptmonth=1997-11/l_shipmode=SHIP`, `root/l_receiptmonth=1997-12/l_shipmode=SHIP`
    * `root/l_receiptmonth=1997-10/l_shipmode=SHIP/data_0.csv`
    * `root/l_receiptmonth=1997-11/l_shipmode=SHIP/data_0.csv`
    * `root/l_receiptmonth=1997-12/l_shipmode=SHIP/data_0.csv`

Because the Blob endpoint does not support the notion of directories, the filter can only be performed after the listing, whereas the ADLS endpoint will list files recursively. Especially with higher partition/directory counts, the performance difference can be very significant.

## Settings

The `azure` extension adds the following [settings]({% link docs/2.0/configuration/overview.md %}).
All settings of the `azure` extension are used each time a SQL statement accesses Azure storage.
A change of a setting affects the next SQL statement.

<!-- Start of section generated by scripts/generate_config_docs.py; edit the extension's setting descriptions instead -->

| Name | Description | Type | Default value |
|----|--------|--|---|
| [`azure_account_name`](#azure_account_name) | Azure account name, when set, the extension will attempt to automatically detect credentials | `VARCHAR` |  |
| [`azure_context_caching`](#azure_context_caching) | Enable/disable the caching of some context when performing queries. | `BOOLEAN` | `true` |
| [`azure_credential_chain`](#azure_credential_chain) | Ordered list of Azure credential providers, in string format separated by ';'. | `VARCHAR` |  |
| [`azure_endpoint`](#azure_endpoint) | Override the azure endpoint for when the Azure credential providers are used. | `VARCHAR` | `blob.core.windows.net` |
| [`azure_http_logging`](#azure_http_logging) | Enable Azure HTTP request logging into the DuckDB HTTP log. | `BOOLEAN` | `true` |
| [`azure_http_logging_redact_headers`](#azure_http_logging_redact_headers) | Semicolon-separated list of header names to redact in HTTP logs (both request and response). | `VARCHAR` | `Authorization` |
| [`azure_http_logging_redact_query_params`](#azure_http_logging_redact_query_params) | Semicolon-separated list of URL query parameter names to redact in HTTP logs. | `VARCHAR` | `sig` |
| [`azure_http_proxy`](#azure_http_proxy) | Proxy to use when login & performing request to azure. | `VARCHAR` |  |
| [`azure_http_stats`](#azure_http_stats) | Include http info from the Azure Storage in the explain analyze statement. | `BOOLEAN` | `false` |
| [`azure_proxy_password`](#azure_proxy_password) | Http proxy password if needed. | `VARCHAR` |  |
| [`azure_proxy_user_name`](#azure_proxy_user_name) | Http proxy user name if needed. | `VARCHAR` |  |
| [`azure_read_buffer_size`](#azure_read_buffer_size) | Size of the read buffer. | `UBIGINT` | `8388608` |
| [`azure_read_transfer_chunk_size`](#azure_read_transfer_chunk_size) | Maximum size in bytes that the Azure client will read in a single request. | `BIGINT` | `8388608` |
| [`azure_read_transfer_concurrency`](#azure_read_transfer_concurrency) | Maximum number of threads the Azure client can use for a single parallel read. | `INTEGER` | `5` |
| [`azure_storage_connection_string`](#azure_storage_connection_string) | Azure connection string, used for authenticating and configuring azure requests | `VARCHAR` |  |
| [`azure_transport_option_type`](#azure_transport_option_type) | Underlying adapter to use with the Azure SDK. | `VARCHAR` | `default` |
| [`azure_write_block_size`](#azure_write_block_size) | Size in bytes of each block for Blob/DFS writes. | `UBIGINT` | `8388608` |
| [`azure_write_staged_blocks_per_commit`](#azure_write_staged_blocks_per_commit) | Number of blocks staged before an intermediate CommitBlockList. | `UBIGINT` | `0` |

<!-- End of section generated by scripts/generate_config_docs.py -->

### Reading Files

#### `azure_read_buffer_size`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Size of the read buffer. It is recommended that this is evenly divisible by azure_read_transfer_chunk_size.

* Type: `UBIGINT`
* Default: `8388608` (8 MiB)
<!-- End of setting description -->

The extension reads a file in Azure storage through a read buffer.
`azure_read_buffer_size` is the number of bytes of this read buffer.
`azure_read_buffer_size` should be a multiple of [`azure_read_transfer_chunk_size`](#azure_read_transfer_chunk_size).

Since DuckDB 1.5.4, the default of `azure_read_buffer_size` is 8 MiB.
Before, the default was 1 MiB.

#### `azure_read_transfer_chunk_size`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Maximum size in bytes that the Azure client will read in a single request. It is recommended that this is a factor of azure_read_buffer_size.

* Type: `BIGINT`
* Default: `8388608` (8 MiB)
<!-- End of setting description -->

`azure_read_transfer_chunk_size` is the maximum number of bytes that the Azure client reads in a single request.
`azure_read_transfer_chunk_size` should divide [`azure_read_buffer_size`](#azure_read_buffer_size) evenly.
When `azure_read_transfer_chunk_size` is smaller than `azure_read_buffer_size`, the Azure client fills the read buffer with several requests.
[`azure_read_transfer_concurrency`](#azure_read_transfer_concurrency) sets how many of these requests can run in parallel.

Since DuckDB 1.5.4, the default of `azure_read_transfer_chunk_size` is 8 MiB.
Before, the default was 1 MiB.

#### `azure_read_transfer_concurrency`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Maximum number of threads the Azure client can use for a single parallel read. If azure_read_transfer_chunk_size is less than azure_read_buffer_size then setting this > 1 will allow the Azure client to do concurrent requests to fill the buffer.

* Type: `INTEGER`
* Default: `5`
<!-- End of setting description -->

`azure_read_transfer_concurrency` is the maximum number of threads that the Azure client uses for a single read.
The Azure client uses more than one thread only when [`azure_read_transfer_chunk_size`](#azure_read_transfer_chunk_size) is smaller than [`azure_read_buffer_size`](#azure_read_buffer_size).
Each thread then sends requests of its own.

### Writing Files

#### `azure_write_block_size`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Size in bytes of each block for Blob/DFS writes. 0 restores the default (8 MiB). Max 4000 MiB (Azure per-request limit). Azure hard-limits a blob to 50,000 blocks; increase this to write files larger than 50,000 × azure_write_block_size bytes.

* Type: `UBIGINT`
* Default: `8388608` (8 MiB)
<!-- End of setting description -->

The extension collects the data written to a file in a local buffer.
When the buffer holds `azure_write_block_size` bytes, the extension uploads the buffer as one block.
Azure limits a blob to 50,000 blocks.
The largest file that the extension can write is therefore 50,000 times `azure_write_block_size`.
The default of 8 MiB allows files of about 390 GiB.
See [Writing Large Files](#writing-large-files).

When `azure_write_block_size` is `0`, the extension uses the default of 8 MiB.
The maximum of `azure_write_block_size` is 4000 MiB.
`SET` also accepts a larger value.
A SQL statement that accesses Azure storage then raises an `Invalid Input Error`.

#### `azure_write_staged_blocks_per_commit`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Number of blocks staged before an intermediate CommitBlockList. 0 (default) disables intermediate commits; the full block list is committed on close. Non-zero values make partial writes visible sooner at the cost of extra commit RPCs. Does not affect the 50,000-block blob limit; increase azure_write_block_size for that.

* Type: `UBIGINT`
* Default: `0`
<!-- End of setting description -->

The extension commits the uploaded blocks of a file when the file is closed.
Readers see the new content of the file only after this commit.

When `azure_write_staged_blocks_per_commit` is larger than `0`, the extension also commits after every `azure_write_staged_blocks_per_commit` uploaded blocks.
Readers then see an incomplete file earlier.
Each intermediate commit costs an extra request.
`azure_write_staged_blocks_per_commit` should stay `0` for files that cannot be read before they are complete.
See [Writing to Azure Blob Storage](#writing-to-azure-blob-storage).

`azure_write_staged_blocks_per_commit` does not change the limit of 50,000 blocks per blob.

### Connections

#### `azure_context_caching`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Enable/disable the caching of some context when performing queries. This cache is by default enable, and will for a given connection keep a local context when performing a query. If you suspect that the caching is causing some side effect you can try to disable it by setting this option to false.

* Type: `BOOLEAN`
* Default: `true`
<!-- End of setting description -->

The extension can use one Azure client for all files of a storage account within one SQL statement.
These files must be accessed with the same secret.
Files that are accessed without a secret also share one Azure client.
When `azure_context_caching` is `true`, the extension keeps the Azure client for the rest of the SQL statement.
When `azure_context_caching` is `false`, the extension creates a new Azure client for each file.

Setting `azure_context_caching` to `false` can be used to rule out the caching as the cause of a problem.

#### `azure_transport_option_type`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Underlying adapter to use with the Azure SDK. Read more about the adapter at <https://github.com/Azure/azure-sdk-for-cpp/blob/main/doc/HttpTransportAdapter.md>. Valid values are: default, curl. On Linux both use curl and look up the system CA bundle.

* Type: `VARCHAR`
* Default: `default`
<!-- End of setting description -->

`azure_transport_option_type` selects the [transport adapter](https://github.com/Azure/azure-sdk-for-cpp/blob/main/doc/HttpTransportAdapter.md) of the Azure SDK.
The transport adapter sends the HTTP requests to Azure.
The values are:

* `'default'`: the default adapter of the Azure SDK. The default adapter is *WinHTTP* on Windows. The extension uses *curl* on Linux.
* `'curl'`: *curl* on every operating system.

`SET` accepts any value for `azure_transport_option_type`.
A SQL statement that accesses Azure storage raises an `Invalid Input Error` when the value is neither `'default'` nor `'curl'`.
`azure_transport_option_type` is also used when a secret is used.

The extension passes the following environment variables to *curl*:

* `CURL_CA_INFO`: the path to a PEM encoded file with the certificate authorities.
* `CURL_CA_PATH`: the path to a directory of PEM encoded files with the certificate authorities.

`CURL_CA_INFO` is known to work only on Linux.

The extension looks for the system's CA bundle on Linux when `CURL_CA_INFO` is not set.
The extension looks in the usual paths, such as `/etc/ssl/certs/ca-certificates.crt`.
The bundled *curl* may not find the CA bundle on its own.
Since DuckDB 2.0.1, the extension also looks for the CA bundle when `azure_transport_option_type` is `'default'`.
Before DuckDB 2.0.1, the extension looked for the CA bundle only when `azure_transport_option_type` was `'curl'`.
`'default'` then failed with certificate errors on some distributions.
An example is `Problem with the SSL CA cert (path? access rights?)`.

`'curl'` replaces *WinHTTP* on Windows.
*curl* supports features that *WinHTTP* does not support, such as SOCKS proxies.

### Profiling and Logging

#### `azure_http_stats`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Include http info from the Azure Storage in the explain analyze statement.

* Type: `BOOLEAN`
* Default: `false`
<!-- End of setting description -->

When `azure_http_stats` is `true`, the output of [`EXPLAIN ANALYZE`]({% link docs/2.0/dev/profiling.md %}) includes the Azure HTTP statistics of the SQL statement.
The Azure HTTP statistics show the number of bytes received and sent.
The Azure HTTP statistics also show the number of `HEAD`, `GET`, `PUT` and `POST` requests.
Retries of a request are not counted.

#### `azure_http_logging`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Enable Azure HTTP request logging into the DuckDB HTTP log. When true (default), logging follows DuckDB's HTTP log settings (see enable_logging('HTTP')). Set to false to disable Azure HTTP logging.

* Type: `BOOLEAN`
* Default: `true`
<!-- End of setting description -->

When `azure_http_logging` is `true`, the extension writes its HTTP requests to the DuckDB [`HTTP` log]({% link docs/2.0/operations_manual/logging/overview.md %}).
The requests are only recorded when logging of the `HTTP` log type is enabled.
When `azure_http_logging` is `false`, the extension does not write its HTTP requests to the log.
See [Logging](#logging).

#### `azure_http_logging_redact_headers`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Semicolon-separated list of header names to redact in HTTP logs (both request and response). Defaults to 'Authorization'.

* Type: `VARCHAR`
* Default: `Authorization`
<!-- End of setting description -->

`azure_http_logging_redact_headers` is a semicolon-separated list of header names, such as `'Authorization;x-ms-date'`.
The extension replaces the values of these headers by `REDACTED` in the `HTTP` log.
The redaction applies to the headers of requests and of responses.
Header names are compared case-insensitively.

A new value replaces the default list.
To keep the `Authorization` header redacted, the new value must include `Authorization`.
When `azure_http_logging_redact_headers` is an empty string, the extension redacts no headers.

#### `azure_http_logging_redact_query_params`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Semicolon-separated list of URL query parameter names to redact in HTTP logs. Defaults to 'sig'.

* Type: `VARCHAR`
* Default: `sig`
<!-- End of setting description -->

`azure_http_logging_redact_query_params` is a semicolon-separated list of URL query parameter names.
The extension replaces the values of these query parameters by `REDACTED` in the `HTTP` log.
Query parameter names are compared case-sensitively.

A new value replaces the default list.
To keep the `sig` query parameter redacted, the new value must include `sig`.
When `azure_http_logging_redact_query_params` is an empty string, the extension redacts no query parameters.

### Access without a Secret

> Deprecated Use [secrets](#authentication-with-secret) instead.

The settings in this section are used only when no secret matches the path of a file.
The extension uses all settings in this section for a Blob Storage path (`az://` or `azure://`).
The extension uses only the following settings for an ADLS path (`abfss://` or `abfs://`):

* [`azure_http_proxy`](#azure_http_proxy)
* [`azure_proxy_user_name`](#azure_proxy_user_name)
* [`azure_proxy_password`](#azure_proxy_password)

An ADLS path without a secret must be fully qualified.

#### `azure_account_name`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Azure account name, when set, the extension will attempt to automatically detect credentials

* Type: `VARCHAR`
* Default: empty
<!-- End of setting description -->

`azure_account_name` is the name of the storage account for a Blob Storage path that does not name a storage account.
The extension connects to `https://⟨azure_account_name⟩.⟨azure_endpoint⟩`.
The endpoint is the value of [`azure_endpoint`](#azure_endpoint).
A SQL statement that accesses such a path raises an `Invalid Input Error` when neither `azure_account_name` nor [`azure_storage_connection_string`](#azure_storage_connection_string) is set.

#### `azure_credential_chain`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Ordered list of Azure credential providers, in string format separated by ';'. E.g. 'cli;workload_identity;managed_identity;env'

* Type: `VARCHAR`
* Default: empty
<!-- End of setting description -->

`azure_credential_chain` is a semicolon-separated list of credential providers, such as `'cli;managed_identity;env'`.
The extension tries the credential providers in this order.
The possible credential providers are those of the `CHAIN` option of the [`credential_chain` provider](#credential_chain-provider).
When `azure_credential_chain` is empty, the extension connects anonymously.
`azure_credential_chain` is not used when [`azure_storage_connection_string`](#azure_storage_connection_string) is used.

#### `azure_endpoint`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Override the azure endpoint for when the Azure credential providers are used.

* Type: `VARCHAR`
* Default: `blob.core.windows.net`
<!-- End of setting description -->

`azure_endpoint` is the endpoint for a Blob Storage path that does not name a storage account.
The extension connects to `https://⟨azure_account_name⟩.⟨azure_endpoint⟩`.
The storage account name is the value of [`azure_account_name`](#azure_account_name).
When `azure_endpoint` is empty, the extension uses `blob.core.windows.net`.

#### `azure_http_proxy`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Proxy to use when login & performing request to azure. By default it will use the HTTP_PROXY environment variable if set.

* Type: `VARCHAR`
* Default: empty
<!-- End of setting description -->

`azure_http_proxy` is the proxy for the requests to Azure.
The requests to log in also use `azure_http_proxy`.
The default of `azure_http_proxy` is the value of the `HTTP_PROXY` environment variable when the extension is loaded.
A secret sets the proxy with its `HTTP_PROXY` option instead.
See [Configuring a Proxy](#configuring-a-proxy).

#### `azure_proxy_password`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Http proxy password if needed.

* Type: `VARCHAR`
* Default: empty
<!-- End of setting description -->

`azure_proxy_password` is the password for [`azure_http_proxy`](#azure_http_proxy).

#### `azure_proxy_user_name`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Http proxy user name if needed.

* Type: `VARCHAR`
* Default: empty
<!-- End of setting description -->

`azure_proxy_user_name` is the user name for [`azure_http_proxy`](#azure_http_proxy).

#### `azure_storage_connection_string`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Azure connection string, used for authenticating and configuring azure requests

* Type: `VARCHAR`
* Default: empty
<!-- End of setting description -->

`azure_storage_connection_string` is the connection string of a storage account.
The extension uses `azure_storage_connection_string` for a Blob Storage path when the path names no storage account.
The extension also uses `azure_storage_connection_string` when the `AccountName` of the connection string matches the storage account in the path.
A SQL statement that accesses Azure storage raises an `Invalid Input Error` when the connection string has no `AccountName`.
When the extension uses `azure_storage_connection_string`, [`azure_account_name`](#azure_account_name), [`azure_endpoint`](#azure_endpoint) and [`azure_credential_chain`](#azure_credential_chain) are not used.
