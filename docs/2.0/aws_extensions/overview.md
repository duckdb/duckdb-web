---
layout: docu
redirect_from:
- /docs/2.0/core_extensions/aws/overview
title: AWS Overview
---

DuckDB integrates with [Amazon Web Services (AWS)](https://aws.amazon.com/) through several extensions:

* The [`aws` extension]({% link docs/2.0/aws_extensions/aws.md %}) is a core extension that provides AWS authentication (via the AWS SDK credential chain) on top of the [`httpfs` extension]({% link docs/2.0/core_extensions/httpfs/overview.md %})'s S3 support.
* The [Athena extension]({% link docs/2.0/aws_extensions/athena.md %}) connects DuckDB to [Amazon Athena](https://aws.amazon.com/athena/).
* The [`glue` extension]({% link docs/2.0/aws_extensions/glue.md %}) is a core extension that attaches an [AWS Glue Data Catalog](https://docs.aws.amazon.com/glue/latest/dg/catalog-and-crawler.html) as a DuckDB database.
* The [Redshift extension]({% link docs/2.0/aws_extensions/redshift.md %}) runs queries on [Amazon Redshift](https://aws.amazon.com/redshift/) and returns the results to DuckDB.

The Athena and Redshift extensions are developed by AWS and distributed via the [AWS service repository]({% link docs/2.0/aws_extensions/aws_service_repository.md %}).

For an overview of authentication methods, see the [S3 and AWS Authentication]({% link docs/2.0/core_extensions/httpfs/authentication.md %}) page.
