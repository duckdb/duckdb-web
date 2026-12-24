---
blurb: The table below shows all the built-in general-purpose data types.
layout: docu
redirect_from:
- /docs/sql/data_types/overview
- /docs/stable/sql/data_types/overview
- /docs/current/sql/data_types/overview
- /docs/lts/sql/data_types/overview
- /docs/preview/sql/data_types/overview
tested: true
title: Data Types
---

## General-Purpose Data Types

The table below shows all the built-in general-purpose data types. The alternatives listed in the aliases column can be used to refer to these types as well, however, note that the aliases are not part of the SQL standard and hence might not be accepted by other database engines.

| Name                       | Aliases                            | Description                                                                                                |
| :------------------------- | :--------------------------------- | :--------------------------------------------------------------------------------------------------------- |
| `BIGINT`                   | `INT8`, `LONG`                     | Signed eight-byte integer                                                                                  |
| `BIT`                      | `BITSTRING`                        | String of 1s and 0s                                                                                        |
| `BLOB`                     | `BYTEA`, `BINARY`, `VARBINARY`     | Variable-length binary data                                                                                |
| `BIGNUM`                   |                                    | Variable-length integer                                                                                    |
| `BOOLEAN`                  | `BOOL`, `LOGICAL`                  | Logical Boolean (`true` / `false`)                                                                         |
| `DATE`                     |                                    | Calendar date (year, month, day)                                                                           |
| `DECIMAL(prec, scale)`     | `NUMERIC(prec, scale)`             | Fixed-precision number with the given width (precision) and scale, defaults to `prec = 18` and `scale = 3` |
| `DOUBLE`                   | `FLOAT8`                           | Double precision floating-point number (8 bytes)                                                           |
| `FLOAT`                    | `FLOAT4`, `REAL`                   | Single precision floating-point number (4 bytes)                                                           |
| `GEOMETRY`                 |                                    | Geospatial entity, see the [`GEOMETRY` data type]({% link docs/2.0/sql/data_types/geometry.md %})              |
| `HUGEINT`                  |                                    | Signed sixteen-byte integer                                                                                |
| `INTEGER`                  | `INT4`, `INT`, `SIGNED`            | Signed four-byte integer                                                                                   |
| `INTERVAL`                 |                                    | Date / time delta                                                                                          |
| `JSON`                     |                                    | JSON object (via the [`json` extension]({% link docs/2.0/data/json/overview.md %}))                    |
| `SMALLINT`                 | `INT2`, `SHORT`                    | Signed two-byte integer                                                                                    |
| `TIME`                     |                                    | Time of day (no time zone)                                                                                 |
| `TIMESTAMP WITH TIME ZONE` | `TIMESTAMPTZ`                      | Combination of time and date that uses the current time zone                                               |
| `TIMESTAMP`                | `DATETIME`                         | Combination of time and date                                                                               |
| `TINYINT`                  | `INT1`                             | Signed one-byte integer                                                                                    |
| `UBIGINT`                  |                                    | Unsigned eight-byte integer                                                                                |
| `UHUGEINT`                 |                                    | Unsigned sixteen-byte integer                                                                              |
| `UINTEGER`                 |                                    | Unsigned four-byte integer                                                                                 |
| `USMALLINT`                |                                    | Unsigned two-byte integer                                                                                  |
| `UTINYINT`                 |                                    | Unsigned one-byte integer                                                                                  |
| `UUID`                     |                                    | [UUID data type]({% link docs/2.0/sql/data_types/numeric.md %}#universally-unique-identifiers-uuids)   |
| `VARCHAR`                  | `CHAR`, `BPCHAR`, `TEXT`, `STRING` | Variable-length character string                                                                           |

Implicit and explicit typecasting is possible between numerous types, see the [Typecasting]({% link docs/2.0/sql/data_types/typecasting.md %}) page for details.

## Nested / Composite Types

A composite type is a data type that defines a composed value structure. The structure consists of multiple parts called _children_. The composite type itself is referred to as the _parent_.

Every child has a data type, and child data types can themselves be composite. Therefore, composite types are often referred to as _nested types_.

A composite type imposes its structure on its values: each value mirrors the parent/child relationship defined by the type.

DuckDB supports the following composite types: [`ARRAY`]({% link docs/2.0/sql/data_types/array.md %}), [`LIST`]({% link docs/2.0/sql/data_types/list.md %}), [`MAP`]({% link docs/2.0/sql/data_types/map.md %}), [`STRUCT`]({% link docs/2.0/sql/data_types/struct.md %}), [`TUPLE`]({% link docs/2.0/sql/data_types/struct.md %}#tuples), and [`UNION`]({% link docs/2.0/sql/data_types/union.md %}).

> Although `UNION` is a composite type, it behaves differently from the others, so it is explained in more detail in the [`UNION` section](#union).

### Children

Composite types differ in the nature of the relationship between parent and child. This relationship determines the properties of a composite type: the number and the data type of the children, how the children are accessed, and how values are compared.

* The children of composite types are referred to as:
    * _elements_: `LIST` and `ARRAY`
    * _entries_: `TUPLE`, `STRUCT`, and `MAP`
    * _members_: `UNION`

    Entries of a `STRUCT` are also referred to as _fields_.

* The children of composite types are addressed by:
    * _index_: An integer indicating the 1-based position of the child. Index access is the only kind of access for `LIST`, `ARRAY`, and `TUPLE`. The entries of a `STRUCT` can also be accessed by index.
    * _key_: A unique identifier of a child within its parent. The keys of a `STRUCT` are of the `VARCHAR` data type. The keys of a `MAP` can be of any data type, but the `MAP` type declares a single key data type for all its keys.
    * _tag_: A `VARCHAR` key used only by the `UNION` type.

    Keys of a `STRUCT` are also referred to as _field names_.

* _Bind time_ is when DuckDB resolves the names and data types in a query, before running it. _Run time_ is when DuckDB runs the query.

<style>
.composite_types_table td, .composite_types_table th { border-left: 1px solid var(--border-color); }
.composite_types_table .first_col { border-left: none; }
.composite_types_table td, .composite_types_table th { padding-left: 2px !important; padding-right: 2px !important; }
.composite_types_table { --row-header-indent: 1.5em; }
.composite_types_table .indented { padding-left: var(--row-header-indent) !important; }
.composite_types_table .indented2 { padding-left: calc(2 * var(--row-header-indent)) !important; }
.composite_types_table .indented3 { padding-left: calc(3 * var(--row-header-indent)) !important; }
.composite_types_table tr.group_row > td:not(.group_data) { padding-top: 4px !important; padding-bottom: 0 !important; line-height: 1.2; }
.composite_types_table td.group_data { vertical-align: bottom; }
.composite_types_table sup { line-height: 0; }
.composite_types_table td.indented3 { border-top: none !important; position: relative; }
.composite_types_table td.indented3::before { content: ""; position: absolute; top: -1px; left: calc(2 * var(--row-header-indent)); right: 0; border-top: 1px dotted var(--border-color); }
.composite_types_table td.key_label { border-top: none !important; position: relative; }
.composite_types_table td.key_label::before { content: ""; position: absolute; top: -1px; left: calc(2 * var(--row-header-indent)); right: 0; border-top: 1px dashed var(--border-color); }
.composite_types_table tr.after_group > td { border-top: none !important; padding-top: 0 !important; }
.composite_types_table tbody td:not([style]) { white-space: nowrap; }
.composite_types_table thead th { border-bottom: 2px solid var(--border-color); }
.composite_types_table .row_header_end { border-right: 2px solid var(--border-color); }
.composite_types_table tr, .composite_types_table td { border-bottom: none !important; }
.composite_types_table tr.level1 > td { border-top: 2px solid var(--border-color); }
.composite_types_table tr.level2 > td { border-top: 1px solid var(--border-color); }
.composite_types_table tr.level3 > td { border-top: 1px dashed var(--border-color); }
.composite_types_table tr.level4 > td { border-top: 1px dotted var(--border-color); }
.composite_types_table sup a { text-decoration: none; }
.composite_types_notes, .composite_types_notes li { font-size: var(--type-body-small, 13px) !important; line-height: 1.55; }
.composite_types_table > tbody > tr:hover { background: none !important; }
.composite_types_table tr.syntax_row code { white-space: nowrap; }
.composite_types_table td.fn_wrap code { white-space: nowrap; }
.composite_types_table code:has(+ wbr) { display: block; width: fit-content; margin: 0 auto 2px auto !important; }
.composite_types_table tr.syntax_row > td:not(.first_col), .composite_types_table tr.syntax_value > td:not(.first_col) { padding-left: 6px !important; padding-right: 6px !important; }
</style>

<div class="center_aligned_header_table"></div>
<table class="composite_types_table">
<thead>
<tr>
<th class="first_col row_header_end"></th>
<th markdown="span">[`LIST`]({% link docs/2.0/sql/data_types/list.md %})</th>
<th markdown="span">[`ARRAY`]({% link docs/2.0/sql/data_types/array.md %})</th>
<th markdown="span">[`TUPLE`]({% link docs/2.0/sql/data_types/struct.md %}#tuples)</th>
<th markdown="span">[`STRUCT`]({% link docs/2.0/sql/data_types/struct.md %})</th>
<th markdown="span">[`UNION`]({% link docs/2.0/sql/data_types/union.md %})</th>
<th markdown="span">[`MAP`]({% link docs/2.0/sql/data_types/map.md %})</th>
</tr>
</thead>
<tbody>
<tr class="level1 group_row syntax_row">
<td class="first_col row_header_end" markdown="span">**Syntax**</td>
<td rowspan="2" class="group_data" style="text-align: center" markdown="span">`⟨T⟩[]`</td>
<td rowspan="2" class="group_data" style="text-align: center" markdown="span">`⟨T⟩[⟨n⟩]`</td>
<td rowspan="2" class="group_data" style="text-align: center" markdown="span">`TUPLE`<wbr>`(⟨T⟩, ...)`</td>
<td rowspan="2" class="group_data" style="text-align: center" markdown="span">`STRUCT`<wbr>`(⟨k⟩ ⟨T⟩, ...)`</td>
<td rowspan="2" class="group_data" style="text-align: center" markdown="span">`UNION`<wbr>`(⟨t⟩ ⟨T⟩, ...)`</td>
<td rowspan="2" class="group_data" style="text-align: center" markdown="span">`MAP`<wbr>`(⟨K⟩, ⟨V⟩)`</td>
</tr>
<tr class="after_group syntax_row">
<td class="first_col row_header_end indented" markdown="span">DDL</td>
</tr>
<tr class="level2 syntax_value">
<td class="first_col row_header_end indented" markdown="span">value</td>
<td style="text-align: center" markdown="span">`[⟨v⟩, ...]`</td>
<td style="text-align: center" class="fn_wrap" markdown="span">`array_value`<wbr>`(⟨v⟩, ...)`</td>
<td style="text-align: center" markdown="span">`(⟨v⟩, ...)`</td>
<td style="text-align: center" markdown="span">`{'⟨k⟩': ⟨v⟩, ...}`</td>
<td style="text-align: center" class="fn_wrap" markdown="span">`union_value`<wbr>`(⟨t⟩ := ⟨v⟩)`</td>
<td style="text-align: center" markdown="span">`MAP {⟨k⟩: ⟨v⟩, ...}`</td>
</tr>
<tr class="level1 group_row">
<td class="first_col row_header_end" markdown="span">**Children**</td>
<td class="group_data" rowspan="2" style="text-align: center" markdown="span">variable</td>
<td class="group_data" rowspan="2" colspan="4" style="text-align: center" markdown="span">fixed</td>
<td class="group_data" rowspan="2" style="text-align: center" markdown="span">variable</td>
</tr>
<tr class="after_group">
<td class="first_col row_header_end indented" markdown="span">cardinality<sup>[1](#composite-types-note-1)</sup></td>
</tr>
<tr class="level2">
<td class="first_col row_header_end indented" markdown="span">name</td>
<td colspan="2" style="text-align: center" markdown="span">elements</td>
<td colspan="2" style="text-align: center" markdown="span">entries</td>
<td style="text-align: center" markdown="span">members</td>
<td style="text-align: center" markdown="span">entries</td>
</tr>
<tr class="level2">
<td class="first_col row_header_end indented" markdown="span">data types<sup>[2](#composite-types-note-2)</sup></td>
<td colspan="2" style="text-align: center" markdown="span">homogeneous</td>
<td colspan="3" style="text-align: center" markdown="span">heterogeneous</td>
<td style="text-align: center" markdown="span">homogeneous</td>
</tr>
<tr class="level1 group_row">
<td class="first_col row_header_end" markdown="span">**Access**</td>
<td class="group_data" rowspan="2" colspan="2" style="text-align: center" markdown="span">run time</td>
<td class="group_data" rowspan="2" colspan="3" style="text-align: center" markdown="span">bind time</td>
<td class="group_data" rowspan="2" style="text-align: center" markdown="span">run time</td>
</tr>
<tr class="after_group">
<td class="first_col row_header_end indented" markdown="span">resolve at<sup>[3](#composite-types-note-3)</sup></td>
</tr>
<tr class="level2">
<td class="first_col row_header_end indented" markdown="span">using<sup>[4](#composite-types-note-4)</sup></td>
<td colspan="3" style="text-align: center" markdown="span">index</td>
<td style="text-align: center" markdown="span">index or key</td>
<td style="text-align: center" markdown="span">tag</td>
<td style="text-align: center" markdown="span">key (case-sensitive)</td>
</tr>
<tr class="level2">
<td class="first_col row_header_end indented" markdown="span">operator<sup>[5](#composite-types-note-5)</sup></td>
<td colspan="3" style="text-align: center" markdown="span">[`c[i]`]({% link docs/2.0/sql/functions/list.md %}#listindex)</td>
<td style="text-align: center" markdown="span">[`c.k`]({% link docs/2.0/sql/functions/struct.md %}#structentry), [`c['k']`]({% link docs/2.0/sql/functions/struct.md %}#structentry-1)</td>
<td style="text-align: center" markdown="span">[`c.t`]({% link docs/2.0/sql/functions/union.md %}#uniontag)</td>
<td style="text-align: center" markdown="span">[`c[k]`]({% link docs/2.0/sql/functions/map.md %}#mapentry)</td>
</tr>
<tr class="level2 group_row">
<td class="first_col row_header_end indented" markdown="span">function</td>
<td class="group_data" rowspan="2" colspan="2" style="text-align: center" markdown="span">[`list_extract`<wbr>`(c, i)`]({% link docs/2.0/sql/functions/list.md %}#list_extractlist-index)</td>
<td class="group_data" rowspan="2" colspan="2" style="text-align: center" markdown="span">[`struct_extract_at`<wbr>`(c, i)`]({% link docs/2.0/sql/functions/struct.md %}#struct_extract_atstruct-idx)</td>
<td class="group_data" colspan="2" rowspan="3"></td>
</tr>
<tr class="after_group">
<td class="first_col row_header_end indented2" markdown="span">index</td>
</tr>
<tr class="level4">
<td class="first_col row_header_end indented3" markdown="span">range<sup>[6](#composite-types-note-6)</sup></td>
<td colspan="2" style="text-align: center" markdown="span">[1, _n_] or [−_n_, −1]</td>
<td colspan="2" style="text-align: center" markdown="span">[1, _n_]</td>
</tr>
<tr class="level3">
<td class="first_col row_header_end indented2 key_label" markdown="span">key</td>
<td colspan="3" rowspan="2"></td>
<td style="text-align: center" class="fn_wrap" markdown="span">[`struct_extract`<wbr>`(c, 'k')`]({% link docs/2.0/sql/functions/struct.md %}#struct_extractstruct-entry)</td>
<td style="text-align: center" class="fn_wrap" markdown="span">[`union_extract`<wbr>`(c, 't')`]({% link docs/2.0/sql/functions/union.md %}#union_extractunion-tag)</td>
<td style="text-align: center" class="fn_wrap" markdown="span">[`map_extract_value`<wbr>`(c, k)`]({% link docs/2.0/sql/functions/map.md %}#map_extract_valuemap-key)</td>
</tr>
<tr class="level4">
<td class="first_col row_header_end indented3" markdown="span">data type<sup>[7](#composite-types-note-7)</sup></td>
<td colspan="2" style="text-align: center" markdown="span">`VARCHAR`</td>
<td style="text-align: center" markdown="span">`ANY`</td>
</tr>
<tr class="level1">
<td class="first_col row_header_end" markdown="span">**Comparison**<sup>[8](#composite-types-note-8)</sup></td>
<td colspan="3" style="text-align: center" markdown="span">index &amp; value</td>
<td style="text-align: center" markdown="span">key &amp; value</td>
<td style="text-align: center" markdown="span">tag &amp; value</td>
<td style="text-align: center" markdown="span">index, key &amp; value</td>
</tr>
</tbody>
</table>

<ol class="composite_types_notes">
<li id="composite-types-note-1" markdown="span">_Cardinality_ is the number of children. See also the [`cardinality`]({% link docs/2.0/sql/functions/map.md %}#cardinalitymap) and [`length`]({% link docs/2.0/sql/functions/list.md %}#lengthlist) functions.</li>
<li id="composite-types-note-2" markdown="span">The children of `LIST`, `ARRAY`, and `MAP` are _homogeneous_: all children of the same parent have the same data type. The children of `TUPLE`, `STRUCT`, and `UNION` are _heterogeneous_: different children of the same parent can have different data types.</li>
<li id="composite-types-note-3" markdown="span">Access of heterogeneous children is resolved at bind time, because the data type of the result depends on which child is accessed. Their index or key must therefore be a constant, and an error is raised if no such child exists. No such restriction applies to accessing homogeneous children, which is resolved at run time: the index or key can therefore be any expression, and `NULL` is returned if no such child exists.</li>
<li id="composite-types-note-4" markdown="span">The positions correspond to the order in which the children are defined: in the value for `LIST`, `ARRAY`, and `MAP`, and in the composite type for `TUPLE` and `STRUCT`.</li>
<li id="composite-types-note-5" markdown="span">The operators are shorthand for functions, such as [`list_extract`]({% link docs/2.0/sql/functions/list.md %}#list_extractlist-index), [`struct_extract`]({% link docs/2.0/sql/functions/struct.md %}#struct_extractstruct-entry), and [`map_extract_value`]({% link docs/2.0/sql/functions/map.md %}#map_extract_valuemap-key). Each composite type has more functions, whose functionality may overlap with that of the operators and the functions in the table: for example, `array_extract` is equivalent to `list_extract`. Note that the `map_extract` function returns a list that contains the value, rather than the value itself. The entries of a `STRUCT` cannot be accessed by index using the `c[i]` operator, and the members of a `UNION` cannot be accessed using the `c['t']` operator.</li>
<li id="composite-types-note-6" markdown="span">_n_ is the number of children. A negative index counts from the end: `-1` refers to the last element.</li>
<li id="composite-types-note-7" markdown="span">The keys of a `STRUCT` and the tags of a `UNION` are case-insensitive. The keys of a `MAP` are case-sensitive, and cannot be `NULL`. See also the [examples of case sensitivity]({% link docs/2.0/sql/dialect/keywords_and_identifiers.md %}#case-sensitivity-of-keys-in-nested-data-structures).</li>
<li id="composite-types-note-8" markdown="span">Two structs are compared by key, so two structs with the same keys and values are equal, regardless of the order of their entries. Two maps are compared like two lists of entries: entry by entry, in order, comparing the keys first and then the values.</li>
</ol>

### `UNION`

A `UNION` type declares a list of alternative data types, and each value of a `UNION` type holds a value of one of these data types.

> Warning The `UNION` type should not be confused with the [`UNION` set operator]({% link docs/2.0/sql/query_syntax/setops.md %}#union).

`UNION` is a composite type because it is implemented on top of `STRUCT`: internally, a `UNION` value is a `STRUCT` value with the _tag_ as its first entry, followed by one entry for each of the alternative _members_ of the union. However, a `UNION` value holds only one member at a time, and the entries of the other members are `NULL`. Therefore, `UNION` is easier to understand as a multi-typed value rather than a multi-valued type.

Strictly speaking, a value cannot be of multiple data types. All values of a `UNION` column are of the same data type: the `UNION` type, which declares the members, each with its own tag and data type. A `UNION` value _boxes_ a single value: like a box, the `UNION` value is always of the `UNION` type, while the value inside it is of the data type of the member that it holds. The tag labels the box: it identifies the member, and thereby the data type of the boxed value. What differs from value to value is the member that the box holds. The `union_tag` function returns the tag of that member, as an `ENUM` of all the tags of the `UNION` type. Addressing a member that the value does not hold returns `NULL`:

```sql
SELECT u, union_tag(u) AS tag, u.num, u.str
FROM (VALUES (1::UNION(num INTEGER, str VARCHAR)), ('two')) t(u);
```

|  u  | tag | num  | str  |
|-----|-----|-----:|------|
| 1   | num | 1    | NULL |
| two | str | NULL | two  |

### `VARIANT`

Like a `UNION` value, a `VARIANT` value boxes a single value whose data type can differ from value to value. Unlike the `UNION` type, the `VARIANT` type does not declare the alternative data types: instead of a tag that identifies one of the declared members, each `VARIANT` value stores the data type of the boxed value itself. Therefore, a `VARIANT` value can box a value of any data type, and you can think of `VARIANT` as a generalization of `UNION`: a union of all data types.

### Updating Values of Nested Types

When performing _updates_ on values of nested types, DuckDB performs a _delete_ operation followed by an _insert_ operation.
When used in a table with ART indexes (either via explicit indexes or primary keys/unique constraints), this can lead to [unexpected constraint violations]({% link docs/2.0/sql/indexes.md %}#constraint-checking-in-update-statements).

## Nesting

`ARRAY`, `LIST`, `MAP`, `STRUCT`, `TUPLE`, and `UNION` types can be arbitrarily nested to any depth, so long as the type rules are observed.

Struct with `LIST`s:

```sql
SELECT {'birds': ['duck', 'goose', 'heron'], 'aliens': NULL, 'amphibians': ['frog', 'toad']};
```

Struct with list of `MAP`s:

```sql
SELECT {'test': [MAP([1, 5], [42.1, 45]), MAP([1, 5], [42.1, 45])]};
```

A list of `UNION`s:

```sql
SELECT [union_value(num := 2), union_value(str := 'ABC')::UNION(str VARCHAR, num INTEGER)];
```

## Performance Implications

The choice of data types can have a strong effect on performance. Please consult the [Performance Guide]({% link docs/2.0/guides/performance/schema.md %}) for details.
