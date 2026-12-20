---
layout: docu
redirect_from:
- /docs/stable/sql/functions/geometry
- /docs/current/sql/functions/geometry
- /docs/lts/sql/functions/geometry
- /docs/preview/sql/functions/geometry
title: Geometry Functions
---

This section describes the functions for examining and manipulating [`GEOMETRY`]({% link docs/2.0/sql/data_types/geometry.md %}) values.

> The `spatial` extension provides additional functions for working with `GEOMETRY` values, which are documented in the [Spatial Functions]({% link docs/2.0/core_extensions/spatial/functions.md %}) section.

## Geometry Operators

The table below lists the operators that can be used with `GEOMETRY` values.

| Operator | Description | Example | Result |
|:-|:--|:---|:--|
| `&&` | Returns true if the geometries bounding boxes intersect. Equivalent to `ST_Intersects_Extent`. | `'POINT(5 5)'::GEOMETRY && 'LINESTRING(0 0, 10 20)'::GEOMETRY` | `true` |

## Built-in Geometry Functions

| Name | Description |
|:-----|:------------|
| [`ST_GeomFromWKB`](#st_geomfromwkb-function) | Creates a geometry from Well-Known Binary (WKB) representation |
| [`ST_AsWKB`](#st_aswkb-function) | Returns the Well-Known Binary (WKB) representation of the geometry |
| [`ST_AsWKT`](#st_aswkt-function) | Returns the Well-Known Text (WKT) representation of the geometry |
| [`ST_Intersects_Extent`](#st_intersects_extent-function) | Returns true if the geometries bounding boxes intersect |
| [`ST_CRS`](#st_crs-function) | Returns the Coordinate Reference System (CRS) identifier of the geometry |
| [`ST_SetCRS`](#st_setcrs-function) | Sets the Coordinate Reference System (CRS) identifier of the geometry |
| [`vertex_extract`](#vertex_extract-function) | Extracts the specified coordinate (`x`, `y`, `z` or `m`) from a point geometry |

### `ST_GeomFromWKB` Function

<div class="nostroke_table"></div>

| **Description** | Creates a geometry from Well-Known Binary (WKB) representation |
| **Example** | `ST_GeomFromWKB('\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\xF0?\x00\x00\x00\x00\x00\x00\x00@')` |
| **Result** | `POINT(1 2)` |

### `ST_AsWKB` Function

<div class="nostroke_table"></div>

| **Description** | Returns the Well-Known Binary (WKB) representation of the geometry |
| **Example** | `ST_AsWKB('POINT(1 2)'::GEOMETRY)` |
| **Result** | `\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\xF0?\x00\x00\x00\x00\x00\x00\x00@` |
| **Alias** | `ST_AsBinary` |

### `ST_AsWKT` Function

<div class="nostroke_table"></div>

| **Description** | Returns the Well-Known Text (WKT) representation of the geometry |
| **Example** | `ST_AsText('POINT(1 2)'::GEOMETRY)` |
| **Result** | `POINT (1 2)` |
| **Alias** | `ST_AsText` |

### `ST_Intersects_Extent` Function

<div class="nostroke_table"></div>

| **Description** | Returns true if the geometries bounding boxes intersect |
| **Example** | `'POINT(5 5)'::GEOMETRY && 'LINESTRING(0 0, 10 20)'::GEOMETRY` |
| **Result** | `true` |
| **Alias** | `&&` |

### `ST_CRS` Function

<div class="nostroke_table"></div>

| **Description** | Returns the Coordinate Reference System (CRS) identifier of the geometry |
| **Example** | `ST_CRS('POINT(1 2)'::GEOMETRY('OGC:CRS84'))` |
| **Result** | `OGC:CRS84` |

### `ST_SetCRS` Function

<div class="nostroke_table"></div>

| **Description** | Sets the Coordinate Reference System (CRS) identifier of the geometry |
| **Example** | `typeof(ST_SetCRS('POINT(1 2)'::GEOMETRY, 'OGC:CRS84'))` |
| **Result** | `GEOMETRY('OGC:CRS84')` |

<!-- ref: duckdb/duckdb#23252 duckdb/duckdb-web#6920 -->

### `vertex_extract` Function

<div class="nostroke_table"></div>

| **Description** | Extracts the specified coordinate (`x`, `y`, `z` or `m`) from a point geometry |
| **Example** | `vertex_extract('POINT Z(1 2 3)'::GEOMETRY, 'z')` |
| **Result** | `3.0` |

`vertex_extract` returns the coordinate as a `DOUBLE`.
The coordinate name is a constant `VARCHAR`: `'x'`, `'y'`, `'z'` or `'m'`, case-insensitive.
Any other name, a `NULL` name and a name that is not a constant raise a `Binder Error`.

Only a non-empty point has coordinates.
For any other geometry type, an empty point, a `NULL` geometry, and a point without the requested coordinate, `vertex_extract` returns `NULL`:

```sql
SELECT vertex_extract('POINT(1 2)'::GEOMETRY, 'x') AS x,
       vertex_extract('POINT(1 2)'::GEOMETRY, 'y') AS y,
       vertex_extract('POINT(1 2)'::GEOMETRY, 'z') AS z;
```

| x | y | z |
|--:|--:|--:|
| 1.0 | 2.0 | NULL |

The `.x`, `.y`, `.z` and `.m` syntax on a `GEOMETRY` value is shorthand for `vertex_extract` with that coordinate name:

```sql
SELECT ('POINT(1 2)'::GEOMETRY).x AS x,
       ('POINT(1 2)'::GEOMETRY).y AS y,
       ('POINT(1 2)'::GEOMETRY).z AS z;
```

| x | y | z |
|--:|--:|--:|
| 1.0 | 2.0 | NULL |

> New The `vertex_extract` function was introduced in DuckDB 2.0.0.
