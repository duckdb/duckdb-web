---
github_repository: https://github.com/duckdb/duckdb-aws
layout: docu
redirect_from:
- /docs/2.0/aws_extensions/aws
- /docs/2.0/core_extensions/aws/aws
- /docs/extensions/aws
- /docs/stable/extensions/aws
- /docs/stable/core_extensions/aws
- /docs/current/core_extensions/aws
- /docs/lts/core_extensions/aws
- /docs/preview/core_extensions/aws
title: AWS Extension
---

> Tip New to DuckDB on AWS? The [Getting Started with DuckDB on AWS guide]({% link docs/2.0/guides/network_cloud_storage/aws_getting_started.md %}) walks through reading and writing S3, authentication, AWS Glue, Athena, and Redshift.

> Tip Additional extensions are available for [Amazon Athena](https://aws.amazon.com/athena/) and [Amazon Redshift](https://aws.amazon.com/redshift/). These are third-party extensions developed by AWS. See the [AWS Service Extensions page]({% link docs/2.0/extensions/thirdparty_extensions/aws/overview.md %}) for details.

The `aws` extension adds functionality, e.g., authentication, on top of the `httpfs` extension's [S3 capabilities]({% link docs/2.0/core_extensions/httpfs/overview.md %}#s3-api), using the AWS SDK.

## Installing and Loading

The `aws` extension will be transparently [autoloaded]({% link docs/2.0/extensions/overview.md %}#autoloading-extensions) on first use from the official extension repository.
If you would like to install and load it manually, run:

```sql
INSTALL AND LOAD aws;
```

> In most cases, the `aws` extension works in conjunction with the [`httpfs` extension]({% link docs/2.0/core_extensions/httpfs/overview.md %}).

## Configuration and Authentication

> Tip For an overview of the available methods and guidance on which one to use, see the [S3 and AWS Authentication]({% link docs/2.0/core_extensions/httpfs/authentication.md %}) page.

The preferred way to configure and authenticate to AWS S3 endpoints is to use [secrets]({% link docs/2.0/sql/statements/create_secret.md %}).
There are two S3 secret providers:

* The `config` provider, where you supply the access key and secret manually. It is part of the `httpfs` extension and is documented in the [S3 API page]({% link docs/2.0/core_extensions/httpfs/s3api.md %}#config-provider). Use it when you already have static credentials.
* The `credential_chain` provider, described below, which fetches credentials automatically using the AWS SDK. It is provided by the `aws` extension and supports profiles, SSO, assumed roles, web identities (IRSA), and instance metadata.

The full list of S3 secret parameters that apply to *both* providers (`ENDPOINT`, `REGION`, `URL_STYLE`, `USE_SSL`, `KMS_KEY_ID`, `REQUESTER_PAYS`, …) is documented in the [S3 API page]({% link docs/2.0/core_extensions/httpfs/s3api.md %}#overview-of-s3-secret-parameters).

## `credential_chain` Provider

The `credential_chain` provider allows automatically fetching credentials using mechanisms provided by the AWS SDK. For example, to use the AWS SDK default provider:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain
);
```

To query a file using the above secret, simply query any `s3://` prefixed file.

DuckDB also allows specifying a specific chain using the `CHAIN` keyword. This takes a semicolon-separated list (`a;b;c`) of providers that will be tried in order. For example:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain,
    CHAIN 'env;config'
);
```

The possible values for `CHAIN` are the following:

* [`config`](https://sdk.amazonaws.com/cpp/api/LATEST/aws-cpp-sdk-core/html/class_aws_1_1_auth_1_1_profile_config_file_a_w_s_credentials_provider.html)
* [`sts`](https://sdk.amazonaws.com/cpp/api/LATEST/aws-cpp-sdk-core/html/class_aws_1_1_auth_1_1_s_t_s_assume_role_web_identity_credentials_provider.html)
* [`sso`](https://aws.amazon.com/what-is/sso/)
* [`env`](https://sdk.amazonaws.com/cpp/api/LATEST/aws-cpp-sdk-core/html/class_aws_1_1_auth_1_1_environment_a_w_s_credentials_provider.html)
* [`instance`](https://sdk.amazonaws.com/cpp/api/LATEST/aws-cpp-sdk-core/html/class_aws_1_1_auth_1_1_instance_profile_credentials_provider.html)
* [`process`](https://sdk.amazonaws.com/cpp/api/LATEST/aws-cpp-sdk-core/html/class_aws_1_1_auth_1_1_process_credentials_provider.html)
* `web_identity` (for [IAM Roles for Service Accounts (IRSA)](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html); see [Web Identity (IRSA)](#web-identity-irsa))

The `credential_chain` provider also allows overriding the automatically fetched config. For example, to automatically load credentials, and then override the region, run:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain,
    CHAIN config,
    REGION '⟨eu-west-1⟩'
);
```

### Selecting a Profile

To load credentials based on a named profile which is not the default (from the `AWS_PROFILE` environment variable or the default profile based on AWS SDK precedence), use the `PROFILE` parameter:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain,
    CHAIN config,
    PROFILE '⟨my_profile⟩'
);
```

This approach is equivalent to the [deprecated S3 API]({% link docs/2.0/core_extensions/httpfs/s3api_legacy_authentication.md %})'s method `load_aws_credentials('⟨my_profile⟩')`.

### Assuming a Role (STS)

To assume an IAM role, pass its ARN via `ASSUME_ROLE_ARN`. An `EXTERNAL_ID` can be supplied for the role's trust policy:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain,
    CHAIN 'sts',
    ASSUME_ROLE_ARN 'arn:aws:iam::⟨account_id⟩:role/⟨role⟩',
    EXTERNAL_ID '⟨external_id⟩',
    REGION '⟨us-east-1⟩'
);
```

> The `sts` chain value requires an `ASSUME_ROLE_ARN` value. If the selected profile itself uses STS, use `CHAIN 'config'` instead.

### Web Identity (IRSA)

For [IAM Roles for Service Accounts (IRSA)](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html) — commonly used on Amazon EKS — use the `web_identity` chain together with a role ARN and a token file. A `SESSION_NAME` can optionally be set:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain,
    CHAIN 'web_identity',
    ASSUME_ROLE_ARN 'arn:aws:iam::⟨account_id⟩:role/⟨role⟩',
    WEB_IDENTITY_TOKEN_FILE '⟨/var/run/secrets/eks.amazonaws.com/serviceaccount/token⟩'
);
```

### Single Sign-On (SSO)

DuckDB can use credentials obtained through [AWS IAM Identity Center](https://aws.amazon.com/what-is/sso/) (formerly AWS SSO). DuckDB does not perform the sign-in itself: it reads the short-lived token that the [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html) caches after you sign in. The setup therefore has three steps.

First, configure an SSO-enabled profile in `~/.aws/config`, either by running `aws configure sso` or by adding an `sso_session` and `sso_account_id` to the profile manually.

Second, sign in from the command line, which opens a browser to complete authentication and caches a temporary token locally:

```batch
aws sso login --profile ⟨my-sso-profile⟩
```

Third, create a secret that uses the `sso` chain and points at that profile. DuckDB then picks up the cached token automatically:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain,
    CHAIN 'sso',
    PROFILE '⟨my-sso-profile⟩'
);
```

