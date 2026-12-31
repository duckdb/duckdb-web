---
layout: docu
redirect_from:
- /docs/sql/data_types/map
- /docs/stable/sql/data_types/map
- /docs/current/sql/data_types/map
- /docs/lts/sql/data_types/map
- /docs/preview/sql/data_types/map
tested: true
title: Map Data Type
---

`MAP` is a [composite data type]({% link docs/2.0/sql/data_types/overview.md %}#nested--composite-types). A value of a `MAP` data type holds _entries_. Each entry pairs a _key_ with a value. `MAP` entries are addressed by key, like `STRUCT` entries. Unlike a `STRUCT` data type, a `MAP` data type does not declare the keys. Therefore, different values of a `MAP` column can have different keys. This makes `MAP`s suitable for use cases where the schema is unknown beforehand or varies per row.

A `MAP` data type declares a single data type for all keys and a single data type for all values. Keys and values can be of any data type. The data type of the keys does not need to match the data type of the values. For example, `MAP(VARCHAR, INTEGER)` is a valid data type. A map cannot have duplicate keys. `MAP` keys are resolved at run time. Therefore, addressing a key that the map does not contain returns `NULL`. `STRUCT` keys, by contrast, are resolved at bind time. Addressing an invalid `STRUCT` key is an error.

In contrast, `STRUCT` keys are always `VARCHAR`s. However, the entries of a `STRUCT` data type can each have a different data type. See the [comparison of composite data types]({% link docs/2.0/sql/data_types/overview.md %}#children).

To construct a `MAP`, use the bracket syntax preceded by the `MAP` keyword.

## Creating Maps

A map with `VARCHAR` keys and `INTEGER` values. This returns `{key1=10, key2=20, key3=30}`:

```sql
SELECT MAP {'key1': 10, 'key2': 20, 'key3': 30};
```

Alternatively use the `map_from_entries` function. This returns `{key1=10, key2=20, key3=30}`:

```sql
SELECT map_from_entries([('key1', 10), ('key2', 20), ('key3', 30)]);
```

A map can be also created using two lists: keys and values. This returns `{key1=10, key2=20, key3=30}`:

```sql
SELECT MAP(['key1', 'key2', 'key3'], [10, 20, 30]);
```

A map can also use `INTEGER` keys and `NUMERIC` values. This returns `{1=42.001, 5=-32.100}`:

```sql
SELECT MAP {1: 42.001, 5: -32.1};
```

Keys and/or values can also be of composite data types. This returns `{[a, b]=[1.1, 2.2], [c, d]=[3.3, 4.4]}`:

```sql
SELECT MAP {['a', 'b']: [1.1, 2.2], ['c', 'd']: [3.3, 4.4]};
```

Create a table with a map column that has `INTEGER` keys and `DOUBLE` values:

```sql
CREATE TABLE tbl (col MAP(INTEGER, DOUBLE));
```

## Retrieving from Maps

`MAP` values can be retrieved using the `map_extract_value` function or bracket notation:

```sql
SELECT MAP {'key1': 5, 'key2': 43}['key1'];
```

```text
5
```

A key must have the key type of the map or a type that is compatible with it. For example, an `INTEGER` key can be looked up with a `BIGINT` or with a string literal:

```sql
SELECT MAP {1: 5, 2: 43}[1::BIGINT];
```

```text
5
```

```sql
SELECT MAP {1: 5, 2: 43}['1'];
```

```text
5
```

If the key has an incompatible data type, a binder error is raised. For example, a key explicitly typed as `VARCHAR` is incompatible with an `INTEGER` key type:

<!-- test:error -->

```sql
SELECT MAP {1: 5, 2: 43}['1'::VARCHAR];
```

A string literal that cannot be converted to the key type raises a conversion error:

<!-- test:error -->

```sql
SELECT MAP {1: 5, 2: 43}['bad'];
```

If the key has a compatible type but is merely not contained in the map, a `NULL` value is returned:

```sql
SELECT MAP {1: 5, 2: 43}['3'];
```

```text
NULL
```

The `map_extract` function (and its synonym `element_at`) can be used to retrieve a value wrapped in a list; it returns an empty list if the key is not contained in the map:

```sql
SELECT map_extract(MAP {'key1': 5, 'key2': 43}, 'key1');
```

```text
[5]
```

```sql
SELECT map_extract(MAP {'key1': 5, 'key2': 43}, 'key3');
```

```text
[]
```

## Comparison Operators

Nested types can be compared using all the [comparison operators]({% link docs/2.0/sql/expressions/comparison_operators.md %}).
These comparisons can be used in [logical expressions]({% link docs/2.0/sql/expressions/logical_operators.md %})
for both `WHERE` and `HAVING` clauses, as well as for creating [Boolean values]({% link docs/2.0/sql/data_types/boolean.md %}).

The ordering is defined positionally, entry by entry, in the same way that words can be ordered in a dictionary.
`NULL` values compare greater than all other values and are considered equal to each other.

At the top level, `NULL` maps obey standard SQL `NULL` comparison rules:
comparing a `NULL` map to a non-`NULL` map produces a `NULL` result.
Comparing the entries of maps, however, uses the internal rules of composite data types for `NULL`s,
and a `NULL` value in an entry compares above a non-`NULL` value.

## Functions

See [Map Functions]({% link docs/2.0/sql/functions/map.md %}).
