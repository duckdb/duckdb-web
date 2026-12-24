---
layout: docu
redirect_from:
- /docs/sql/data_types/list
- /docs/stable/sql/data_types/list
- /docs/current/sql/data_types/list
- /docs/lts/sql/data_types/list
- /docs/preview/sql/data_types/list
tested: true
title: List Data Type
---

`LIST` is a [composite data type]({% link docs/2.0/sql/data_types/overview.md %}#nested--composite-types). A value of a `LIST` data type holds any number of _elements_. `LIST` elements are addressed by a 1-based _index_. A `LIST` data type declares the data type of its elements, but not their number. Therefore, different values of a `LIST` column can have different numbers of elements. The elements can be of any data type, including `LIST` and `STRUCT` data types.

`LIST`s are similar to PostgreSQL's `ARRAY` data type. DuckDB uses the `LIST` terminology, but some [`array_` functions]({% link docs/2.0/sql/functions/list.md %}) are provided for PostgreSQL compatibility.

See the [comparison of composite data types]({% link docs/2.0/sql/data_types/overview.md %}#children).

> For storing lists with a fixed number of elements, DuckDB uses the [`ARRAY` data type]({% link docs/2.0/sql/data_types/array.md %}).

## Creating Lists

Lists can be created using the [`list_value(expr, ...)`]({% link docs/2.0/sql/functions/list.md %}#list_valuearg-) function or the equivalent bracket notation `[expr, ...]`. The expressions can be constants or arbitrary expressions. To create a list from a table column, use the [`list`]({% link docs/2.0/sql/functions/aggregates.md %}#general-aggregate-functions) aggregate function.

List of integers:

```sql
SELECT [1, 2, 3];
```

List of strings with a `NULL` value:

```sql
SELECT ['duck', 'goose', NULL, 'heron'];
```

List of lists with `NULL` values:

```sql
SELECT [['duck', 'goose', 'heron'], NULL, ['frog', 'toad'], []];
```

Create a list with the `list_value` function:

```sql
SELECT list_value(1, 2, 3);
```

Create a table with an `INTEGER` list column and a `VARCHAR` list column:

```sql
CREATE TABLE list_table (int_list INTEGER[], varchar_list VARCHAR[]);
```

## Retrieving from Lists

Retrieving one or more elements from a list can be accomplished using brackets and slicing notation, or through [list functions]({% link docs/2.0/sql/functions/list.md %}) like `list_extract`. Multiple equivalent functions are provided as aliases for compatibility with systems that refer to lists as arrays. For example, the function `array_slice`.

<div class="monospace_table"></div>

<!-- markdownlint-disable MD052 -->

| Example                                  | Result     |
|:-----------------------------------------|:-----------|
| SELECT ['a', 'b', 'c'][3]                | 'c'        |
| SELECT ['a', 'b', 'c'][-1]               | 'c'        |
| SELECT ['a', 'b', 'c'][2 + 1]            | 'c'        |
| SELECT list_extract(['a', 'b', 'c'], 3)  | 'c'        |
| SELECT ['a', 'b', 'c'][1:2]              | ['a', 'b'] |
| SELECT ['a', 'b', 'c'][:2]               | ['a', 'b'] |
| SELECT ['a', 'b', 'c'][-2:]              | ['b', 'c'] |
| SELECT list_slice(['a', 'b', 'c'], 2, 3) | ['b', 'c'] |

<!-- markdownlint-disable MD052 -->

## Comparison and Ordering

The `LIST` type can be compared using all the [comparison operators]({% link docs/2.0/sql/expressions/comparison_operators.md %}).
These comparisons can be used in [logical expressions]({% link docs/2.0/sql/expressions/logical_operators.md %})
such as `WHERE` and `HAVING` clauses, and return [`BOOLEAN` values]({% link docs/2.0/sql/data_types/boolean.md %}).

The `LIST` ordering is defined positionally using the following rules, where `min_len = min(len(l1), len(l2))`.

* **Equality.** `l1` and `l2` are equal, if `len(l1) = len(l2)` and for each `i` in `[1, min_len]`: `l1[i] = l2[i]`.
* **Less Than**. For the first index `i` in `[1, min_len]` where `l1[i] != l2[i]`:
  If `l1[i] < l2[i]`, `l1` is less than `l2`. If all values are equal, then the longer list sorts last.

`NULL` values are compared following PostgreSQL's semantics: At the top level, comparisons to `NULL`  yield `NULL`;
At lower nesting levels `NULL`s are greater than other values.

Here are some queries returning `true` for the comparison.

```sql
SELECT [1, 2] < [1, 3] AS result;
```

```sql
SELECT [[1], [2, 4, 5]] < [[2]] AS result;
```

```sql
SELECT [ ] < [1] AS result;
```

```sql
SELECT [1, 2] < [1, NULL, 4] AS result;
```

These queries return `false`.

```sql
SELECT [ ] < [ ] AS result;
```

```sql
SELECT [1, 2] < [1] AS result;
```

These queries return `NULL`.

```sql
SELECT NULL = [1] AS result;
```

## Functions

See [List Functions]({% link docs/2.0/sql/functions/list.md %}).
