---
layout: post
title: "DuckDB CSV Identifier Joins with Mixed Key Types"
authors:
  - Spreadsheet to App
tag: article
category: community
excerpt: "A three-row reproducible DuckDB exercise showing how mixed join-key types can duplicate payments and a late cast can hide a wrong match."
venue: "Spreadsheet to App"
---

|-------|-------|
| **Article** | [DuckDB CSV identifier joins with mixed key types](https://spreadsheettoapp.ai/guides/duckdb-csv-identifier-joins) |

The exercise uses DuckDB 2.0.1, a downloadable three-row CSV, and self-contained SQL to demonstrate combination casting during equality joins. Text identifiers `001` and `1` are distinct until one input is converted to integers. The mixed-type left join yields five rows instead of three and a total of 250 instead of 150. Casting the integer keys back to text restores the original row count and total, but one payment still matches the wrong site. The examples show why verifying individual key-to-record matches matters in addition to aggregate checks.