The token expires after the SSO session's configured lifetime. When it does, run `aws sso login` again. You do not need to recreate the secret.

### HTTP Proxy

When credentials must be fetched through an HTTP proxy, configure it on the secret:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain,
    HTTP_PROXY '⟨proxy.example.com:8080⟩',
    HTTP_PROXY_USERNAME '⟨username⟩',
    HTTP_PROXY_PASSWORD '⟨password⟩'
);
```

### Region Resolution

If no region is provided explicitly, DuckDB resolves it from the following sources, in order:

1. The `REGION` secret parameter.
2. The `s3_region` [setting]({% link docs/2.0/configuration/overview.md %}) (`SET s3_region = '⟨region⟩'`{:.language-sql .highlight}).
3. The `AWS_REGION` environment variable.
4. The `AWS_DEFAULT_REGION` environment variable.
5. The `region` of the profile in `~/.aws/config`.

If none of these resolve, `CREATE SECRET` still succeeds, but DuckDB logs a warning:

```console
Set region explicitly using REGION 'us-east-1' in your CREATE SECRET statement, adding a region to your profile in ~/.aws/config or configure the AWS_REGION or AWS_DEFAULT_REGION environment variables.
```

### Validation

The AWS `credential_chain` provider will look for any required credentials during `CREATE SECRET` time, failing if absent/unavailable.

This behavior may be configured via the `VALIDATION` option as follows:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain,
    VALIDATION 'exists'
);
```

