---
layout: docu
redirect_from:
- /docs/sql/functions/map
- /docs/stable/sql/functions/map
- /docs/current/sql/functions/map
- /docs/lts/sql/functions/map
- /docs/preview/sql/functions/map
title: Map Functions
---

<!-- markdownlint-disable MD001 -->

This section describes functions and operators for examining and manipulating values of the [`MAP` type]({% link docs/2.0/sql/data_types/map.md %}).
<!-- ref: duckdb/duckdb-web#8105 -->

| Name | Description |
|:--|:-------|
| [`cardinality(map)`](#cardinalitymap) | Returns the number of entries in `map`. |
| [`element_at(map, key)`](#element_atmap-key) | Returns the value for `key` as a list, or an empty list if `map` has no entry for `key`. |
| [`map_concat(maps...)`](#map_concatmaps) | Merges two or more maps. For a key in more than one map, the value is taken from the last map with that key. |
| [`map_contains(map, key)`](#map_containsmap-key) | Returns whether `map` has an entry for `key`. |
| [`map_contains_entry(map, key, value)`](#map_contains_entrymap-key-value) | Returns whether `map` has an entry for `key` with the value `value`. |
| [`map_contains_value(map, value)`](#map_contains_valuemap-value) | Returns whether `map` has an entry with the value `value`. |
| [`map_entries(map)`](#map_entriesmap) | Returns the entries of `map` as a list of structs with the fields `key` and `value`. |
| [`map_extract(map, key)`](#map_extractmap-key) | Returns the value for `key` as a list, or an empty list if `map` has no entry for `key`. |
| [`map_extract_value(map, key)`](#map_extract_valuemap-key) | Returns the value for `key`, or `NULL` if `map` has no entry for `key`. |
| [`map_from_entries(STRUCT(k, v)[])`](#map_from_entriesstructk-v) | Creates a map from a list of entries. |
| [`map_keys(map)`](#map_keysmap) | Returns the keys of `map` as a list. |
| [`map_values(map)`](#map_valuesmap) | Returns the values of `map` as a list. |
| [`map([keys, values])`](#mapkeys-values) | Creates a map from a list of keys and a list of values, or an empty map without arguments. |
| [`map[entry]`](#mapentry) | Returns the value for the key `entry`, or `NULL` if `map` has no entry for that key. |
| [`switch(key, map[, default])`](#switchkey-map-default) | Returns the value in `map` for `key`, or `default` if `map` has no entry for `key`. |

In the functions that take a `key`, `key` must have the key type of `map`, or a type that can be cast to it; otherwise, an error is raised.

#### `cardinality(map)`

<div class="nostroke_table"></div>

| **Description** | Returns the number of entries in `map`. Returns `NULL` if `map` is `NULL`. |
| **Example 1** | `cardinality(MAP {'a': 1, 'b': 2})` |
| **Result** | `2` |
| **Example 2** | `cardinality(MAP {})` |
| **Result** | `0` |

#### `element_at(map, key)`

<div class="nostroke_table"></div>

| **Description** | Returns the value for `key` as a list with one element, or an empty list if `map` has no entry for `key`. To get the value itself, use [`map_extract_value`](#map_extract_valuemap-key). |
| **Example 1** | `element_at(MAP {'a': 1, 'b': 2}, 'b')` |
| **Result** | `[2]` |
| **Example 2** | `element_at(MAP {'a': 1, 'b': 2}, 'c')` |
| **Result** | `[]` |
| **Aliases** | `map_extract(map, key)` |

#### `map_concat(maps...)`

<div class="nostroke_table"></div>

| **Description** | Merges two or more maps into one. For a key in more than one map, the value is taken from the last map with that key. `NULL` arguments are skipped; if all arguments are `NULL`, the result is `NULL`. Fewer than two arguments raise an error. |
| **Example** | `map_concat(MAP {'a': 1, 'b': 2}, MAP {'b': 3, 'c': 4})` |
| **Result** | `{a=1, b=3, c=4}` |

#### `map_contains(map, key)`

<div class="nostroke_table"></div>

| **Description** | Returns whether `map` has an entry for `key`. |
| **Example 1** | `map_contains(MAP {'a': 1, 'b': 2}, 'b')` |
| **Result** | `true` |
| **Example 2** | `map_contains(MAP {'a': 1, 'b': 2}, 'c')` |
| **Result** | `false` |

#### `map_contains_entry(map, key, value)`

<div class="nostroke_table"></div>

| **Description** | Returns whether `map` has an entry for `key` with the value `value`. |
| **Example 1** | `map_contains_entry(MAP {'a': 1, 'b': 2}, 'b', 2)` |
| **Result** | `true` |
| **Example 2** | `map_contains_entry(MAP {'a': 1, 'b': 2}, 'b', 1)` |
| **Result** | `false` |

#### `map_contains_value(map, value)`

<div class="nostroke_table"></div>

| **Description** | Returns whether `map` has an entry with the value `value`. |
| **Example 1** | `map_contains_value(MAP {'a': 1, 'b': 2}, 2)` |
| **Result** | `true` |
| **Example 2** | `map_contains_value(MAP {'a': 1, 'b': 2}, 3)` |
| **Result** | `false` |

#### `map_entries(map)`

<div class="nostroke_table"></div>

| **Description** | Returns the entries of `map` as a list of structs with the fields `key` and `value`. |
| **Example** | `map_entries(MAP {'a': 1, 'b': 2})` |
| **Result** | `[{'key': a, 'value': 1}, {'key': b, 'value': 2}]` |

#### `map_extract(map, key)`

<div class="nostroke_table"></div>

| **Description** | Returns the value for `key` as a list with one element, or an empty list if `map` has no entry for `key`. To get the value itself, use [`map_extract_value`](#map_extract_valuemap-key). |
| **Example 1** | `map_extract(MAP {'a': 1, 'b': 2}, 'b')` |
| **Result** | `[2]` |
| **Example 2** | `map_extract(MAP {'a': 1, 'b': 2}, 'c')` |
| **Result** | `[]` |
| **Aliases** | `element_at(map, key)` |

#### `map_extract_value(map, key)`

<div class="nostroke_table"></div>

| **Description** | Returns the value for `key`, or `NULL` if `map` has no entry for `key`. Unlike [`map_extract`](#map_extractmap-key), it returns the value itself, not a list. |
| **Example 1** | `map_extract_value(MAP {'a': 1, 'b': 2}, 'b')` |
| **Result** | `2` |
| **Example 2** | `map_extract_value(MAP {'a': 1, 'b': 2}, 'c')` |
| **Result** | `NULL` |
| **Aliases** | `map[key]` |

#### `map_from_entries(STRUCT(k, v)[])`

<div class="nostroke_table"></div>

| **Description** | Creates a map from a list of entries. Each entry is a struct with two fields, named or unnamed: the key, then the value. If a key is `NULL` or occurs more than once, an error is raised. Returns `NULL` if the list is `NULL`. |
| **Example 1** | `map_from_entries([('a', 1), ('b', 2)])` |
| **Result** | `{a=1, b=2}` |
| **Example 2** | `map_from_entries([{'k': 'a', 'v': 1}, {'k': 'b', 'v': 2}])` |
| **Result** | `{a=1, b=2}` |

#### `map_keys(map)`

<div class="nostroke_table"></div>

| **Description** | Returns the keys of `map` as a list. |
| **Example** | `map_keys(MAP {'a': 1, 'b': 2})` |
| **Result** | `[a, b]` |

#### `map_values(map)`

<div class="nostroke_table"></div>

| **Description** | Returns the values of `map` as a list. |
| **Example** | `map_values(MAP {'a': 1, 'b': 2})` |
| **Result** | `[1, 2]` |

#### `map([keys, values])`

<div class="nostroke_table"></div>

| **Description** | Creates a map from a list of keys and a list of values: each key gets the value at the same position. If the lists differ in length, or a key is `NULL` or occurs more than once, an error is raised. Without arguments, `map()` returns an empty map. |
| **Example 1** | `map(['a', 'b'], [1, 2])` |
| **Result** | `{a=1, b=2}` |
| **Example 2** | `map()` |
| **Result** | `{}` |

#### `map[entry]`

<div class="nostroke_table"></div>

| **Description** | Returns the value for the key `entry`, or `NULL` if `map` has no entry for that key. |
| **Example 1** | `(MAP {'a': 1, 'b': 2})['b']` |
| **Result** | `2` |
| **Example 2** | `(MAP {'a': 1, 'b': 2})['c']` |
| **Result** | `NULL` |
| **Aliases** | `map_extract_value(map, key)` |

#### `switch(key, map[, default])`

<div class="nostroke_table"></div>

| **Description** | Returns the value in `map` for `key`, or `default` if `map` has no entry for `key`. Without `default`, the result is then `NULL`. If `key` is `NULL`, the result is `default`. `map` must be a constant `MAP` with at least one entry, so `switch` is an alternative to a `CASE key WHEN … THEN … ELSE default END` expression. If the first argument is a `MAP` with `BOOLEAN` keys, `switch(map[, default])` returns the value for the key `true`, or `default` if there is none. |
| **Example 1** | `switch(2, MAP {1: 'one', 2: 'two'})` |
| **Result** | `two` |
| **Example 2** | `switch(3, MAP {1: 'one', 2: 'two'}, 'other')` |
| **Result** | `other` |
| **Example 3** | `switch(MAP {false: 'no', true: 'yes'})` |
| **Result** | `yes` |
