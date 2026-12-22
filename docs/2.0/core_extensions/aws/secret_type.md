---
layout: docu
redirect_from:
- /docs/current/core_extensions/aws/secret_type
- /docs/preview/core_extensions/aws/secret_type
- /docs/stable/core_extensions/aws/secret_type
title: AWS Secret Type
---

DuckDB reaches AWS with the identity a [secret]({% link docs/2.0/configuration/secrets_manager.md %}) holds. This page explains how a secret is picked for a given request, the low-priority default secret that covers requests no explicit secret claims, and how to combine several identities in one session. For how credentials get *into* a secret, see the [`credential_chain` provider]({% link docs/2.0/core_extensions/aws/credential_chain.md %}) and the [S3 and AWS Authentication]({% link docs/2.0/core_extensions/httpfs/authentication.md %}) overview.

## Secret Types and Their Scopes

Every secret has a *scope*: a list of path prefixes it applies to. When a path is opened, the secret whose scope matches it with the longest prefix wins, as described in the [Secrets manager documentation]({% link docs/2.0/configuration/secrets_manager.md %}). The `aws` extension registers its providers for the following secret types, each with a default scope used when the `CREATE SECRET` statement has no `SCOPE` clause:

| Type | Default scope | Used for |
|---|---|-------|
| `s3` | `s3://`, `s3n://`, `s3a://` | Reading and writing S3 through the [`httpfs` extension]({% link docs/2.0/core_extensions/httpfs/s3api.md %}), and AWS API calls targeting a bucket |
| `aws` | `` (every path) | An AWS identity for API calls that have no S3 path, e.g., the [`glue` extension]({% link docs/2.0/core_extensions/glue.md %}), [`aws_sdk_call`]({% link docs/2.0/core_extensions/aws/interact_with_aws_sdk.md %}), and the extension's management functions |
| `r2` | `r2://` | [Cloudflare R2]({% link docs/2.0/core_extensions/httpfs/s3api.md %}#platform-specific-secret-types) |
| `gcs` | `gcs://`, `gs://` | [Google Cloud Storage]({% link docs/2.0/core_extensions/httpfs/s3api.md %}#platform-specific-secret-types) |
| `rds` | – | [IAM authentication tokens for Amazon RDS](#amazon-rds-iam-authentication) |

## Several Buckets or Accounts at Once

Scopes let one session hold a different identity per bucket. Each request picks the secret with the most specific matching scope:

```sql
CREATE SECRET secret_account_a (
    TYPE s3,
    PROVIDER credential_chain,
    PROFILE '⟨account_a⟩',
    SCOPE 's3://⟨bucket-of-account-a⟩'
);
CREATE SECRET secret_account_b (
    TYPE s3,
    PROVIDER credential_chain,
    PROFILE '⟨account_b⟩',
    SCOPE 's3://⟨bucket-of-account-b⟩'
);
SELECT count(*)
FROM 's3://⟨bucket-of-account-a⟩/⟨file⟩.parquet';
```

A secret scoped to `s3://⟨bucket⟩` also covers the same bucket spelled as `s3n://` or `s3a://`.

## Which Secret an AWS API Call Uses

Operations that act on S3 paths go through the regular scope matching above. The extension's AWS API surface — [`aws_sdk_call`]({% link docs/2.0/core_extensions/aws/interact_with_aws_sdk.md %}) and the management functions — additionally accepts an explicit secret name (the `secret` named parameter of the functions, or the `SECRET` option of `ATTACH`), which must name a secret of type `aws` or `s3`. Without a name, the call is matched against the secrets of both types:

* A call targeting a bucket or object picks the secret with the most specific matching scope, so a bucket-scoped `s3` secret signs the calls on its bucket even when a broader `aws` secret exists.
* An account-level call (one with no bucket to match) prefers a secret of type `aws` over `s3` secrets.
* Several secrets with equally specific matching scopes are refused as ambiguous; name the one to use.

## Default Credentials

A low-priority default identity is always available, for the common case where no profile or option needs to be passed: the extension registers two *default secrets* in the secret storage `aws_default` while the [`aws_default_credentials` setting]({% link docs/2.0/core_extensions/aws/settings.md %}#aws_default_credentials) is `true` (the default):

* `__aws_default_s3`: a secret of type `s3`.
* `__aws_default`: a secret of type `aws`.

Both default secrets hold the credentials that the default credential chain of the AWS SDK finds.
The default credential chain is the chain that a [`credential_chain`]({% link docs/2.0/core_extensions/aws/credential_chain.md %}) secret without `CHAIN` uses.
A default secret has the lowest priority: it is used only when no other secret matches.
For full control, create a temporary or persistent secret with explicit configuration; an explicit secret always takes precedence over the default secrets.

The default credential chain is resolved when a default secret is first used.
`duckdb_secrets()` lists both default secrets with the provider `lazy` until the default credential chain is resolved.
When the default credential chain finds no credentials, requests to S3 are sent without credentials.
When the credentials that the chain found expire, the chain is resolved again.

The default secret of type `s3` is not used when one of the following settings is not empty:

* [`s3_access_key_id`]({% link docs/2.0/configuration/overview.md %}#s3_access_key_id)
* [`s3_secret_access_key`]({% link docs/2.0/configuration/overview.md %}#s3_secret_access_key)
* [`s3_session_token`]({% link docs/2.0/configuration/overview.md %}#s3_session_token)
* [`s3_endpoint`]({% link docs/2.0/configuration/overview.md %}#s3_endpoint)

The default secrets are not used when [`enable_external_access`]({% link docs/2.0/configuration/overview.md %}#enable_external_access) is `false`.
Dropping one of the default secrets with `DROP SECRET` drops both, until the database is closed.

When `aws_default_credentials` is `false`, no default secret matches.
`aws_default_credentials` is used each time DuckDB looks up a secret of type `s3` or `aws`.
A change of `aws_default_credentials` therefore affects the next SQL statement.

## Public Buckets and Unsigned Requests

A matched secret that holds no credentials makes DuckDB send the requests in its scope *unsigned*. This is how public buckets are read on a machine that also carries credentials: a request signed with credentials that lack access to a public bucket is rejected with HTTP 403, even though anonymous access would succeed. Since an explicit secret overrides the [default secrets](#default-credentials), a credential-less secret scoped to the bucket forces anonymous access:

```sql
CREATE SECRET public_bucket (
    TYPE s3,
    PROVIDER none,
    SCOPE 's3://⟨my-public-bucket⟩'
);
SELECT count(*)
FROM 's3://⟨my-public-bucket⟩/⟨file⟩.parquet';
```

The `none` provider creates a secret without credentials; it takes no parameters beyond `SCOPE`.

> Warning When the `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` environment variables are set, one more step is currently needed: at load time, the `httpfs` extension also copies those variables into its global `s3_access_key_id` and `s3_secret_access_key` settings, and a global setting fills in any field the matched secret does not provide — including the credentials of a `PROVIDER none` secret. To guarantee unsigned requests in that situation, either disable the settings fallback with `SET enable_global_s3_configuration = false;`{:.language-sql .highlight} or create the secret with explicitly empty credentials: `CREATE SECRET public_bucket (TYPE s3, KEY_ID '', SECRET '', SCOPE 's3://⟨my-public-bucket⟩');`{:.language-sql .highlight}

Alternatively, `SET aws_default_credentials = false;`{:.language-sql .highlight} disables the default secrets altogether, so paths without an explicit secret are requested unsigned.

## Amazon RDS IAM Authentication

The `aws` extension can generate short-lived [IAM authentication tokens](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.html) for connecting to Amazon RDS and Aurora databases, exposed through a secret of type `rds`. It accepts the same [`credential_chain`]({% link docs/2.0/core_extensions/aws/credential_chain.md %}) options as an `s3` secret, plus the required `RDS_USER`, `RDS_HOST`, `RDS_PORT`, and `REGION` parameters. Unlike an `s3` secret, an `rds` secret also requires an explicit `CHAIN`:

```sql
CREATE SECRET aws_rds_secret (
    TYPE rds,
    PROVIDER credential_chain,
    CHAIN 'env;sso',
    REGION '⟨eu-west-1⟩',
    RDS_USER '⟨db_user⟩',
    RDS_HOST '⟨instance⟩.⟨identifier⟩.⟨region⟩.rds.amazonaws.com',
    RDS_PORT '5432'
);
```

> The `rds` secret _type_ is registered by the [`postgres` extension]({% link docs/2.0/core_extensions/postgres/overview.md %}), not by `aws`, so the `postgres` extension must be installed and loaded before the statement above will run. The generated IAM token is a database password with a 15-minute lifetime, separate from the AWS credentials that minted it; when a `postgres` secret references the `rds` secret via `AWS_RDS_SECRET` and sets no password, the token is generated and refreshed automatically. For the end-to-end setup, see the [Amazon RDS with IAM authentication guide]({% link docs/2.0/guides/database_integration/rds_iam.md %}) or the [Postgres secrets documentation]({% link docs/2.0/core_extensions/postgres/secrets.md %}#aws-rds-iam-authentication).
