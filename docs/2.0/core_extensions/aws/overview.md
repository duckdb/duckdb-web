---
layout: docu
title: AWS Overview
---

DuckDB integrates with [Amazon Web Services (AWS)](https://aws.amazon.com/) through several extensions:

* The [`aws` extension]({% link docs/2.0/core_extensions/aws/aws.md %}) is a core extension that provides AWS authentication (via the AWS SDK credential chain) on top of the [`httpfs` extension]({% link docs/2.0/core_extensions/httpfs/overview.md %})'s S3 support.
* The [Athena extension]({% link docs/2.0/core_extensions/aws/athena.md %}) connects DuckDB to [Amazon Athena](https://aws.amazon.com/athena/).
* The [Redshift extension]({% link docs/2.0/core_extensions/aws/redshift.md %}) runs queries on [Amazon Redshift](https://aws.amazon.com/redshift/) and returns the results to DuckDB.

The Athena and Redshift extensions are developed by AWS and distributed via the [AWS service repository]({% link docs/2.0/core_extensions/aws/aws_service_repository.md %}).

For an overview of authentication methods, see the [S3 and AWS Authentication]({% link docs/2.0/core_extensions/httpfs/authentication.md %}) page.
