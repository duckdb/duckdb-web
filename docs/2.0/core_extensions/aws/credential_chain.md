---
layout: docu
redirect_from:
- /docs/current/core_extensions/aws/credential_chain
- /docs/preview/core_extensions/aws/credential_chain
- /docs/stable/core_extensions/aws/credential_chain
title: "AWS Secret Type: credential_chain Provider"
---

The `credential_chain` provider creates secrets whose credentials are fetched automatically through mechanisms provided by the AWS SDK. For example, to use the AWS SDK default provider chain:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain
);
```

To query a file using the above secret, simply query any `s3://` prefixed file. The provider is registered for the secret types `s3`, `r2`, `gcs`, `aws`, and [`rds`]({% link docs/2.0/core_extensions/aws/secret_type.md %}#amazon-rds-iam-authentication); which secret a query uses is explained on the [AWS Secret Type page]({% link docs/2.0/core_extensions/aws/secret_type.md %}).

## Specifying a Chain

DuckDB also allows specifying a specific chain using the `CHAIN` keyword. This takes a semicolon-separated list (`a;b;c`) of providers that will be tried in order. For example:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain,
    CHAIN 'env;config'
);
```

The possible values for `CHAIN` are the following:

| Value | Credential source |
|---|-------|
| `config` | The AWS configuration files (`~/.aws/config` and `~/.aws/credentials`); see [Selecting a Profile](#selecting-a-profile) |
| `env` | The `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and `AWS_SESSION_TOKEN` environment variables |
| `sts` | An assumed IAM role; see [Assuming a Role (STS)](#assuming-a-role-sts) |
| `web_identity` | A web identity token file, as used by IAM Roles for Service Accounts; see [Web Identity (IRSA)](#web-identity-irsa) |
| `sso` | The token cached by `aws sso login`; see [Single Sign-On (SSO)](#single-sign-on-sso) |
| `container` | The container credentials endpoint of Amazon ECS or EKS Pod Identity; see [Container Credentials](#container-credentials) |
| `instance` | The EC2 instance metadata service, for instances running with an instance profile |
| `process` | The external command configured as `credential_process` in the selected profile |

Without `CHAIN`, the provider runs the [AWS SDK default provider chain](https://docs.aws.amazon.com/sdkref/latest/guide/standardized-credentials.html), which covers the environment variables, the configuration files (including SSO sessions and `credential_process`), container credentials, and the instance metadata service, in the SDK's standard order.

## Overriding the Fetched Configuration

The `credential_chain` provider also allows overriding the automatically fetched values. For example, to automatically load credentials and then override the region, run:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain,
    CHAIN config,
    REGION '⟨eu-west-1⟩'
);
```

Besides `REGION`, a `credential_chain` secret accepts the same parameters as the httpfs `config` provider — `KEY_ID`, `SECRET`, `SESSION_TOKEN`, `ENDPOINT`, `URL_STYLE`, `USE_SSL`, `REQUESTER_PAYS`, and the server-side encryption parameters `KMS_KEY_ID` and `SSE_C_KEY` — so a secret can fetch its identity automatically and still write encrypted objects or read requester-pays buckets. The parameters are documented in the [overview of S3 secret parameters]({% link docs/2.0/core_extensions/httpfs/s3api.md %}#overview-of-s3-secret-parameters).

## Selecting a Profile

To load credentials based on a named profile which is not the default (from the `AWS_PROFILE` environment variable or the default profile based on AWS SDK precedence), use the `PROFILE` parameter:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain,
    CHAIN config,
    PROFILE '⟨my_profile⟩'
);
```

The profile is looked up in both the config file (`AWS_CONFIG_FILE`, default `~/.aws/config`) and the shared credentials file (`AWS_SHARED_CREDENTIALS_FILE`, default `~/.aws/credentials`), and the two are merged, so a profile that exists only in the credentials file works. A profile whose `role_arn` points at an IAM role is resolved by assuming that role.

> The `config` chain reads static keys and role configuration from the profile, but does not run an external `credential_process` command. For a profile whose credentials come from a `credential_process`, use `CHAIN 'process', PROFILE '⟨my_profile⟩'`{:.language-sql .highlight} instead.

## Assuming a Role (STS)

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

## Web Identity (IRSA)

For [IAM Roles for Service Accounts (IRSA)](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html) — commonly used on Amazon EKS — use the `web_identity` chain together with a role ARN and a token file:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain,
    CHAIN 'web_identity',
    ASSUME_ROLE_ARN 'arn:aws:iam::⟨account_id⟩:role/⟨role⟩',
    WEB_IDENTITY_TOKEN_FILE '⟨/var/run/secrets/eks.amazonaws.com/serviceaccount/token⟩'
);
```

A `SESSION_NAME` can optionally be set; it becomes the role session name of the `AssumeRoleWithWebIdentity` call. When the role ARN and token file are omitted, they are read from the `AWS_ROLE_ARN` and `AWS_WEB_IDENTITY_TOKEN_FILE` environment variables, which EKS sets automatically for pods with an associated service account.

## Single Sign-On (SSO)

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

## Container Credentials

On Amazon ECS and with [EKS Pod Identity](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html), the container runtime advertises a local credentials endpoint through the `AWS_CONTAINER_CREDENTIALS_RELATIVE_URI` or `AWS_CONTAINER_CREDENTIALS_FULL_URI` environment variable. The `container` chain fetches the task's or pod's role credentials from that endpoint:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain,
    CHAIN 'container'
);
```

A chain consisting only of `container` fails when neither environment variable is set. In a longer chain such as `'container;config'`, the `container` entry is skipped silently when no endpoint is advertised, so the same statement works inside and outside of a container.

## HTTP Proxy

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

## Endpoints from the AWS Configuration

A `credential_chain` secret of type `s3` resolves a [configured service endpoint](https://docs.aws.amazon.com/sdkref/latest/guide/feature-ss-endpoints.html) the way the AWS SDKs do, in this order:

1. The `AWS_ENDPOINT_URL_S3` environment variable.
2. The `AWS_ENDPOINT_URL` environment variable.
3. `endpoint_url` under the profile's `services` section in `~/.aws/config`.
4. `endpoint_url` set directly on the profile.

An explicit `ENDPOINT` in the `CREATE SECRET` statement overrides all of these. The profile's `addressing_style` key is not read; use `URL_STYLE 'path'` in the `CREATE SECRET` statement when the endpoint needs path-style requests. Secrets created with the `config` secret provider (without `PROVIDER credential_chain`) do not read the AWS configuration files at all.

## Region Resolution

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

A missing or wrong region is the most common cause of S3 requests failing with HTTP 400 (`Bad Request`) or HTTP 301 (`Moved Permanently`): requests must be signed for the region the bucket lives in. When a request fails this way, the error message reports the configured region and, when S3 discloses it, the bucket's correct region.

## Validation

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

## Auto-Refresh

Most chains hand out temporary credentials that expire within hours, and a `credential_chain` secret can always re-run its chain, so refreshing is enabled by default: when a request fails because the credentials expired, DuckDB re-runs the chain of the secret and retries the request once.

An explicit `REFRESH 'none'` opts out of this behavior:

```sql
CREATE OR REPLACE SECRET secret (
    TYPE s3,
    PROVIDER credential_chain,
    REFRESH 'none'
);
```

`REFRESH` accepts `'auto'` (the default) and `'none'`. The secret records when the fetched credentials expire; consumers such as the [`iceberg` extension]({% link docs/2.0/core_extensions/iceberg/overview.md %}) use this to refresh proactively before the expiry.

## DuckDB-Wasm

Under [DuckDB-Wasm]({% link docs/2.0/clients/wasm/overview.md %}), the `instance` chain is not available: the EC2 instance metadata service cannot be reached from a browser. The default provider chain is reduced to `env;config`, and all credential requests travel through DuckDB's own HTTP layer (see [`aws_network_calls_via_duckdb`]({% link docs/2.0/core_extensions/aws/settings.md %}#aws_network_calls_via_duckdb)).
