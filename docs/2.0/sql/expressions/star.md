---
layout: docu
railroad: expressions/star.js
redirect_from:
- /docs/sql/expressions/star
- /docs/stable/sql/expressions/star
- /docs/current/sql/expressions/star
- /docs/lts/sql/expressions/star
- /docs/preview/sql/expressions/star
tested: true
title: Star Expression
---

## Syntax

<div id="rrdiagram"></div>

The `*` expression can be used in a `SELECT` statement to select all columns that are projected in the `FROM` clause.

<!-- test:setup
CREATE TABLE tbl (id INTEGER, col INTEGER, col1 INTEGER, col2 INTEGER);
CREATE TABLE other_tbl (id INTEGER, col INTEGER);
INSERT INTO tbl VALUES (1, 10, 1000, 2000);
INSERT INTO other_tbl VALUES (1, 5);
-->

```sql
SELECT *
FROM tbl;
```

### `TABLE.*` and `STRUCT.*`

The `*` expression can be prepended by a table name to select only columns from that table.

```sql
SELECT tbl.*
FROM tbl
JOIN other_tbl USING (id);
```

Similarly, the `*` expression can also be used to retrieve all keys from a struct as separate columns.
This is particularly useful when a prior operation creates a struct of unknown shape, or if a query must handle any potential struct keys.
See the [`STRUCT` data type]({% link docs/2.0/sql/data_types/struct.md %}) and [`STRUCT` functions]({% link docs/2.0/sql/functions/struct.md %}) pages for more details on working with structs.

For example:

```sql
SELECT st.* FROM (SELECT {'x': 1, 'y': 2, 'z': 3} AS st);
```

| x | y | z |
|--:|--:|--:|
| 1 | 2 | 3 |


### `EXCLUDE` Clause

`EXCLUDE` allows you to exclude specific columns from the `*` expression.

```sql
SELECT * EXCLUDE (col)
FROM tbl;
```

> New As of DuckDB 2.0, `EXCEPT` is accepted as a synonym for `EXCLUDE`, matching the SQL-standard and BigQuery spelling. The two keywords are interchangeable and may be mixed in the same query.
>
> ```sql
> SELECT * EXCEPT (col)
> FROM tbl;
> ```

### `REPLACE` Clause

`REPLACE` allows you to replace specific columns by alternative expressions.

```sql
SELECT * REPLACE (col1 / 1_000 AS col1, col2 / 1_000 AS col2)
FROM tbl;
```

### `RENAME` Clause

`RENAME` allows you to replace specific columns.

```sql
SELECT * RENAME (col1 AS height, col2 AS width)
FROM tbl;
```

### Column Filtering via Pattern Matching Operators

The [pattern matching operators]({% link docs/2.0/sql/functions/pattern_matching.md %}) `LIKE`, `GLOB`, `SIMILAR TO`, and their variants allow you to select columns by matching their names to patterns.

```sql
SELECT * LIKE 'col%'
FROM tbl;
```

```sql
SELECT * GLOB 'col*'
FROM tbl;
```

```sql
SELECT * SIMILAR TO 'col.'
FROM tbl;
```

The `NOT` variants of these operators are also supported to exclude columns that match the pattern:

```sql
SELECT * NOT SIMILAR TO 'col.'
FROM tbl;
```

<!-- ref: duckdb/duckdb#19217 duckdb/duckdb-web#6231 -->

On a qualified star, the operators match only the columns of that table:

```sql
SELECT tbl.* LIKE 'col%'
FROM tbl
JOIN other_tbl USING (id);
```

| col | col1 | col2 |
|----:|-----:|-----:|
| 10  | 1000 | 2000 |

