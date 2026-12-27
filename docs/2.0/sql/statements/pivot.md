---
blurb: The PIVOT statement allows values within a column to be separated into their
  own columns.
layout: docu
railroad: statements/pivot.js
redirect_from:
- /docs/sql/statements/pivot
- /docs/stable/sql/statements/pivot
- /docs/current/sql/statements/pivot
- /docs/lts/sql/statements/pivot
- /docs/preview/sql/statements/pivot
tested: true
title: PIVOT Statement
---

The `PIVOT` statement allows distinct values within a column to be separated into their own columns.
The values within those new columns are calculated using an aggregate function on the subset of rows that match each distinct value.

<!-- ref: duckdb/duckdb-web#8013 -->
DuckDB has two syntaxes for `PIVOT`: the simplified `PIVOT` syntax and the `PIVOT` table clause, or `PIVOT` clause for short.
The simplified `PIVOT` syntax is a query of its own, and can detect the columns to create from the data.
The `PIVOT` clause follows a table in the `FROM` clause, and lists the columns to create.
DuckDB turns the simplified `PIVOT` syntax into a `PIVOT` clause before it runs the query.
`PIVOT_WIDER` may also be used in place of the `PIVOT` keyword in the simplified `PIVOT` syntax.

For details on how the `PIVOT` statement is implemented, see the [Pivot Internals site]({% link docs/2.0/internals/pivot.md %}#pivot).

> The [`UNPIVOT` statement]({% link docs/2.0/sql/statements/unpivot.md %}) is the inverse of the `PIVOT` statement.

## Simplified `PIVOT` Syntax

The full syntax diagram is below, but the simplified `PIVOT` syntax can be summarized using spreadsheet pivot table naming conventions as:

```sql
PIVOT ⟨dataset⟩
ON ⟨columns⟩
USING ⟨values⟩
GROUP BY ⟨rows⟩
ORDER BY ⟨columns_with_order_directions⟩
LIMIT ⟨number_of_rows⟩;
```

The `ON`, `USING`, and `GROUP BY` clauses are each optional, but they may not all be omitted.

### Example Data

All examples use the dataset produced by the queries below:

```sql
CREATE TABLE cities (
    country VARCHAR, name VARCHAR, year INTEGER, population INTEGER
);
INSERT INTO cities VALUES
    ('NL', 'Amsterdam', 2000, 1005),
    ('NL', 'Amsterdam', 2010, 1065),
    ('NL', 'Amsterdam', 2020, 1158),
    ('US', 'Seattle', 2000, 564),
    ('US', 'Seattle', 2010, 608),
    ('US', 'Seattle', 2020, 738),
    ('US', 'Seattle', NULL, 750),
    ('US', 'New York City', 2000, 8015),
    ('US', 'New York City', 2010, 8175),
    ('US', 'New York City', 2020, 8772);
```

```sql
SELECT *
FROM cities;
```

| country |     name      | year | population |
|---------|---------------|-----:|-----------:|
| NL      | Amsterdam     | 2000 | 1005       |
| NL      | Amsterdam     | 2010 | 1065       |
| NL      | Amsterdam     | 2020 | 1158       |
| US      | Seattle       | 2000 | 564        |
| US      | Seattle       | 2010 | 608        |
| US      | Seattle       | 2020 | 738        |
| US      | Seattle       | NULL | 750        |
| US      | New York City | 2000 | 8015       |
| US      | New York City | 2010 | 8175       |
| US      | New York City | 2020 | 8772       |

### `PIVOT ON` and `USING`

Use the `PIVOT` statement below to create a separate column for each year and calculate the total population in each.
The `ON` clause specifies which column(s) to split into separate columns.
It is equivalent to the columns parameter in a spreadsheet pivot table.

The `USING` clause determines how to aggregate the values that are split into separate columns.
This is equivalent to the values parameter in a spreadsheet pivot table.
If the `USING` clause is not included, it defaults to `count(*)`.

```sql
PIVOT cities
ON year
USING sum(population);
```

| country |     name      | 2000 | 2010 | 2020 |
|---------|---------------|-----:|-----:|-----:|
| NL      | Amsterdam     | 1005 | 1065 | 1158 |
| US      | Seattle       | 564  | 608  | 738  |
| US      | New York City | 8015 | 8175 | 8772 |

In the above example, the `sum` aggregate is always operating on a single value.
If we only want to change the orientation of how the data is displayed without aggregating, use the `first` aggregate function.
In this example, we are pivoting numeric values, but the `first` function works very well for pivoting out a text column.
(This is something that is difficult to do in a spreadsheet pivot table, but easy in DuckDB!)

This query produces a result that is identical to the one above:

```sql
PIVOT cities
ON year
USING first(population);
```

<!-- ref: duckdb/duckdb#27284 -->
Since DuckDB 2.0.1, a [`FILTER` clause]({% link docs/2.0/sql/query_syntax/filter.md %}) on an aggregate expression in the `USING` clause is applied.
Only the rows that match both the `FILTER` clause and the pivot value are aggregated:

```sql
PIVOT cities
ON year
USING sum(population) FILTER (WHERE population > 1000)
ORDER BY name;
```

| country |     name      | 2000 | 2010 | 2020 |
|---------|---------------|-----:|-----:|-----:|
| NL      | Amsterdam     | 1005 | 1065 | 1158 |
| US      | New York City | 8015 | 8175 | 8772 |
| US      | Seattle       | NULL | NULL | NULL |

In DuckDB 2.0.0 and earlier, the `FILTER` clause is ignored if the number of pivot values does not exceed [`pivot_filter_threshold`]({% link docs/2.0/configuration/overview.md %}#pivot_filter_threshold).

### `PIVOT ON`, `USING`, and `GROUP BY`

By default, the `PIVOT` statement retains all columns not specified in the `ON` or `USING` clauses.
To include only certain columns and further aggregate, specify columns in the `GROUP BY` clause.
This is equivalent to the rows parameter of a spreadsheet pivot table.

In the below example, the `name` column is no longer included in the output, and the data is aggregated up to the `country` level.

```sql
PIVOT cities
ON year
USING sum(population)
GROUP BY country;
```

| country | 2000 | 2010 | 2020 |
|---------|-----:|-----:|-----:|
| NL      | 1005 | 1065 | 1158 |
| US      | 8579 | 8783 | 9510 |

### `IN` Filter for `ON` Clause

<!-- ref: duckdb/duckdb-web#8013 -->
To create columns only for specific values of an item in the `ON` clause, list those values after `IN`.
Let's say for example that we wanted to forget about the year 2020 for no particular reason...

```sql
PIVOT cities
ON year IN (2000, 2010)
USING sum(population)
GROUP BY country;
```

| country | 2000 | 2010 |
|---------|-----:|-----:|
| NL      | 1005 | 1065 |
| US      | 8579 | 8783 |

The `IN` list in the `ON` clause of a `PIVOT` statement treats `NULL` like a regular value: if the list includes `NULL`, the rows whose value is `NULL` are pivoted into a column named `NULL`.
This differs from the `IN` operator, for which a `NULL` in the list never matches a row.

### Multiple Expressions per Clause

The `ON` and `GROUP BY` clauses can each contain multiple columns.
The `USING` clause can contain multiple aggregate expressions.

#### Multiple `ON` Columns

<!-- ref: duckdb/duckdb-web#8013 duckdb/duckdb#29989 -->
Multiple columns in the `ON` clause still produce a single set of values, and each value becomes a column.
DuckDB finds the distinct values of each `ON` column, leaving out `NULL`, and takes every combination of those values (a Cartesian product).
For each combination, a column is created.
Its name is formed by concatenating the values of the combination, separated by an underscore (`_`).

The aggregate in the `USING` clause is calculated, for each created column and each result row, over the rows of the underlying data that have the combination of values of that column and the group values of that result row.
Not every combination corresponds to rows in the underlying data.
For such a combination, the column holds the value that the aggregate function returns for an empty set of rows, for example `NULL` for `sum` and `0` for `count(*)`.

In the below example, every combination of a country and a city name receives its own column.
The result is grouped by the columns that are in neither the `ON` nor the `USING` clause, here `year`, as in the earlier examples without a `GROUP BY` clause.
The row whose `year` is `NULL` forms a group of its own.

```sql
PIVOT cities
ON country, name
USING sum(population);
```

| year | NL_Amsterdam | NL_New York City | NL_Seattle | US_Amsterdam | US_New York City | US_Seattle |
|-----:|-------------:|------------------|------------|--------------|-----------------:|-----------:|
| NULL | NULL         | NULL             | NULL       | NULL         | NULL             | 750        |
| 2000 | 1005         | NULL             | NULL       | NULL         | 8015             | 564        |
| 2010 | 1065         | NULL             | NULL       | NULL         | 8175             | 608        |
| 2020 | 1158         | NULL             | NULL       | NULL         | 8772             | 738        |

#### `ON` Expressions

<!-- ref: duckdb/duckdb-web#8013 duckdb/duckdb#29989 -->
To pivot only the combinations that are present in the underlying data, combine the columns into a single expression in the `ON` clause.
The expression is evaluated for each row before the distinct values are taken, so its distinct values are only the combinations that occur in the data.
Here, `country` and `name` are concatenated with an underscore:

```sql
PIVOT cities
ON country || '_' || name
USING sum(population);
```

| year | NL_Amsterdam | US_New York City | US_Seattle |
|-----:|-------------:|-----------------:|-----------:|
| NULL | NULL         | NULL             | 750        |
| 2000 | 1005         | 8015             | 564        |
| 2010 | 1065         | 8175             | 608        |
| 2020 | 1158         | 8772             | 738        |

If `country` or `name` is `NULL`, the `||` operator returns `NULL`.
Such a row gets no column, as with `ON country, name`.
Because of this, and because the underscore imitates the column names of the previous example, the result has the same columns as the previous example, minus the combinations that occur in no row.

Expressions are also useful to control how `NULL` values are pivoted.
A row whose `ON` value is `NULL` gets no column, so its values are left out of the result.
In the [`PIVOT ON`, `USING`, and `GROUP BY` example](#pivot-on-using-and-group-by), the population of the row whose `year` is `NULL` is left out for this reason.
To keep it, replace `NULL` with a value of its own.
The cast to `VARCHAR` gives both arguments of `coalesce` the same type:

```sql
PIVOT cities
ON coalesce(year::VARCHAR, 'unknown')
USING sum(population)
GROUP BY country
ORDER BY country;
```

| country | 2000 | 2010 | 2020 | unknown |
|---------|-----:|-----:|-----:|--------:|
| NL      | 1005 | 1065 | 1158 | NULL    |
| US      | 8579 | 8783 | 9510 | 750     |

An [`IN` filter](#in-filter-for-on-clause) that lists `NULL` also keeps such rows.
Conversely, an expression that returns `NULL` for some rows leaves those rows out, for example `CASE WHEN country = 'NL' THEN NULL ELSE country END`.

An item in the `ON` clause can be a column or an expression that is calculated from columns, such as a function call, an operator or a `CASE` expression.
Columns and expressions can be combined in one `ON` clause.
The following expressions are refused:

* An expression that references no column, such as a constant or `random()`, raises a `Parser Error`.
* An expression that contains a subquery raises a `Parser Error`.
* An expression that contains an aggregate function or a window function raises a `Binder Error`.

#### Multiple `USING` Expressions

An alias may also be included for each expression in the `USING` clause.
It will be appended to the generated column names after an underscore (`_`).
This makes the column naming convention much cleaner when multiple expressions are included in the `USING` clause.

In this example, both the `sum` and `max` of the population column are calculated for each year and are split into separate columns.

```sql
PIVOT cities
ON year
USING sum(population) AS total, max(population) AS max
GROUP BY country;
```

| country | 2000_total | 2000_max | 2010_total | 2010_max | 2020_total | 2020_max |
|---------|-----------:|---------:|-----------:|---------:|-----------:|---------:|
| US      | 8579       | 8015     | 8783       | 8175     | 9510       | 8772     |
| NL      | 1005       | 1005     | 1065       | 1065     | 1158       | 1158     |

#### Multiple `GROUP BY` Columns

Multiple `GROUP BY` columns may also be provided.
Note that column names must be used rather than column positions (1, 2, etc.), and that expressions are not supported in the `GROUP BY` clause.

```sql
PIVOT cities
ON year
USING sum(population)
GROUP BY country, name;
```

| country |     name      | 2000 | 2010 | 2020 |
|---------|---------------|-----:|-----:|-----:|
| NL      | Amsterdam     | 1005 | 1065 | 1158 |
| US      | Seattle       | 564  | 608  | 738  |
| US      | New York City | 8015 | 8175 | 8772 |

### Using `PIVOT` within a `SELECT` Statement

The `PIVOT` statement may be included within a `SELECT` statement as a CTE ([a Common Table Expression, or `WITH` clause]({% link docs/2.0/sql/query_syntax/with.md %})), or a subquery.
This allows for a `PIVOT` to be used alongside other SQL logic, as well as for multiple `PIVOT`s to be used in one query.

No `SELECT` is needed within the CTE, the `PIVOT` keyword can be thought of as taking its place.

```sql
WITH pivot_alias AS (
    PIVOT cities
    ON year
    USING sum(population)
    GROUP BY country
)
SELECT * FROM pivot_alias;
```

A `PIVOT` may be used in a subquery and must be wrapped in parentheses.
The `PIVOT` clause differs: it follows a table in the `FROM` clause, as illustrated in subsequent examples.

```sql
SELECT *
FROM (
    PIVOT cities
    ON year
    USING sum(population)
    GROUP BY country
) pivot_alias;
```

### Multiple `PIVOT` Statements

Each `PIVOT` can be treated as if it were a `SELECT` node, so they can be joined together or manipulated in other ways.

<!-- ref: duckdb/duckdb-web#8013 -->
The result of a `PIVOT` statement has ordinary columns, including the columns that the pivoting creates.
A join can use any of these columns.
In the below example, two `PIVOT` statements are joined on their `GROUP BY` column `country` into a wider pivot:

```sql
SELECT *
FROM (PIVOT cities ON year USING sum(population) GROUP BY country) year_pivot
JOIN (PIVOT cities ON name USING sum(population) GROUP BY country) name_pivot
USING (country)
ORDER BY country;
```

| country | 2000 | 2010 | 2020 | Amsterdam | New York City | Seattle |
|---------|-----:|-----:|-----:|----------:|--------------:|--------:|
| NL      | 1005 | 1065 | 1158 | 3228      | NULL          | NULL    |
| US      | 8579 | 8783 | 9510 | NULL      | 24962         | 2660    |

A join condition can also refer to the columns that the pivoting creates.
A created column whose name is not a valid unquoted identifier is written in double quotes, for example `year_pivot."2000"`.
A column that a `PIVOT` statement uses in its `ON` or `USING` clause, such as `year` in `year_pivot`, is not part of its result, so a join on that column raises a `Binder Error`.
Without a `GROUP BY` clause, each `PIVOT` statement keeps all columns that are in neither its `ON` nor its `USING` clause, so a join on `country` alone pairs every row of one result with every row of the other result that has the same `country`.

## Simplified `PIVOT` Full Syntax Diagram

Below is the full syntax diagram of the `PIVOT` statement.

<div id="rrdiagram"></div>

## `PIVOT` Table Clause

The full syntax diagram is below, but the `PIVOT` clause can be summarized as:

```sql
SELECT *
FROM ⟨dataset⟩
PIVOT (
    ⟨values⟩
    FOR
        ⟨column_1⟩ IN (⟨in_list⟩)
        ⟨column_2⟩ IN (⟨in_list⟩)
        ...
    GROUP BY ⟨rows⟩
);
```

The `PIVOT` clause requires an `IN` list for each column to be pivoted, unlike the simplified `PIVOT` syntax.
If you are interested in dynamic pivoting, the simplified syntax is recommended.

Note that no commas separate the expressions in the `FOR` clause, but that `value` and `GROUP BY` expressions must be comma-separated!

## Examples

This example uses a single value expression, a single column expression, and a single row expression:

```sql
SELECT *
FROM cities
PIVOT (
    sum(population)
    FOR
        year IN (2000, 2010, 2020)
    GROUP BY country
);
```

| country | 2000 | 2010 | 2020 |
|---------|-----:|-----:|-----:|
| NL      | 1005 | 1065 | 1158 |
| US      | 8579 | 8783 | 9510 |

This example is somewhat contrived, but serves as an example of using multiple value expressions and multiple columns in the `FOR` clause.

```sql
SELECT *
FROM cities
PIVOT (
    sum(population) AS total,
    count(population) AS count
    FOR
        year IN (2000, 2010)
        country IN ('NL', 'US')
);
```

|     name      | 2000_NL_total | 2000_NL_count | 2000_US_total | 2000_US_count | 2010_NL_total | 2010_NL_count | 2010_US_total | 2010_US_count |
|--|-:|-:|-:|-:|-:|-:|-:|-:|
| Amsterdam     | 1005          | 1             | NULL          | 0             | 1065          | 1             | NULL          | 0             |
| Seattle       | NULL          | 0             | 564           | 1             | NULL          | 0             | 608           | 1             |
| New York City | NULL          | 0             | 8015          | 1             | NULL          | 0             | 8175          | 1             |

### `PIVOT` Clause Full Syntax Diagram

Below is the full syntax diagram of the `PIVOT` clause.

<div id="rrdiagram2"></div>

## Expressions in the `USING` Clause

The `USING` clause also accepts expressions over aggregate functions. For example, the following query gets the population as the number of people instead of thousands of people (i.e., instead of 564, get 564000):

```sql
PIVOT cities
ON year
USING sum(population) * 1000;
```

Alternatively, perform the `PIVOT` with the aggregation only, then use the [`COLUMNS` expression]({% link docs/2.0/sql/expressions/star.md %}#columns-expression):

```sql
SELECT country, name, 1000 * COLUMNS(* EXCLUDE (country, name))
FROM (
    PIVOT cities
    ON year
    USING sum(population)
);
```