Two validation modes are supported:

* `exists` (default) requires present credentials.
* `none` allows `CREATE SECRET` to succeed for `credential_chain`s with no available credentials.

> `VALIDATION 'exists'` validates only the __presence__ of a credential, __not its operational readiness__. Thus, no attempt is made to
> convert into an access token, or perform a read, write, etc.

### Auto-Refresh

Some AWS endpoints require periodic refreshing of the credentials.
This can be specified with the `REFRESH auto` option:

```sql
CREATE SECRET env_test (
    TYPE s3,
    PROVIDER credential_chain,
    REFRESH auto
);
```

> When `CHAIN` is `sts` or `web_identity`, `REFRESH auto` is enabled automatically, since these credentials are short-lived.

## Amazon RDS (IAM Authentication)

The `aws` extension can generate short-lived [IAM authentication tokens](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.html) for connecting to Amazon RDS and Aurora databases, exposed through a secret of type `rds`. It accepts the same [`credential_chain`](#credential_chain-provider) options as an `s3` secret, plus the required `RDS_USER`, `RDS_HOST`, `RDS_PORT`, and `REGION` parameters. Unlike an `s3` secret, an `rds` secret also requires an explicit `CHAIN`:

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

> The `rds` secret _type_ is registered by the [`postgres` extension]({% link docs/2.0/core_extensions/postgres/overview.md %}), not by `aws`, so the `postgres` extension must be installed and loaded before the statement above will run. For the complete end-to-end setup — passing the secret to a connection via `AWS_RDS_SECRET`, attaching, and querying — see the [Amazon RDS with IAM authentication guide]({% link docs/2.0/guides/database_integration/rds_iam.md %}) or the [Postgres secrets documentation]({% link docs/2.0/core_extensions/postgres/secrets.md %}#aws-rds-iam-authentication).

## Legacy Features

> Deprecated The `load_aws_credentials` function is deprecated and is removed in later releases. Use a [secret]({% link docs/2.0/sql/statements/create_secret.md %}) with the [`credential_chain` provider](#credential_chain-provider) instead.

Prior to version 0.10.0, DuckDB did not have a [Secrets manager]({% link docs/2.0/sql/statements/create_secret.md %}), to load the credentials automatically, the AWS extension provided
a special function to load the AWS credentials in the [legacy authentication method]({% link docs/2.0/core_extensions/httpfs/s3api_legacy_authentication.md %}).

| Function | Type | Description |
|---|---|-------|
| `load_aws_credentials` | `PRAGMA` function | Loads the AWS credentials through the [AWS Default Credentials Provider Chain](https://docs.aws.amazon.com/sdk-for-java/latest/developer-guide/credentials-chain.html) |

### Load AWS Credentials (Legacy)

To load the AWS credentials, run:

```sql
CALL load_aws_credentials();
```

<div class="monospace_table"></div>

| loaded_access_key_id | loaded_secret_access_key | loaded_session_token | loaded_region |
|----------------------|--------------------------|----------------------|---------------|
| AKIAIOSFODNN7EXAMPLE | `<redacted>`             | NULL                 | us-east-2     |

The function takes a string parameter to specify a specific profile:

```sql
CALL load_aws_credentials('minio-testing-2');
```

<div class="monospace_table"></div>

| loaded_access_key_id | loaded_secret_access_key | loaded_session_token | loaded_region |
|----------------------|--------------------------|----------------------|---------------|
| minio_duckdb_user_2  | `<redacted>`             | NULL                 | NULL          |

There are several parameters to tweak the behavior of the call:

```sql
CALL load_aws_credentials('minio-testing-2', set_region = false, redact_secret = false);
```

<div class="monospace_table"></div>

| loaded_access_key_id | loaded_secret_access_key     | loaded_session_token | loaded_region |
|----------------------|------------------------------|----------------------|---------------|
| minio_duckdb_user_2  | minio_duckdb_user_password_2 | NULL                 | NULL          |

## Settings

The `aws` extension adds the following [settings]({% link docs/2.0/configuration/overview.md %}).

<!-- Start of section generated by scripts/generate_config_docs.py; edit the extension's setting descriptions instead -->

| Name | Description | Type | Default value |
|----|--------|--|---|
| [`aws_default_credentials`](#aws_default_credentials) | Use the credentials the default AWS credential chain finds when no secret matches | `BOOLEAN` | `true` |
| [`aws_network_calls_via_duckdb`](#aws_network_calls_via_duckdb) | Route all AWS SDK network calls through DuckDB's HTTP layer (httpfs transport) instead of the AWS SDK's own HTTP client. | `BOOLEAN` | `false` |

<!-- End of section generated by scripts/generate_config_docs.py -->

### `aws_default_credentials`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Use the credentials the default AWS credential chain finds when no secret matches

* Type: `BOOLEAN`
* Default: `true`
<!-- End of setting description -->

When `aws_default_credentials` is `true`, the `aws` extension provides two default secrets in the secret storage `aws_default`:

* `__aws_default_s3`: a secret of type `s3`.
* `__aws_default`: a secret of type `aws`.

Both default secrets hold the credentials that the default credential chain of the AWS SDK finds.
The default credential chain is the chain that a [`credential_chain`](#credential_chain-provider) secret without `CHAIN` uses.
A default secret is only used when no other secret matches.
An explicit secret always takes precedence over the default secrets.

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

### `aws_network_calls_via_duckdb`

<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension's setting description instead -->
Route all AWS SDK network calls through DuckDB's HTTP layer (httpfs transport) instead of the AWS SDK's own HTTP client. On native it avoids statically linking libcurl and patching its CA-certificate path; defaults to false. Always on under WebAssembly, where it defaults to true.

* Type: `BOOLEAN`
* Default: `false`
<!-- End of setting description -->

The AWS SDK sends its own HTTP requests, for example to fetch credentials or to call AWS services.
When `aws_network_calls_via_duckdb` is `false`, the AWS SDK sends these requests with its own HTTP client.
When `aws_network_calls_via_duckdb` is `true`, the AWS SDK sends these requests through the HTTP layer of DuckDB.
The HTTP layer of DuckDB needs the [`httpfs` extension]({% link docs/2.0/core_extensions/httpfs/overview.md %}) for these requests.
If the `httpfs` extension is not loaded, DuckDB tries to load it automatically.
If DuckDB cannot load the `httpfs` extension, the request raises an `Invalid Configuration Error`.

DuckDB-Wasm always sends AWS SDK requests through the HTTP layer of DuckDB.
`aws_network_calls_via_duckdb` defaults to `true` in DuckDB-Wasm.

`aws_network_calls_via_duckdb` is a global setting.
A `SET` of `aws_network_calls_via_duckdb` therefore applies to all connections.
`aws_network_calls_via_duckdb` is used each time the `aws` extension creates an AWS SDK client.
