---
layout: docu
redirect_from:
- /docs/sql/functions/union
- /docs/stable/sql/functions/union
- /docs/current/sql/functions/union
- /docs/lts/sql/functions/union
- /docs/preview/sql/functions/union
title: Union Functions
---

<!-- markdownlint-disable MD001 -->

This section describes functions and operators for examining and manipulating values of the [`UNION` type]({% link docs/2.0/sql/data_types/union.md %}).
<!-- ref: duckdb/duckdb-web#8105 -->

| Name | Description |
|:--|:-------|
| [`union.tag`](#uniontag) | Returns the value of the member `tag` if it is the selected member, and `NULL` otherwise. |
| [`union_extract(union, 'tag')`](#union_extractunion-tag) | Returns the value of the member `tag` if it is the selected member of `union`, and `NULL` otherwise. |
| [`union_value(tag := any)`](#union_valuetag--any) | Creates a `UNION` value with a single member, whose tag is the argument name. |
| [`union_tag(union)`](#union_tagunion) | Returns the tag of the selected member of `union`, as an [`ENUM`]({% link docs/2.0/sql/data_types/enum.md %}). |

#### `union.tag`

<div class="nostroke_table"></div>

| **Description** | Returns the value of the member `tag` if it is the selected member, and `NULL` otherwise. Dot notation is an alternative syntax for [`union_extract`](#union_extractunion-tag). |
| **Example 1** | `(1::UNION(a INTEGER, b VARCHAR)).a` |
| **Result** | `1` |
| **Example 2** | `(1::UNION(a INTEGER, b VARCHAR)).b` |
| **Result** | `NULL` |

#### `union_extract(union, 'tag')`

<div class="nostroke_table"></div>

| **Description** | Returns the value of the member `tag` if it is the selected member of `union`, and `NULL` otherwise. If the `UNION` type has no member `tag`, an error is raised. |
| **Example 1** | `union_extract(1::UNION(a INTEGER, b FLOAT), 'a')` |
| **Result** | `1` |
| **Example 2** | `union_extract(1::UNION(a INTEGER, b FLOAT), 'b')` |
| **Result** | `NULL` |

#### `union_value(tag := any)`

<div class="nostroke_table"></div>

| **Description** | Creates a `UNION` value with a single member: the tag is the argument name, and the value is the argument. For example, the type of `union_value(k := 'hello')` is `UNION(k VARCHAR)`. Exactly one argument is required. If the argument is `NULL`, the result is not `NULL`: it is a `UNION` value with the tag selected and a `NULL` value. |
| **Example** | `union_value(k := 'hello')` |
| **Result** | `hello` |

#### `union_tag(union)`

<div class="nostroke_table"></div>

| **Description** | Returns the tag of the selected member of `union`. The result is an [`ENUM`]({% link docs/2.0/sql/data_types/enum.md %}) whose values are the tags of the `UNION` type, in the order they are declared. Returns `NULL` if `union` is `NULL`. |
| **Example 1** | `union_tag(1::UNION(a INTEGER, b VARCHAR))` |
| **Result** | `a` |
| **Example 2** | `union_tag('foo'::UNION(num INTEGER, str VARCHAR))` |
| **Result** | `str` |
