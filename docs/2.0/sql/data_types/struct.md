---
layout: docu
redirect_from:
- /docs/sql/data_types/struct
- /docs/stable/sql/data_types/struct
- /docs/current/sql/data_types/struct
- /docs/lts/sql/data_types/struct
- /docs/preview/sql/data_types/struct
tested: true
title: Struct Data Type
---

`STRUCT` is a [composite data type]({% link docs/2.0/sql/data_types/overview.md %}#nested--composite-types). A value of a `STRUCT` data type holds _entries_, also called _fields_. `STRUCT` entries are addressed by a _key_, also called a _field name_. `STRUCT` keys are case-insensitive `VARCHAR`s. A `STRUCT` data type declares the key and the data type of each of its entries, in order. Therefore, all values of a `STRUCT` column have the same keys, and the keys are part of the *schema*.

`STRUCT`s are typically used to nest multiple columns into a single column, and the entries can be of any data type, including other `STRUCT`s and `LIST`s.

`STRUCT`s are similar to PostgreSQL's `ROW` data type. The key difference is that DuckDB `STRUCT`s require the same keys in each row of a `STRUCT` column. This allows DuckDB to provide significantly improved performance by fully utilizing its vectorized execution engine, and also enforces data type consistency for improved correctness. The entries of a [tuple](#tuples) are addressed by index rather than by key. Tuples can be created using the `row` function or the `(expr, ...)` notation. See an example below and the [`STRUCT` functions documentation]({% link docs/2.0/sql/functions/struct.md %}) for details.

See the [comparison of composite data types]({% link docs/2.0/sql/data_types/overview.md %}#children).

## Creating Structs

Structs can be created using the [`struct_pack(name := expr, ...)`]({% link docs/2.0/sql/functions/struct.md %}) function, the equivalent array notation `{'name': expr, ...}`, or using a row variable. To create a struct whose entries are addressed by index, use a [tuple](#tuples).

Create a struct using the `struct_pack` function. Note the lack of single quotes around the keys and the use of the `:=` operator:

```sql
SELECT struct_pack(key1 := 'value1', key2 := 42) AS s;
```

Create a struct using the array notation:

```sql
SELECT {'key1': 'value1', 'key2': 42} AS s;
```

Create a struct using a row variable:

```sql
SELECT d AS s FROM (SELECT 'value1' AS key1, 42 AS key2) d;
```

Create a struct of integers:

```sql
SELECT {'x': 1, 'y': 2, 'z': 3} AS s;
```

Create a struct of strings with a `NULL` value:

```sql
SELECT {'yes': 'duck', 'maybe': 'goose', 'huh': NULL, 'no': 'heron'} AS s;
```

Create a struct with a different data type for each entry:

```sql
SELECT {'key1': 'string', 'key2': 1, 'key3': 12.345} AS s;
```

Create a struct of structs with `NULL` values:

```sql
SELECT {
        'birds': {'yes': 'duck', 'maybe': 'goose', 'huh': NULL, 'no': 'heron'},
        'aliens': NULL,
        'amphibians': {'yes': 'frog', 'maybe': 'salamander', 'huh': 'dragon', 'no': 'toad'}
    } AS s;
```

> New As of DuckDB 2.0, a `STRUCT` data type may be empty. The bare name `STRUCT` denotes an empty struct, so both `NULL::STRUCT` and `CREATE TABLE t (s STRUCT)` are valid, and `struct_pack()` with no arguments returns `{}` (whereas `row()` with no arguments returns the empty tuple `()`). Note that `STRUCT()` with empty parentheses remains a syntax error, and `unnest` and `struct_extract` raise an error on an empty struct. Persisting an empty struct into a pre-2.0 database format is not supported.

```sql
SELECT struct_pack() AS s;
```

## Adding or Updating Entries of Structs

The `struct_update` function adds new entries and updates existing ones:

```sql
SELECT struct_update({'a': 1, 'b': 2}, b := 3, c := 4) AS s;
```

The `struct_insert` function adds new entries but does not update existing ones.

## Retrieving from Structs

Retrieving a value from a struct can be accomplished using dot notation, bracket notation, or through [struct functions]({% link docs/2.0/sql/functions/struct.md %}) like `struct_extract`.

Dot notation retrieves the value of the entry addressed by a key. In the following query, the subquery generates a struct column `a`, and `a.x` retrieves the value of its entry `x`.

```sql
SELECT a.x FROM (SELECT {'x': 1, 'y': 2, 'z': 3} AS a);
```

A key that contains a space is wrapped in double quotes (`"`):

```sql
SELECT a."x space" FROM (SELECT {'x space': 1, 'y': 2, 'z': 3} AS a);
```

Bracket notation may also be used. `STRUCT` keys are resolved at bind time. Therefore, the key in brackets must be a constant expression, typically a string literal:

```sql
SELECT a['x space'] FROM (SELECT {'x space': 1, 'y': 2, 'z': 3} AS a);
```

The value of a [SQL-level variable]({% link docs/2.0/sql/statements/set_variable.md %}), read with `getvariable`, is also a constant expression:

```sql
SET VARIABLE key = 'x space';
SELECT a[getvariable('key')] FROM (SELECT {'x space': 1, 'y': 2, 'z': 3} AS a);
```

The `struct_extract` function is also equivalent. This returns 1:

```sql
SELECT struct_extract({'x space': 1, 'y': 2, 'z': 3}, 'x space');
```

### `unnest` / `STRUCT.*`

Rather than retrieving a single entry from a struct, the `unnest` special function retrieves all entries of a struct as separate columns.
This is particularly useful when a prior operation creates a struct of unknown shape, or if a query must handle any potential struct keys:

```sql
SELECT unnest(a)
FROM (SELECT {'x': 1, 'y': 2, 'z': 3} AS a);
```

| x | y | z |
|--:|--:|--:|
| 1 | 2 | 3 |

The same can be achieved with the star notation (`*`), which additionally allows [modifications of the returned columns]({% link docs/2.0/sql/expressions/star.md %}):

```sql
SELECT a.* EXCLUDE ('y')
FROM (SELECT {'x': 1, 'y': 2, 'z': 3} AS a);
```

| x | z |
|--:|--:|
| 1 | 3 |

> Warning The star notation is currently limited to top-level struct columns and non-aggregate expressions.

## Dot Notation Order of Operations

Referring to structs with dot notation can be ambiguous with referring to schemas and tables. In general, DuckDB looks for columns first, then for struct keys within columns. DuckDB resolves references in these orders, using the first match to occur:

### No Dots

<!-- test:setup
CREATE TABLE tbl (part1 STRUCT(part2 STRUCT(part3 INTEGER)));
INSERT INTO tbl VALUES ({'part2': {'part3': 42}});
-->

```sql
SELECT part1
FROM tbl;
```

1. `part1` is a column

### One Dot

```sql
SELECT part1.part2
FROM tbl;
```

1. `part1` is a table, `part2` is a column
2. `part1` is a column, `part2` is a key of that column

### Two (or More) Dots

```sql
SELECT part1.part2.part3
FROM tbl;
```

1. `part1` is a schema, `part2` is a table, `part3` is a column
2. `part1` is a table, `part2` is a column, `part3` is a key of that column
3. `part1` is a column, `part2` is a key of that column, `part3` is a key of the `part2` entry

Any extra parts (e.g., `.part4.part5`, etc.) are always treated as keys.

## Tuples

> New The `TUPLE` data type was introduced in DuckDB 2.0. In earlier versions, unnamed structs were `STRUCT` values with empty keys.

A `TUPLE` data type resembles a `STRUCT` data type. However, `TUPLE` entries are addressed by a 1-based _index_ rather than by a key. Tuples are created using the `row` function or, if there are at least two expressions, using parentheses:

```sql
SELECT row(x, x + 1, y) AS t FROM (SELECT 1 AS x, 'a' AS y) AS s;
```

```text
┌──────────────────────────────────┐
│                t                 │
│ tuple(integer, integer, varchar) │
├──────────────────────────────────┤
│ (1, 2, a)                        │
└──────────────────────────────────┘
```

If using multiple expressions, the `row` function is optional. The following query returns the same result as the previous one:

```sql
SELECT (x, x + 1, y) AS t FROM (SELECT 1 AS x, 'a' AS y);
```

A single-entry tuple can be created with `row(x)` or with a trailing comma, `(x,)`.

The data type of a tuple is written as `TUPLE(⟨type_1⟩, ..., ⟨type_n⟩)`:

```sql
SELECT typeof((1, 'a')) AS type;
```

```text
TUPLE(INTEGER, VARCHAR)
```

### Accessing Tuple Entries

`TUPLE` entries are accessed by index using the bracket notation or the `struct_extract` and `struct_extract_at` functions. Dot notation is not supported, as `TUPLE` entries are not addressed by key:

```sql
SELECT t[1] AS first, struct_extract_at(t, 2) AS second
FROM (SELECT (42, 'duck') AS t);
```

```text
┌───────┬─────────┐
│ first │ second  │
│ int32 │ varchar │
├───────┼─────────┤
│    42 │ duck    │
└───────┴─────────┘
```

### Tuples in Tables

Tuples can be stored in tables, either by declaring a `TUPLE` column or by using `CREATE TABLE ... AS`:

```sql
CREATE TABLE t2 AS SELECT row('a') AS t;
SELECT column_name, column_type FROM (DESCRIBE t2);
```

```text
┌─────────────┬────────────────┐
│ column_name │  column_type   │
│   varchar   │    varchar     │
├─────────────┼────────────────┤
│ t           │ TUPLE(VARCHAR) │
└─────────────┴────────────────┘
```

When written to file formats without a tuple data type, such as Parquet, tuples are stored as structs with the generated keys `element1`, `element2`, etc.

### Casting between Tuples and Structs

Tuples can be cast to structs with the same number of entries, and vice versa. The entries are matched by index:

```sql
SELECT
    (1, 'a')::STRUCT(id INTEGER, name VARCHAR) AS s,
    {'id': 1, 'name': 'a'}::TUPLE(INTEGER, VARCHAR) AS t;
```

```text
┌────────────────────────────────────┬─────────────────────────┐
│                 s                  │            t            │
│ struct(id integer, "name" varchar) │ tuple(integer, varchar) │
├────────────────────────────────────┼─────────────────────────┤
│ {'id': 1, 'name': a}               │ (1, a)                  │
└────────────────────────────────────┴─────────────────────────┘
```

This allows inserting tuples into `STRUCT` columns:

```sql
CREATE TABLE t1 (s STRUCT(v VARCHAR, i INTEGER));
INSERT INTO t1 VALUES (row('a', 42));
SELECT * FROM t1;
```

The table will contain a single entry:

<!-- test:result -->

```text
{'v': a, 'i': 42}
```

The following produces the same result as above:

<!-- test:setup DROP TABLE t1; -->

```sql
CREATE TABLE t1 AS (
    SELECT row('a', 42)::STRUCT(v VARCHAR, i INTEGER) AS s
);
```

Casting between a tuple and a struct with a different number of entries fails.

## Casting between Structs

When casting between structs, at least one key must match. Therefore, the following query will fail:

```sql
SELECT a::STRUCT(y INTEGER) AS b
FROM
    (SELECT {'x': 42} AS a);
```

```console
Binder Error:
STRUCT to STRUCT cast must have at least one matching member
```

A workaround for this is to use [`struct_pack`](#creating-structs) instead:

```sql
SELECT struct_pack(y := a.x) AS b
FROM
    (SELECT {'x': 42} AS a);
```

## Comparison and Ordering

The `STRUCT` type can be compared using all the [comparison operators]({% link docs/2.0/sql/expressions/comparison_operators.md %}).
These comparisons can be used in [logical expressions]({% link docs/2.0/sql/expressions/logical_operators.md %})
such as `WHERE` and `HAVING` clauses, and return [`BOOLEAN` values]({% link docs/2.0/sql/data_types/boolean.md %}).

Comparisons are done in lexicographical order over the entries, following PostgreSQL's [`IS NOT DISTINCT FROM` semantics]({% link docs/2.0/sql/expressions/comparison_operators.md %}#comparison-operators): corresponding entries are compared position by position, and two `NULL` entries in the same position are considered equal (not distinct) so the comparison moves on to the next position. For ordering purposes, a `NULL` entry is treated as larger than any non-`NULL` value.

Specifically:

* If every entry of `s1` is not distinct from the corresponding entry of `s2` (treating two `NULL`s as equal), then `s1` and `s2` compare equal.
* else, for the first index `i` where `s1.value[i]` is distinct from `s2.value[i]`, if `s1.value[i] < s2.value[i] OR s2.value[i] IS NULL`, then `s1` is less than `s2`, and vice versa.

Structs of different data types are implicitly cast to a `STRUCT` data type with the union of the involved keys, following the rules for [combination casting]({% link docs/2.0/sql/data_types/typecasting.md %}#structs).

The following queries return `true`:

```sql
SELECT {'k1': 0, 'k2': 0} < {'k1': 1, 'k2': 0};
```

```sql
SELECT {'k1': 'hello'} < {'k1': 'world'};
```

```sql
SELECT {'k1': 0, 'k2': 0} < {'k1': 0, 'k2': NULL};
```

```sql
SELECT {'k1': 0} < {'k2': 0};
```

```sql
SELECT  {'k1': 0, 'k2': 0} < {'k2': 0, 'k3': 0};
```

```sql
SELECT {'k1': 1, 'k2': 0} > {'k3': 0, 'k1': 0};
```

The following queries return `false`:

```sql
SELECT {'k1': 1, 'k2': 0} < {'k1': 0, 'k2': 1};
```

```sql
SELECT {'k1': [0]} < {'k1': [0, 0]};
```

```sql
SELECT {'k1': 1} > {'k2': 0};
```

```sql
SELECT {'k1': 1, 'k2': 0} < {'k3': 0, 'k1': 0};
```

```sql
SELECT  {'k1': 1, 'k2': 0} > {'k2': 0, 'k3': 0};
```

## Updating the Schema

Starting with DuckDB 1.3.0, the sub-schema of structs can be updated
using the [`ALTER TABLE` clause]({% link docs/2.0/sql/statements/alter_table.md %}).

To follow the examples, initialize the `test` table as follows:

```sql
CREATE TABLE test (s STRUCT(i INTEGER, j INTEGER));
INSERT INTO test VALUES (ROW(1, 1)), (ROW(2, 2));
```

### Adding an Entry

Add entry `k INTEGER` to struct `s` in table `test`:

```sql
ALTER TABLE test ADD COLUMN s.k INTEGER;
FROM test;
```

```text
┌─────────────────────────────────────────┐
│                    s                    │
│ struct(i integer, j integer, k integer) │
├─────────────────────────────────────────┤
│ {'i': 1, 'j': 1, 'k': NULL}             │
│ {'i': 2, 'j': 2, 'k': NULL}             │
└─────────────────────────────────────────┘
```

### Dropping an Entry

Drop entry `i` from struct `s` in table `test`:

```sql
ALTER TABLE test DROP COLUMN s.i;
FROM test;
```

```text
┌──────────────────────────────┐
│              s               │
│ struct(j integer, k integer) │
├──────────────────────────────┤
│ {'j': 1, 'k': NULL}          │
│ {'j': 2, 'k': NULL}          │
└──────────────────────────────┘
```

### Renaming an Entry

Rename the key `j` of struct `s` to `v1` in table `test`:

```sql
ALTER TABLE test RENAME s.j TO v1;
FROM test;
```

```text
┌───────────────────────────────┐
│               s               │
│ struct(v1 integer, k integer) │
├───────────────────────────────┤
│ {'v1': 1, 'k': NULL}          │
│ {'v1': 2, 'k': NULL}          │
└───────────────────────────────┘
```

## Functions

See [Struct Functions]({% link docs/2.0/sql/functions/struct.md %}).
