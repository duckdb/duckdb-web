---
layout: docu
redirect_from:
- /docs/current/guides/network_cloud_storage/rustfs_import
- /docs/lts/guides/network_cloud_storage/rustfs_import
- /docs/preview/guides/network_cloud_storage/rustfs_import
- /docs/stable/guides/network_cloud_storage/rustfs_import
title: RustFS Import
how_to_topic: network-cloud-storage
---

## Prerequisites

[RustFS](https://github.com/rustfs/rustfs) is an open-source object storage server that implements the S3 API, so DuckDB's S3 support can read and write RustFS buckets directly.

This requires the [`httpfs` extension]({% link docs/2.0/core_extensions/httpfs/overview.md %}), which can be installed using the `INSTALL` SQL command. This only needs to be run once.

To try RustFS locally, start it in a container:

```bash
docker run -d --name rustfs -p 9000:9000 \
    -e RUSTFS_ACCESS_KEY=⟨your_access_key_id⟩ \
    -e RUSTFS_SECRET_KEY=⟨your_secret_access_key⟩ \
    rustfs/rustfs:latest
```

The S3 endpoint listens on port 9000. Create a bucket with any S3 client, for example the AWS CLI:

```bash
AWS_ACCESS_KEY_ID=⟨your_access_key_id⟩ \
AWS_SECRET_ACCESS_KEY=⟨your_secret_access_key⟩ \
    aws --endpoint-url http://localhost:9000 --region us-east-1 \
    s3 mb s3://⟨your-bucket⟩
```

## Credentials and Configuration

Create an `S3` secret with the RustFS access key and secret key:

```sql
CREATE SECRET my_secret (
    TYPE s3,
    KEY_ID '⟨your_access_key_id⟩',
    SECRET '⟨your_secret_access_key⟩',
    ENDPOINT '⟨rustfs-host⟩:9000',
    URL_STYLE 'path',
    USE_SSL false
);
```

* RustFS serves path-style requests by default, so set `URL_STYLE` to `path`. No wildcard DNS is needed.
* RustFS accepts the default region (`us-east-1`), so `REGION` can be omitted.
* Set `USE_SSL false` for a plain-HTTP endpoint such as the local setup above; omit it when RustFS runs behind TLS.

## Querying

After setting up the RustFS credentials, you can query the data using DuckDB's built-in methods, such as `read_csv` or `read_parquet`:

```sql
SELECT * FROM 's3://⟨your-bucket⟩/⟨file⟩.csv';
SELECT * FROM read_parquet('s3://⟨your-bucket⟩/⟨file⟩.parquet');
```

Writing works the same way, including Hive-partitioned writes and glob reads over the result:

```sql
COPY (SELECT range AS id, range % 3 AS part FROM range(3000))
    TO 's3://⟨your-bucket⟩/sample' (FORMAT parquet, PARTITION_BY (part));
SELECT part, count(*) AS cnt
FROM read_parquet('s3://⟨your-bucket⟩/sample/*/*.parquet', hive_partitioning = true)
GROUP BY part
ORDER BY part;
```

Large files are written with S3 multipart uploads, which RustFS supports.
