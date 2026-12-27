---
layout: docu
redirect_from:
- /docs/guides/import/gcs_import
- /docs/guides/network_cloud_storage/gcs_import
- /docs/stable/guides/network_cloud_storage/gcs_import
- /docs/current/guides/network_cloud_storage/gcs_import
- /docs/lts/guides/network_cloud_storage/gcs_import
- /docs/preview/guides/network_cloud_storage/gcs_import
title: Google Cloud Storage Import
how_to_topic: network-cloud-storage
---

## Prerequisites

The Google Cloud Storage (GCS) can be used via the [`httpfs` extension]({% link docs/2.0/core_extensions/httpfs/overview.md %}).
This can be installed with the `INSTALL httpfs` SQL command. This only needs to be run once.

## Credentials and Configuration

To authenticate, use either HMAC keys or an OAuth 2.0 access token.

To use [HMAC keys](https://console.cloud.google.com/storage/settings;tab=interoperability), create them and declare them:

```sql
CREATE SECRET (
    TYPE gcs,
    KEY_ID '⟨AKIAIOSFODNN7EXAMPLE⟩',
    SECRET '⟨wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY⟩'
);
```

<!-- ref: duckdb/duckdb-httpfs#93 duckdb/duckdb-web#7953 -->
To use an OAuth 2.0 access token, e.g., one printed by `gcloud auth print-access-token`, declare it as a bearer token:

```sql
CREATE SECRET (
    TYPE gcs,
    BEARER_TOKEN '⟨oauth_access_token⟩'
);
```

Access tokens expire, typically after one hour. DuckDB does not refresh them, so replace the secret with a new token when needed.

## Querying

After setting up the GCS credentials, you can query the GCS data using:

```sql
SELECT *
FROM read_parquet('gs://⟨gcs_bucket⟩/⟨file.parquet⟩');
```

## Attaching to a Database

You can [attach to a database file]({% link docs/2.0/guides/network_cloud_storage/duckdb_over_https_or_s3.md %}) in read-only mode:

```sql
LOAD httpfs;
ATTACH 'gs://⟨gcs_bucket⟩/⟨file.duckdb⟩' AS ⟨duckdb_database⟩ (READ_ONLY);
```

> Databases in Google Cloud Storage can only be attached in read-only mode.
