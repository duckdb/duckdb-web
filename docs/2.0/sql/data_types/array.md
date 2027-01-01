---
layout: docu
redirect_from:
- /docs/sql/data_types/array
- /docs/stable/sql/data_types/array
- /docs/current/sql/data_types/array
- /docs/lts/sql/data_types/array
- /docs/preview/sql/data_types/array
tested: true
title: Array Data Type
---

`ARRAY` is a [composite data type]({% link docs/2.0/sql/data_types/overview.md %}#nested--composite-types). A value of an `ARRAY` data type holds a fixed number of _elements_. `ARRAY` elements are addressed by a 1-based _index_. An `ARRAY` data type declares the data type of its elements and their number. Therefore, all values of an `ARRAY` column have the same number of elements. The elements can be of any data type, including `ARRAY`, [`LIST`]({% link docs/2.0/sql/data_types/list.md %}), and [`STRUCT`]({% link docs/2.0/sql/data_types/struct.md %}) data types.

Arrays can be used to store vectors such as [word embeddings](https://en.wikipedia.org/wiki/Word_embedding) or image embeddings.

To store lists with a variable number of elements, use the [`LIST` data type]({% link docs/2.0/sql/data_types/list.md %}). See the [comparison of composite data types]({% link docs/2.0/sql/data_types/overview.md %}#children).

> The `ARRAY` data type in PostgreSQL allows a variable number of elements. In DuckDB, each `ARRAY` data type declares a fixed number of elements.

## Creating Arrays

Arrays can be created using the [`array_value(expr, ...)` function]({% link docs/2.0/sql/functions/array.md %}#array_valuearg-).

Construct with the `array_value` function:

```sql
SELECT array_value(1, 2, 3);
```

An array can always be implicitly cast to a list, so list functions and operators, such as `list_extract` and `[i]`, work on arrays:

```sql
SELECT array_value(1, 2, 3)[2];
```

A list can be cast to an array of the same length. Each element is cast to the element data type of the array:

```sql
SELECT [3, 2, 1]::INTEGER[3];
```

Arrays can be nested:

```sql
SELECT array_value(array_value(1, 2), array_value(3, 4), array_value(5, 6));
```

Arrays can store structs:

```sql
SELECT array_value({'a': 1, 'b': 2}, {'a': 3, 'b': 4});
```

## Declaring an Array Column

An `ARRAY` data type is declared using the `⟨TYPE_NAME⟩[⟨LENGTH⟩]`{:.language-sql .highlight} syntax. For example, `INTEGER[3]` declares an array of 3 integers:

```sql
CREATE TABLE array_table (id INTEGER, arr INTEGER[3]);
INSERT INTO array_table VALUES (10, [1, 2, 3]), (20, [4, 5, 6]);
```

## Accessing Arrays

The examples in this section use the table from [Declaring an Array Column](#declaring-an-array-column).

### Extracting an Element

These expressions extract a single element from an array:

* The [index operator `[⟨index⟩]`]({% link docs/2.0/sql/functions/list.md %}#listindex), for example, `arr[1]`.
* The [`list_extract` function]({% link docs/2.0/sql/functions/list.md %}#list_extractlist-index), for example, `list_extract(arr, 1)`.
* The [`array_extract` function]({% link docs/2.0/sql/functions/list.md %}#array_extractlist-index), for example, `array_extract(arr, 1)`.

The result is the value of the element. A negative index counts from the end of the array. An index outside the array returns `NULL`.

The following queries for extracting the first element of an array are equivalent:

```sql
SELECT id, arr[1] AS element FROM array_table;
SELECT id, list_extract(arr, 1) AS element FROM array_table;
SELECT id, array_extract(arr, 1) AS element FROM array_table;
```

| id | element |
|---:|--------:|
| 10 | 1       |
| 20 | 4       |

### Slicing

These expressions extract a slice from an array:

* The [slice operator `[⟨begin⟩:⟨end⟩]`]({% link docs/2.0/sql/functions/list.md %}#listbeginendstep), for example, `arr[1:2]`.
* The [`list_slice` function]({% link docs/2.0/sql/functions/list.md %}#list_slicelist-begin-end), for example, `list_slice(arr, 1, 2)`.
* The `array_slice` function, an alias of `list_slice`.

The result is a `LIST` value, not an `ARRAY` value. It holds the elements from index `⟨begin⟩` through index `⟨end⟩`. A slice can be empty: for example, `arr[4:]` returns `[]`. See [slicing]({% link docs/2.0/sql/functions/list.md %}#slicing) for all arguments, including the step.

```sql
SELECT id, arr[1:2] AS elements FROM array_table;
```

| id | elements |
|---:|----------|
| 10 | [1, 2]   |
| 20 | [4, 5]   |

## Functions

All [`LIST` functions]({% link docs/2.0/sql/functions/list.md %}) work with the `ARRAY` data type. Additionally, several `ARRAY`-native functions are also supported.
See the [`ARRAY` functions]({% link docs/2.0/sql/functions/array.md %}#array-native-functions).

## Examples

Create sample data:

```sql
CREATE TABLE x (i INTEGER, v FLOAT[3]);
CREATE TABLE y (i INTEGER, v FLOAT[3]);
INSERT INTO x VALUES (1, array_value(1.0::FLOAT, 2.0::FLOAT, 3.0::FLOAT));
INSERT INTO y VALUES (1, array_value(2.0::FLOAT, 3.0::FLOAT, 4.0::FLOAT));
```

Compute cross product:

```sql
SELECT array_cross_product(x.v, y.v)
FROM x, y
WHERE x.i = y.i;
```

Compute cosine similarity:

```sql
SELECT array_cosine_similarity(x.v, y.v)
FROM x, y
WHERE x.i = y.i;
```

## Ordering

The ordering of `ARRAY` instances is defined using a lexicographical order. `NULL` values compare greater than all other values and are considered equal to each other.

## See Also

For more functions, see [List Functions]({% link docs/2.0/sql/functions/list.md %}).
