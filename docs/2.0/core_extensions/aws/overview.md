---
github_repository: https://github.com/duckdb/duckdb-aws
layout: docu
redirect_from:
- /docs/2.0/aws_extensions/aws
- /docs/2.0/core_extensions/aws
- /docs/2.0/core_extensions/aws/aws
- /docs/extensions/aws
- /docs/stable/extensions/aws
- /docs/stable/core_extensions/aws
- /docs/stable/core_extensions/aws/overview
- /docs/current/core_extensions/aws
- /docs/current/core_extensions/aws/overview
- /docs/lts/core_extensions/aws
- /docs/lts/core_extensions/aws/overview
- /docs/preview/core_extensions/aws
- /docs/preview/core_extensions/aws/overview
title: AWS Extension
---

> Tip New to DuckDB on AWS? The [Getting Started with DuckDB on AWS guide]({% link docs/2.0/guides/network_cloud_storage/aws_getting_started.md %}) walks through reading and writing S3, authentication, AWS Glue, Athena, and Redshift.

The `aws` extension connects DuckDB to [Amazon Web Services (AWS)](https://aws.amazon.com/). It builds on the `httpfs` extension's [S3 capabilities]({% link docs/2.0/core_extensions/httpfs/overview.md %}#s3-api):

* The [`credential_chain` secret provider]({% link docs/2.0/core_extensions/aws/credential_chain.md %}) fetches AWS credentials automatically, from profiles, SSO, assumed roles, web identities, containers, or instance metadata.
* [Default credentials and scoped secrets]({% link docs/2.0/core_extensions/aws/secret_type.md %}) make queries work without any configuration when the environment already carries an AWS identity, and let one session combine several accounts and buckets.
* The [`aws_sdk_*` functions]({% link docs/2.0/core_extensions/aws/interact_with_aws_sdk.md %}) call any operation of any AWS service directly from SQL and list the services and models available.

## Installing and Loading

The `aws` extension is transparently [autoloaded]({% link docs/2.0/extensions/overview.md %}#autoloading-extensions) on first use from the official extension repository.
If you would like to install and load it manually, run:

```sql
INSTALL AND LOAD aws;
```

> In most cases, the `aws` extension works in conjunction with the [`httpfs` extension]({% link docs/2.0/core_extensions/httpfs/overview.md %}), which performs the actual S3 reads and writes.

## Authentication in a Nutshell

> Tip For an overview of the available methods and guidance on which one to use, see the [S3 and AWS Authentication]({% link docs/2.0/core_extensions/httpfs/authentication.md %}) page.

DuckDB authenticates to AWS with [secrets]({% link docs/2.0/configuration/secrets_manager.md %}). A secret holds an AWS identity (access key, secret key, and optionally a session token), is created by a *provider*, and applies to the paths its *scope* covers. There are two main providers for S3 secrets:

* The `config` provider, where you supply the access key and secret manually. It is part of the `httpfs` extension and is documented in the [S3 API page]({% link docs/2.0/core_extensions/httpfs/s3api.md %}#config-provider). Use it when you already have static credentials.
* The [`credential_chain` provider]({% link docs/2.0/core_extensions/aws/credential_chain.md %}), which fetches credentials automatically using the AWS SDK. It is provided by the `aws` extension and supports profiles, SSO, assumed roles, web identities (IRSA), containers, and instance metadata.

A low-priority [default secret]({% link docs/2.0/core_extensions/aws/secret_type.md %}#default-credentials) is always available: it resolves the AWS SDK's default credential chain lazily, so `SELECT * FROM 's3://⟨my-bucket⟩/⟨my-file⟩.parquet'`{:.language-sql .highlight} works out of the box when no profile or option needs to be passed. For full control, create a temporary or persistent secret with explicit configuration; any such secret takes precedence over the default one.

The full list of S3 secret parameters that apply to *both* providers (`ENDPOINT`, `REGION`, `URL_STYLE`, `USE_SSL`, `KMS_KEY_ID`, `REQUESTER_PAYS`, …) is documented in the [S3 API page]({% link docs/2.0/core_extensions/httpfs/s3api.md %}#overview-of-s3-secret-parameters).

## Pages in This Section

* [AWS secret type]({% link docs/2.0/core_extensions/aws/secret_type.md %}): the secret types the extension serves, how a secret is picked for a path, the lazy default secrets, several accounts at once, and unsigned access to public buckets.
* [`credential_chain` provider]({% link docs/2.0/core_extensions/aws/credential_chain.md %}): fetching credentials through the AWS SDK — chains, profiles, STS roles, web identity, SSO, containers, region resolution, validation, and auto-refresh.
* [Interacting with AWS SDK from SQL]({% link docs/2.0/core_extensions/aws/interact_with_aws_sdk.md %}): `aws_sdk_call` runs any AWS service operation from SQL, driven by the embedded service models.
* [Settings]({% link docs/2.0/core_extensions/aws/settings.md %}): the settings the extension registers.
* [Legacy functions]({% link docs/2.0/core_extensions/aws/legacy.md %}): migrating away from the removed `load_aws_credentials` function.

## Beyond Authentication

The `aws` extension also manages and attaches AWS resources directly:

* `ATTACH 'arn:aws:⟨service⟩:⟨region⟩:⟨account⟩:⟨resource⟩'`{:.language-sql .highlight} attaches an AWS resource by its ARN: an S3 Tables bucket is read through the [`iceberg` extension]({% link docs/2.0/core_extensions/iceberg/overview.md %}), an RDS Postgres instance through the [`postgres` extension]({% link docs/2.0/core_extensions/postgres/overview.md %}), and Amazon Redshift and Athena ARNs through the [AWS service extensions]({% link docs/2.0/extensions/thirdparty_extensions/aws/overview.md %}).
* Table functions manage S3 buckets (`s3_buckets`, `s3_create_bucket`, …), S3 Tables table buckets (`s3tables_table_buckets`, `s3tables_tables`, …), and the Iceberg-based [AWS system tables](https://github.com/duckdb/duckdb-aws#aws-system-tables) (`aws_system_tables`, `aws_system_table`).
* The [external resource types]({% link docs/2.0/resources/resource_types.md %}) `aws.s3.bucket`, `aws.s3tables.bucket`, `aws.cloudformation.stack`, and `aws.system-table` tie those services into DuckDB's [external resources]({% link docs/2.0/resources/overview.md %}) lifecycle, so `CREATE EXTERNAL RESOURCE`, `ATTACH TO EXTERNAL RESOURCE`, and `DESTROY EXTERNAL RESOURCE` can provision, attach, and tear them down.

These capabilities are documented in the [duckdb-aws repository](https://github.com/duckdb/duckdb-aws) and on the [external resources pages]({% link docs/2.0/resources/overview.md %}).

## Related Extensions

* The [`glue` extension]({% link docs/2.0/core_extensions/glue.md %}) attaches an AWS Glue Data Catalog as a DuckDB database.
* The [Athena and Redshift extensions]({% link docs/2.0/extensions/thirdparty_extensions/aws/overview.md %}) are developed by AWS and distributed via the AWS extension repository.
