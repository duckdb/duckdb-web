---
layout: docu
redirect_from:
- /docs/current/core_extensions/aws/legacy
- /docs/preview/core_extensions/aws/legacy
- /docs/stable/core_extensions/aws/legacy
title: Legacy Functions
---

## `load_aws_credentials`

Before DuckDB had a [Secrets manager]({% link docs/2.0/configuration/secrets_manager.md %}), the `aws` extension loaded AWS credentials with the `load_aws_credentials` function, which copied them into the [legacy authentication settings]({% link docs/2.0/core_extensions/httpfs/s3api_legacy_authentication.md %}).

> Deprecated The `load_aws_credentials` function has been removed. Calling it fails with an error pointing at this migration.

```sql
CALL load_aws_credentials();
```

```console
Invalid Input Error: load_aws_credentials is no longer supported. Configure AWS credentials with `CREATE SECRET cfg (TYPE S3, PROVIDER credential_chain)`. To use a named profile, add `CHAIN 'config', PROFILE 'profile_name'`. See https://duckdb.org/docs/current/core_extensions/aws.
```

## Migrating to Secrets

Create a secret with the [`credential_chain` provider]({% link docs/2.0/core_extensions/aws/credential_chain.md %}) instead. The replacement for a plain `load_aws_credentials()` call, which ran the AWS default credential provider chain, is:

```sql
CREATE SECRET aws_creds (
    TYPE s3,
    PROVIDER credential_chain
);
```

The replacement for `load_aws_credentials('⟨my_profile⟩')`, which loaded a named profile, is:

```sql
CREATE SECRET aws_creds (
    TYPE s3,
    PROVIDER credential_chain,
    CHAIN 'config',
    PROFILE '⟨my_profile⟩'
);
```

A profile that exists only in `~/.aws/credentials` (and not in `~/.aws/config`) works: both files are read and merged.

The differences to keep in mind when migrating:

* `load_aws_credentials` copied the credentials into the global `s3_*` settings and returned them (optionally unredacted). A secret keeps them in the Secrets manager instead; inspect it with `FROM duckdb_secrets();`{:.language-sql .highlight}, which redacts the sensitive fields.
* `load_aws_credentials` loaded the credentials once, statically. A `credential_chain` secret re-runs its chain when the credentials expire, as described under [Auto-Refresh]({% link docs/2.0/core_extensions/aws/credential_chain.md %}#auto-refresh).
* The `set_region` parameter has no counterpart: the secret resolves its region as described under [Region Resolution]({% link docs/2.0/core_extensions/aws/credential_chain.md %}#region-resolution), and an explicit `REGION` parameter overrides it.

In many cases, no secret is needed at all anymore: a low-priority [default secret]({% link docs/2.0/core_extensions/aws/secret_type.md %}#default-credentials) resolves the same AWS default credential provider chain lazily whenever no explicit secret claims the request.