A [`COLUMNS` expression](#columns-expression) does not accept a star with a pattern matching operator: `COLUMNS(tbl.* LIKE 'col%')` raises a Binder Error.
To apply an expression to the matched columns, filter them in a subquery and use `COLUMNS(*)` on its result:

```sql
SELECT sum(COLUMNS(*))
FROM (
    SELECT tbl.* LIKE 'col%'
    FROM tbl
    JOIN other_tbl USING (id)
) AS matched;
```

| col | col1 | col2 |
|----:|-----:|-----:|
| 10  | 1000 | 2000 |

## `COLUMNS` Expression


The `COLUMNS` expression is similar to the regular star expression, but additionally allows you to execute the same expression on the resulting columns.

```sql
CREATE TABLE numbers (id INTEGER, number INTEGER);
INSERT INTO numbers VALUES (1, 10), (2, 20), (3, NULL);
SELECT min(COLUMNS(*)), count(COLUMNS(*)) FROM numbers;
```

| id | number | id | number |
|---:|-------:|---:|-------:|
| 1  | 10     | 3  | 2      |

```sql
SELECT
    min(COLUMNS(* REPLACE (number + id AS number))),
    count(COLUMNS(* EXCLUDE (number)))
FROM numbers;
```

| id | min((number + id)) | id |
|---:|-----------------------------:|---:|
| 1  | 11                           | 3  |

`COLUMNS` expressions can also be combined, as long as they contain the same star expression:

```sql
SELECT COLUMNS(*) + COLUMNS(*) FROM numbers;
```

| id | number |
|---:|-------:|
| 2  | 20     |
| 4  | 40     |
| 6  | NULL   |


### `COLUMNS` Expression in a `WHERE` Clause

`COLUMNS` expressions can also be used in `WHERE` clauses. The conditions are applied to all columns and are combined using the logical `AND` operator.

```sql
SELECT *
FROM (
    SELECT 'a', 'a'
    UNION ALL
    SELECT 'a', 'b'
    UNION ALL
    SELECT 'b', 'b'
) _(x, y)
WHERE COLUMNS(*) = 'a'; -- equivalent to: x = 'a' AND y = 'a'
```

| x | y |
|--:|--:|
| a | a |

To combine conditions using the logical `OR` operator, you can `UNPACK` the `COLUMNS` expression into the variadic `greatest` function.

```sql
SELECT *
FROM (
    SELECT 'a', 'a'
    UNION ALL
    SELECT 'a', 'b'
    UNION ALL
    SELECT 'b', 'b'
) _(x, y)
WHERE greatest(UNPACK(COLUMNS(*) = 'a')); -- equivalent to: x = 'a' OR y = 'a'
```

| x | y |
|--:|--:|
| a | a |
| a | b |

### `COLUMNS` Expression in `DISTINCT ON`

`COLUMNS` expressions can be used in [`DISTINCT ON`]({% link docs/2.0/sql/query_syntax/select.md %}#distinct-on-clause) clauses to specify distinct columns by pattern:

```sql
SELECT DISTINCT ON (COLUMNS('x|y')) *
FROM (VALUES (1, 2, 'a'), (1, 2, 'b'), (3, 4, 'c')) t(x, y, z);
```

| x | y | z |
|--:|--:|---|
| 1 | 2 | a |
| 3 | 4 | c |

### Regular Expressions in a `COLUMNS` Expression

`COLUMNS` expressions don't currently support the pattern matching operators, but they do support regular expression matching by simply passing a string constant in place of the star:

```sql
SELECT COLUMNS('(id|numbers?)') FROM numbers;
```

| id | number |
|---:|-------:|
| 1  | 10     |
| 2  | 20     |
| 3  | NULL   |

### Renaming Columns with Regular Expressions in a `COLUMNS` Expression

The matches of capture groups in regular expressions can be used to rename matching columns.
The capture groups are one-indexed; `\0` is the original column name.

For example, to select the first three letters of column names, run:

```sql
SELECT COLUMNS('(\w{3}).*') AS '\1' FROM numbers;
```

| num  |
|-----:|
| 10   |
| 20   |
| NULL |

To remove a colon (`:`) character in the middle of a column name, run:

<!-- test:setup DROP TABLE tbl; -->

```sql
CREATE TABLE tbl ("Foo:Bar" INTEGER, "Foo:Baz" INTEGER, "Foo:Qux" INTEGER);
SELECT COLUMNS('(\w*):(\w*)') AS '\1\2' FROM tbl;
```

To add the original column name to the expression alias, run:

```sql
SELECT min(COLUMNS(*)) AS "min_\0" FROM numbers;
```

| min_id | min_number |
|-------:|-----------:|
|      1 |         10 |

### `COLUMNS` Lambda Function

`COLUMNS` also supports passing in a [lambda function]({% link docs/2.0/sql/functions/lambda.md %}).
The lambda function is evaluated for all columns present in the `FROM` clause.
Only columns for which the lambda function evaluates to `TRUE` are retained, and discarded otherwise.

`COLUMNS`-clause lambdas have a mandatory parameter that receives the column name.
Optionally, a second parameter may be declared to receive the (1-based) index of the column.
`COLUMNS`-clause lambdas allow the execution of arbitrary expressions in order to select and rename columns.

```sql
SELECT COLUMNS(lambda c: c LIKE '%num%') FROM numbers;
```

| number |
|-------:|
| 10     |
| 20     |
| NULL   |


### `COLUMNS` List

`COLUMNS` also supports passing in a list of column names.

```sql
SELECT COLUMNS(['id', 'number']) FROM numbers;
```

| id | number |
|---:|-------:|
| 1  | 10   |
| 2  | 20   |
| 3  | NULL |

<!-- ref: duckdb/duckdb#19217 duckdb/duckdb-web#6231 -->

A star can be used as the list of column names in a [list comprehension]({% link docs/2.0/sql/functions/list.md %}#list-comprehension).
This allows selecting columns with the pattern matching operators inside a `COLUMNS` expression:

```sql
SELECT COLUMNS([c for c in (*) if c LIKE 'col%'])
FROM tbl;
```

| col | col1 | col2 |
|----:|-----:|-----:|
| 10  | 1000 | 2000 |

The star can have an `EXCLUDE` clause. A `REPLACE` clause raises a Binder Error.

In a join, a name that occurs in both tables selects both columns:

```sql
SELECT COLUMNS([c for c in (*) if c LIKE 'col%'])
FROM tbl
JOIN other_tbl USING (id);
```

| col | col1 | col2 | col |
|----:|-----:|-----:|----:|
| 10  | 1000 | 2000 | 5   |

To select matching columns from one table only, filter them in a subquery, as shown in [Column Filtering via Pattern Matching Operators](#column-filtering-via-pattern-matching-operators).

## Unpacking a `COLUMNS` Expression

By wrapping a `COLUMNS` expression in `UNPACK`, the columns expand into a parent expression, much like the [iterable unpacking behavior in Python](https://peps.python.org/pep-3132/).

Without `UNPACK`, operations on the `COLUMNS` expression are applied to each column separately:

```sql
SELECT coalesce(COLUMNS(['a', 'b', 'c'])) AS result
FROM (SELECT NULL a, 42 b, true c);
```

| result | result | result |
|--------|-------:|-------:|
| NULL   | 42     | true   |

With `UNPACK`, the `COLUMNS` expression is expanded into its parent expression, `coalesce` in the example above, which results in a single column:

```sql
SELECT coalesce(UNPACK(COLUMNS(['a', 'b', 'c']))) AS result
FROM (SELECT NULL AS a, 42 AS b, true AS c);
```

| result |
|-------:|
| 42     |

The `UNPACK` keyword may be replaced by `*`, [matching Python syntax](https://peps.python.org/pep-3132/), when it is applied directly to the `COLUMNS` expression without any intermediate operations.

```sql
SELECT coalesce(*COLUMNS(*)) AS result
FROM (SELECT NULL a, 42 AS b, true AS c);
```

| result |
|-------:|
| 42     |

> Warning In the following example, replacing `UNPACK` by `*` results in a syntax error:
>
> ```sql
> SELECT greatest(UNPACK(COLUMNS(*) + 1)) AS result
> FROM (SELECT 1 AS a, 2 AS b, 3 AS c);
> ```
>
> | result |
> |-------:|
> | 4      |

## `STRUCT.*`

The `*` expression can also be used to retrieve all keys from a struct as separate columns.
This is particularly useful when a prior operation creates a struct of unknown shape, or if a query must handle any potential struct keys.
See the [`STRUCT` data type]({% link docs/2.0/sql/data_types/struct.md %}) and [`STRUCT` functions]({% link docs/2.0/sql/functions/struct.md %}) pages for more details on working with structs.

For example:

```sql
SELECT st.* FROM (SELECT {'x': 1, 'y': 2, 'z': 3} AS st);
```

| x | y | z |
|--:|--:|--:|
| 1 | 2 | 3 |
