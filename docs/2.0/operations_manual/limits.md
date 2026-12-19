---
layout: docu
redirect_from:
- /docs/operations_manual/limits
- /docs/stable/operations_manual/limits
- /docs/current/operations_manual/limits
- /docs/lts/operations_manual/limits
- /docs/preview/operations_manual/limits
title: Limits
---

This page contains DuckDB's built-in limit values.
To check the value of a setting on your system, use the `current_setting` function.

## Limit Values

| Limit | Default value | Configuration option | Comment |
|---|---|---|---|
| Array size | 100000 | - | |
| BLOB size | 4 GB | - | |
| Expression depth | 1000 | [`max_expression_depth`]({% link docs/2.0/configuration/overview.md %}#max_expression_depth) | |
| Memory allocation for a vector | 128 GB | - | |
| Memory use | 80% of RAM | [`memory_limit`]({% link docs/2.0/configuration/pragmas.md %}#memory-limit) | Note: This limit only applies to the buffer manager. |
| String size | 4 GB | - | |
| Temporary directory size | 90% of available disk space | [`max_temp_directory_size`]({% link docs/2.0/configuration/overview.md %}#max_temp_directory_size) | |

## Size of Database Files

DuckDB doesn't have a practical limit for the size of a single DuckDB database file.
We have database files using 15 TB+ of disk space and they work fine.
However, connecting to such a huge database may take a few seconds and [checkpointing]({% link docs/2.0/sql/statements/checkpoint.md %}) can be slower.
