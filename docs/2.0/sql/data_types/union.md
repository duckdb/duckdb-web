---
layout: docu
redirect_from:
- /docs/sql/data_types/union
- /docs/stable/sql/data_types/union
- /docs/current/sql/data_types/union
- /docs/lts/sql/data_types/union
- /docs/preview/sql/data_types/union
tested: true
title: Union Data Type
---

`UNION` is a [composite data type]({% link docs/2.0/sql/data_types/overview.md %}#nested--composite-types). A `UNION` data type declares a list of alternatives, called _members_. Each member is declared with a _tag_ and a data type. A value of a `UNION` data type holds a value of one of its members, much like the `union` in C. `UNION` members are addressed by tag.

> Warning The `UNION` data type should not be confused with the [`UNION` set operator]({% link docs/2.0/sql/query_syntax/setops.md %}#union).

The main difference with C is that `UNION` data types are *tagged unions* and thus always carry a discriminator “tag” which signals which alternative it is currently holding, even if the inner value itself is null. `UNION` data types are thus more similar to C++17's `std::variant`, Rust's `Enum`, or the “sum type” present in most functional languages.

A `UNION` data type declares at least one and at most 255 members. The tags of the members must be unique. Their data types do not need to be unique.

Internally, a value of a `UNION` data type is stored as a value of a `STRUCT` data type. The first entry of that struct is the tag. It is followed by one entry for each member.

`UNION` values can be created with the [`union_value(tag := expr)`]({% link docs/2.0/sql/functions/union.md %}) function or by [casting from the data type of a member](#casting-to-unions).

## Example

Create a table with a `UNION` column:

```sql
CREATE TABLE tbl1 (u UNION(num INTEGER, str VARCHAR));
INSERT INTO tbl1 VALUES (1), ('two'), (union_value(str := 'three'));
```

A value of any data type can be implicitly cast to a `UNION` that has a member of that data type. Any `UNION` can also be implicitly cast to another `UNION` if the source `UNION` members are a subset of the target's (if the cast is unambiguous).

When casting a `UNION` to `VARCHAR`, the `VARCHAR` cast function of the data type of the held member is used:

```sql
SELECT u FROM tbl1;
```

|   u   |
|-------|
| 1     |
| two   |
| three |

Select the value of the `str` member:

```sql
SELECT union_extract(u, 'str') AS str
FROM tbl1;
```

|  str  |
|-------|
| NULL  |
| two   |
| three |

Alternatively, dot notation can be used, as with [`STRUCT`s]({% link docs/2.0/sql/data_types/struct.md %}).

```sql
SELECT u.str
FROM tbl1;
```

|  str  |
|-------|
| NULL  |
| two   |
| three |

Select the currently active tag from the `UNION` as an `ENUM`.

```sql
SELECT union_tag(u) AS t
FROM tbl1;
```

|  t  |
|-----|
| num |
| str |
| str |

## Union Casts

Compared to other composite data types, `UNION`s allow a set of implicit casts to facilitate unintrusive and natural usage when working with the values of their members.
However, these casts have been designed with two principles in mind, to avoid ambiguity and to avoid casts that could lead to loss of information. This prevents `UNION`s from being completely “transparent”.

Thus `UNION` data types can't be implicitly cast to the data types of their members in general, since the information in the other members not matching the target data type would be “lost”. To coerce a `UNION` into one of its members, use the `union_extract` function explicitly instead.

The only exception to this is when casting a `UNION` to `VARCHAR`, in which case the members will all use their corresponding `VARCHAR` casts. Since everything can be cast to `VARCHAR`, this is “safe” in a sense.

### Casting to Unions

A value can always be implicitly cast to a `UNION` if it can be implicitly cast to the data type of one of the `UNION` members.

* If there are multiple candidates, the built-in implicit casting priority rules determine the target data type. For example, a `FLOAT` → `UNION(i INTEGER, v VARCHAR)` cast will always cast the `FLOAT` to the `INTEGER` member before `VARCHAR`.
* If the cast still is ambiguous, i.e., there are multiple candidates with the same implicit casting priority, an error is raised. This usually happens when the `UNION` has multiple members of the same data type, e.g., a `FLOAT` → `UNION(i INTEGER, num INTEGER)` is always ambiguous.

To disambiguate between multiple members of the same data type, use the `union_value` function, which takes a keyword argument to specify the tag. For example, `union_value(num := 2::INTEGER)` creates a `UNION` with a single member of data type `INTEGER` with the tag `num`. This can then be used to disambiguate in an explicit or implicit [`UNION` to `UNION` cast](#casting-between-unions), like `CAST(union_value(b := 2) AS UNION(a INTEGER, b INTEGER))`.

### Casting between Unions

`UNION` data types can be cast between each other if the source data type is a “subset” of the target data type. In other words, all the tags in the source `UNION` must be present in the target `UNION`, and the data types of the members with matching tags must be implicitly castable from source to target. In essence, this means that `UNION` data types are covariant with respect to their members.

| Ok | Source                 | Target                 | Comments                               |
|----|------------------------|------------------------|----------------------------------------|
| ✅ | `UNION(a A, b B)`      | `UNION(a A, b B, c C)` |                                        |
| ✅ | `UNION(a A, b B)`      | `UNION(a A, b C)`      | if `B` can be implicitly cast to `C`   |
| ❌ | `UNION(a A, b B, c C)` | `UNION(a A, b B)`      |                                        |
| ❌ | `UNION(a A, b B)`      | `UNION(a A, b C)`      | if `B` can't be implicitly cast to `C` |
| ❌ | `UNION(A, B, D)`       | `UNION(A, B, C)`       |                                        |

## Comparison and Sorting

Since `UNION` data types are implemented on top of `STRUCT` data types internally, they can be used with all the comparison operators as well as in both `WHERE` and `HAVING` clauses with the [same semantics as `STRUCT`s]({% link docs/2.0/sql/data_types/struct.md %}#comparison-and-ordering). The tag is always the first entry, which ensures that the `UNION` types are compared and ordered by “tag” first.

## Functions

See [Union Functions]({% link docs/2.0/sql/functions/union.md %}).
