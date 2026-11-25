---
github_repository: https://github.com/aws/duckdb-redshift
layout: docu
redirect_from:
- /docs/2.0/aws_extensions/redshift
- /docs/2.0/core_extensions/aws/redshift
- /docs/current/core_extensions/aws/redshift
- /docs/lts/core_extensions/aws/redshift
- /docs/preview/core_extensions/aws/redshift
- /docs/stable/core_extensions/aws/redshift
- /docs/current/extensions/thirdparty_extensions/aws/redshift
- /docs/lts/extensions/thirdparty_extensions/aws/redshift
- /docs/preview/extensions/thirdparty_extensions/aws/redshift
- /docs/stable/extensions/thirdparty_extensions/aws/redshift
title: Redshift Extension
---

> Warning The `redshift` extension is not a DuckDB core extension. It is developed and maintained by AWS and distributed via the [AWS service repository, `aws.amazon.com`]({% link docs/2.0/extensions/thirdparty_extensions/aws/overview.md %}#aws-service-repository).

The `redshift` extension, developed by AWS, runs SQL queries on [Amazon Redshift](https://aws.amazon.com/redshift/) from a DuckDB session and returns the results as DuckDB tables. This allows you to offload large queries to Redshift and join their results with local data. The extension supports Redshift provisioned clusters, Redshift Serverless workgroups, and Redshift Serverless with express configuration.

The extension authenticates with IAM credentials and ships with the Amazon Redshift ODBC driver, so no separate driver installation is required.

## Installing and Loading

The `redshift` extension requires DuckDB v2.0.1. It is distributed via the [AWS service repository]({% link docs/2.0/extensions/thirdparty_extensions/aws/overview.md %}#aws-service-repository). Register the repository (this is only needed once on each machine), then install and load the extension:

```sql
CREATE EXTENSION REPOSITORY aws.amazon.com;
INSTALL AND LOAD redshift FROM aws.amazon.com;
```

> Extensions installed from a custom repository are not autoloaded, so run `LOAD redshift FROM aws.amazon.com;` in each session.

## Usage

Attach a Redshift target and run a query on it using the `redshift_query` function:

```sql
ATTACH 'redshift://⟨workgroup⟩.⟨account_id⟩.⟨region⟩.redshift-serverless.amazonaws.com/⟨database⟩' AS rs (
    TYPE redshift,
    SECRET ⟨aws_secret⟩
);
SELECT * FROM redshift_query('rs', 'SELECT current_user');
```

The query runs on Redshift using Redshift SQL syntax and semantics. Credentials can come from a secret created with the [`aws` extension]({% link docs/2.0/core_extensions/aws.md %}), the default credential chain, or a named profile.

For authentication, IAM permissions, data type mapping, settings, and troubleshooting, see the [Redshift extension for DuckDB page in the Amazon Redshift documentation](https://docs.aws.amazon.com/redshift/latest/mgmt/duckdb-redshift-extension.html).
