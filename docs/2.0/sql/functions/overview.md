---
layout: docu
railroad: expressions/function.js
redirect_from:
- /docs/sql/functions/overview
- /docs/stable/sql/functions/overview
- /docs/test/functions/overview
- /docs/current/sql/functions/overview
- /docs/lts/sql/functions/overview
- /docs/preview/sql/functions/overview
title: Functions
---

## Function Syntax

<div id="rrdiagram"></div>

## Function Chaining via the Dot Operator

DuckDB supports the dot syntax for function chaining. This allows the function call `fn(arg1, arg2, arg3, ...)` to be rewritten as `arg1.fn(arg2, arg3, ...)`. For example, take the following use of the [`replace` function]({% link docs/2.0/sql/functions/text.md %}#replacestring-source-target):

```sql
SELECT replace(goose_name, 'goose', 'duck') AS duck_name
FROM unnest(['African goose', 'Faroese goose', 'Hungarian goose', 'Pomeranian goose']) breed(goose_name);
```

This can be rewritten as follows:

```sql
SELECT goose_name.replace('goose', 'duck') AS duck_name
FROM unnest(['African goose', 'Faroese goose', 'Hungarian goose', 'Pomeranian goose']) breed(goose_name);
```

### Using with Literals and Arrays

String literals and array access operations can be used with function chaining directly:

```sql
SELECT 'hello world'.replace(' ', '_');
```

```sql
SELECT m[1].map_entries()
FROM (VALUES ([MAP {'hello': 42}, MAP {'world': 42}])) t(m);
```

To apply function chaining to numeric literals, you must surround the literal with parentheses, e.g.:

```sql
SELECT (2).sqrt();
```

In the absence of these parentheses (e.g., `SELECT 2.sqrt();`), DuckDB returns a `Parser Error` for the function call:

```console
Parser Error:
syntax error at or near "("
```

### Limitations

Function chaining via the dot operator is limited to *scalar* functions and is not supported for *table* functions.
For example, the following call returns a `Parser Error`:

```sql
SELECT * FROM ('my_file.parquet').read_parquet(); -- does not work
```

## Function Stability

A scalar function is *volatile* if it can return different results for the same arguments within a single query. For example, each call to `nextval` advances a sequence, even when the sequence name stays the same. DuckDB cannot reuse the first result for every row.

The following query compares `nextval` with `now()`, which returns the start time of the current transaction. Across three rows, the query sees one timestamp and three distinct sequence values.

```sql
CREATE TEMP SEQUENCE example_seq;

SELECT
    count(DISTINCT now()) AS timestamps,
    count(DISTINCT nextval('example_seq')) AS sequence_values
FROM range(3);
```

| timestamps | sequence_values |
|-----------:|----------------:|
|          1 |               3 |

To check a function's stability, query the [`duckdb_functions()` table function]({% link docs/2.0/sql/meta/duckdb_table_functions.md %}#duckdb_functions).

```sql
SELECT DISTINCT function_name, stability
FROM duckdb_functions()
WHERE function_type = 'scalar'
  AND function_name IN ('abs', 'nextval', 'now', 'random')
ORDER BY function_name;
```

<div class="monospace_table"></div>

| function_name | stability               |
|:--------------|:------------------------|
| abs           | CONSISTENT              |
| nextval       | VOLATILE                |
| now           | CONSISTENT_WITHIN_QUERY |
| random        | VOLATILE                |

For the same arguments, a `CONSISTENT` function always returns the same result. A `CONSISTENT_WITHIN_QUERY` function guarantees the same result within a query but may return a different result in another query.

Volatility also restricts where a function can be used. For example, the [`TRY` expression]({% link docs/2.0/sql/expressions/try.md %}#limitations) rejects `TRY(random())` because `random()` is `VOLATILE`.

## Query Functions

The `duckdb_functions()` table function shows the list of functions currently built into the system.

```sql
SELECT DISTINCT ON(function_name)
    function_name,
    function_type,
    return_type,
    parameters,
    parameter_types,
    description
FROM duckdb_functions()
WHERE function_type = 'scalar'
  AND function_name LIKE 'b%'
ORDER BY function_name;
```

| function_name | function_type | return_type | parameters             | parameter_types                  | description                                                                                                                              |
| ------------- | ------------- | ----------- | ---------------------- | -------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| bar           | scalar        | VARCHAR     | [x, min, max, width]   | [DOUBLE, DOUBLE, DOUBLE, DOUBLE] | Draws a band whose width is proportional to (x - min) and equal to width characters when x = max. width defaults to 80                   |
| base64        | scalar        | VARCHAR     | [blob]                 | [BLOB]                           | Convert a blob to a base64 encoded string                                                                                                |
| bin           | scalar        | VARCHAR     | [value]                | [VARCHAR]                        | Converts the value to binary representation                                                                                              |
| bit_count     | scalar        | TINYINT     | [x]                    | [TINYINT]                        | Returns the number of bits that are set                                                                                                  |
| bit_length    | scalar        | BIGINT      | [col0]                 | [VARCHAR]                        | Number of bits in a string                                                                                                               |
| bit_position  | scalar        | INTEGER     | [substring, bitstring] | [BIT, BIT]                       | Returns first starting index of the specified substring within bits, or zero if it is not present. The first (leftmost) bit is indexed 1 |
| bitstring     | scalar        | BIT         | [bitstring, length]    | [VARCHAR, INTEGER]               | Pads the bitstring until the specified length                                                                                            |
