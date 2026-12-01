---
layout: post
title: "DuckDB Scales and DuckDB in Amazon Athena"
authors:
  - The DuckDB team
thumb: "/images/blog/thumbs/duckdb-scales-and-amazon-athena.svg"
image: "/images/blog/thumbs/duckdb-scales-and-amazon-athena.png"
excerpt: "DuckDB is now available as a managed service in Amazon Athena, and DuckDB Scales lets DuckDB scale out horizontally for workloads beyond 100 TB."
tag: release
---

Today, DuckLabs made several announcements at [AWS re:Invent](https://aws.amazon.com/events/reinvent/):

* _Amazon Athena, now powered by DuckDB:_ DuckDB is now available as a managed service in [Amazon Athena](https://docs.aws.amazon.com/athena/). The service is currently in Preview, with the GA release planned for 2027.
* _DuckDB Scales:_ a DuckDB extension that allows DuckDB to scale out horizontally for workloads beyond 100 TB. DuckDB Scales is initially available in Amazon Athena, with an open-source release planned for H1 2027.
* We are also collaborating with the AWS Athena and Redshift teams to create extensions that allow DuckDB to connect to these services. The [Athena extension]({% link docs/2.0/extensions/thirdparty_extensions/aws/athena/overview.md %}) and the [Redshift extension]({% link docs/2.0/extensions/thirdparty_extensions/aws/redshift/overview.md %}) are available from the [AWS service repository]({% link docs/2.0/extensions/thirdparty_extensions/aws/overview.md %}#aws-service-repository).

For more details on Amazon Athena and DuckDB Scales, read the [press release](https://ducklabs.com/press/ducklabs-introduces-duckdb-scales/) and the [announcement blog post](https://ducklabs.com/news/2026/12/01/duckdb-scales/) on ducklabs.com.
