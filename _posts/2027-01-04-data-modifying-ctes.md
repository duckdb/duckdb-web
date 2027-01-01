---
layout: post
title: "DuckDB's Data-Modifying CTEs: Load Data and Write the Load Log in One Statement"
authors:
  - Roland Bouman
excerpt: "In DuckDB 2.0, a CTE can contain an `INSERT`, `UPDATE`, `DELETE` or `COPY ... TO` statement. This post demonstrates how to use this feature to load a remote dataset into a table and record the load event itself in another table, all in one statement."
tag: using-duckdb
---


## Traceable Loads

A recurring load should be traceable: which load added each row, what it read, and what it changed. Typically, each load gets an ID and a row in a separate load log table.

In conventional SQL, this requires multiple statements: `INSERT`ing the log row, fetching its ID, adding that ID to each loaded row, and finally, updating the log row with the outcome.

Wrapping these statements in a transaction already makes them all or nothing. Data-modifying CTEs let you express the dependent steps, including passing the load ID from one to the next, as a single statement.

Data-modifying CTEs are new in DuckDB 2.0. The feature was inspired by [PostgreSQL](https://www.postgresql.org/docs/current/queries-with.html#QUERIES-WITH-MODIFYING), which has supported it since version 9.1.

## Data-Modifying CTEs

Until DuckDB 2.0, [CTEs](https://duckdb.org/docs/2.0/sql/query_syntax/with) had to contain a read-only query, typically a `SELECT`. As of DuckDB 2.0, CTEs may also contain constructs that [write data](https://duckdb.org/docs/2.0/sql/query_syntax/with#data-modifying-ctes):

* [`INSERT`](https://duckdb.org/docs/2.0/sql/statements/insert), [`UPDATE`](https://duckdb.org/docs/2.0/sql/statements/update) and [`DELETE`](https://duckdb.org/docs/2.0/sql/statements/delete) change a table ([#21634](https://github.com/duckdb/duckdb/pull/21634)). With a [`RETURNING` clause](https://duckdb.org/docs/2.0/sql/statements/insert#returning-clause), the CTE returns the affected rows, so the rest of the statement can use them.
* [`COPY ... TO`](https://duckdb.org/docs/2.0/sql/statements/copy#copy--to) writes a file ([#24217](https://github.com/duckdb/duckdb/pull/24217)). The CTE returns what `COPY` reports: the number of rows written and, with the `RETURN_FILES` or `RETURN_STATS` options, the files it wrote.

For example, the following statement removes rows from a staging table and stores them in an archive:

```sql
WITH moved AS MATERIALIZED (
    DELETE FROM staging
    RETURNING *
)
INSERT INTO archive
SELECT * FROM moved;
```

## An Ever-Changing Feed

The U.S. Geological Survey's [Earthquake Hazards Program](https://earthquake.usgs.gov/) publishes free, near real-time [GeoJSON feeds](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php) of worldwide earthquake events. Feeds are named by time window and magnitude. For example, `4.5_day.geojson` holds earthquakes of magnitude 4.5 and up from the past day, about 10 events:

```text
https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson
```

This feed is a good test of a staging process, because it doesn't simply grow:

* It is a *sliding window*: two loads an hour apart see mostly the same events.
* Seismologists revise events after the first automatic estimate to refine magnitude and location.
* Sometimes nothing happens at all: the feed is regenerated, but contains exactly the same events as before.

The load and its log need to tell new events from those that are already known or revised.

### What the Feed Looks Like

An abridged response:

```json
{
    "type": "FeatureCollection",
    "metadata": {
        "generated": 1798027740000,
        ...
    },
    "features": [
        {
            "type": "Feature",
            "id": "us7000u820",
            "properties": {
                "mag": 4.6,
                "place": "99 km E of La Tirana, Chile",
                "time": 1798017072351,
                "updated": 1798024422602,
                "status": "reviewed",
                ...
            },
            "geometry": {
                "type": "Point",
                "coordinates": [-68.7062, -20.3034, 122.837]
            }
        },
        ...
    ]
}
```

We want to collect:

* `metadata`: from here, we only need `generated`.
* `features`: one object per earthquake. From each, we collect the `id` (which remains stable) and its longitude, latitude and depth in km. We also collect a few `properties`: `mag` (magnitude), `place`, `time`, `updated` (moment of revision) and its `status` (for reference, see the [ComCat docs](https://earthquake.usgs.gov/data/comcat/)).

### Reading the Feed

A table [macro](https://duckdb.org/docs/2.0/sql/statements/create_macro) turns the feed into one row per earthquake:

```sql
CREATE MACRO usgs_feed( url VARCHAR ) AS TABLE
SELECT
    filename AS feed_url,
    epoch_ms(metadata.generated)::TIMESTAMP_MS AS feed_generated_at,
    f.id,
    epoch_ms(f.properties.updated)::TIMESTAMP_MS AS updated_at,
    epoch_ms(f.properties.time)::TIMESTAMP_MS AS occurred_at,
    f.properties.mag AS magnitude,
    f.properties.place,
    f.properties.status,
    f.geometry.coordinates[1] AS longitude,
    f.geometry.coordinates[2] AS latitude,
    f.geometry.coordinates[3] AS depth_km
FROM read_json(url, geojson := false, filename = true, columns = {
        metadata: 'STRUCT(generated BIGINT)',
        features: 'STRUCT(
            id VARCHAR,
            properties STRUCT(mag DOUBLE, place VARCHAR, time BIGINT, updated BIGINT, status VARCHAR),
            geometry STRUCT(coordinates DOUBLE[])
        )[]'
    }) AS usgs
LEFT JOIN LATERAL unnest(usgs.features) AS t(f) ON true;
```

The [`columns` parameter](https://duckdb.org/docs/2.0/data/json/loading_json#parameters) of `read_json` declares which members to read, and their types. A nested object is declared as a [`STRUCT`](https://duckdb.org/docs/2.0/sql/data_types/struct) that lists only the members we need, and `read_json` skips the rest.

The other parts of the macro:

* `geojson := false` ensures that feeds whose URL ends in `.geojson` are read as plain JSON rather than [GeoJSON](https://duckdb.org/docs/2.0/data/json/loading_json#geojson).
* `filename = true` ensures the URL is reported in the `filename` output column.
* `unnest()` [unwinds](https://duckdb.org/docs/2.0/sql/query_syntax/unnest) the `features` list into individual rows. `LEFT JOIN ... ON true` ensures that a feed without events still produces a row (see [Loads That Find Nothing](#loads-that-find-nothing)).

  > DuckDB detects [lateral joins](https://duckdb.org/docs/2.0/sql/query_syntax/from#lateral-joins), so `LATERAL` is optional. We write it for clarity.
* [`epoch_ms`](https://duckdb.org/docs/2.0/sql/functions/timestamp) converts the milliseconds to a [`TIMESTAMP_MS`](https://duckdb.org/docs/2.0/sql/data_types/timestamp), in UTC.

Timestamps are named according to the event, followed by `_at`: `feed_generated_at`, `updated_at`, and `occurred_at` for the feed's `time`.

```sql
SELECT occurred_at, magnitude, place
FROM usgs_feed(
    'https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson'
)
ORDER BY occurred_at DESC
LIMIT 3;
```

| occurred_at             | magnitude | place                       |
|-------------------------|----------:|-----------------------------|
| 2026-12-23 09:11:12.351 |       4.6 | 99 km E of La Tirana, Chile |
| 2026-12-23 07:10:52.179 |       4.9 | south of the Fiji Islands   |
| 2026-12-23 00:45:13.918 |       4.7 | 7 km SE of El Cacao, Panama |

These rows are a snapshot from 23 December 2026. The live feed returns different ones.

## The Load Log and the Staging Table

The load log has one row per successful load: an ID from a [sequence](https://duckdb.org/docs/2.0/sql/statements/create_sequence), the start time, the feed it read, and event counts:

```sql
CREATE SEQUENCE load_id_seq;

CREATE TABLE load_log (
    load_id             BIGINT PRIMARY KEY,
    load_started_at     TIMESTAMP DEFAULT (current_timestamp AT TIME ZONE 'UTC'),
    feed_url            VARCHAR NOT NULL,
    feed_generated_at   TIMESTAMP_MS NOT NULL,
    event_count         INTEGER,
    new_event_count     INTEGER,
    revised_event_count INTEGER
);
```

`load_started_at` records when *we* ran the load. `current_timestamp` returns the [start of the transaction](https://duckdb.org/docs/2.0/sql/functions/timestamptz#current_timestamp), so a single-statement load has one start time for everything it writes. `AT TIME ZONE 'UTC'` makes it a UTC timestamp, like those of the feed.

The staging table keeps every *version* of an earthquake, one row per `updated_at`. Each row records its load and whether it was new or revised:

```sql
CREATE TABLE earthquakes (
    load_id     BIGINT NOT NULL REFERENCES load_log (load_id),
    change      VARCHAR,
    id          VARCHAR,
    updated_at  TIMESTAMP_MS,
    occurred_at TIMESTAMP_MS,
    magnitude   DOUBLE,
    place       VARCHAR,
    status      VARCHAR,
    longitude   DOUBLE,
    latitude    DOUBLE,
    depth_km    DOUBLE,
    PRIMARY KEY (id, updated_at)
);
```

The foreign key ties every staged earthquake to a load.

## One Statement per Load

The load does three things:

1. Read the feed and classify each event as new, revised or already known.
2. Write the load log row.
3. Insert the new and revised events.

```sql
WITH
new_load AS MATERIALIZED (
    SELECT nextval('load_id_seq') AS load_id
),
latest_known AS (
    SELECT id, arg_max_null(COLUMNS(* EXCLUDE (id, load_id, change)), updated_at)
    FROM earthquakes
    GROUP BY id
),
feed AS MATERIALIZED (
    SELECT
        new_load.load_id,
        CASE
            WHEN usgs.id IS NULL THEN NULL
            WHEN known.id IS NULL THEN 'new'
            WHEN usgs.updated_at > known.updated_at
                AND (usgs.occurred_at, usgs.magnitude, usgs.place, usgs.status,
                     usgs.longitude, usgs.latitude, usgs.depth_km)
                    IS DISTINCT FROM
                    (known.occurred_at, known.magnitude, known.place, known.status,
                     known.longitude, known.latitude, known.depth_km)
                THEN 'revised'
        END AS change,
        usgs.*
    FROM new_load
    CROSS JOIN usgs_feed(
        'https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson'
    ) AS usgs
    LEFT JOIN latest_known AS known ON known.id = usgs.id
),
log_written AS MATERIALIZED (
    INSERT INTO load_log BY NAME
    SELECT
        load_id,
        any_value(feed_url) AS feed_url,
        any_value(feed_generated_at) AS feed_generated_at,
        count(id) AS event_count,
        count(*) FILTER (WHERE change = 'new') AS new_event_count,
        count(*) FILTER (WHERE change = 'revised') AS revised_event_count
    FROM feed
    GROUP BY load_id
)
INSERT INTO earthquakes BY NAME
SELECT * EXCLUDE (feed_url, feed_generated_at)
FROM feed
WHERE change IS NOT NULL;
```

To read it, start at the final `INSERT` and follow the CTEs it depends on:

* The final `INSERT` loads the new and revised earthquakes from `feed`. [`BY NAME`](https://duckdb.org/docs/2.0/sql/statements/insert#insert-into--by-name) matches columns by name, so only the two columns that `earthquakes` lacks are excluded. Its row count is the number of earthquakes loaded.
* `feed` classifies each earthquake: `new` if it is unknown, `revised` if its `updated_at` is later than that of the latest known version *and* at least one collected column differs, and `NULL` otherwise. The USGS also revises properties that the macro doesn't read; such a revision would add a row that is identical to the previous one except for `updated_at`, so it is skipped. Older versions are ignored too, because the cached feed can occasionally serve a stale copy. The single row of a feed without earthquakes also gets `NULL`, because it has no `id`.
* `feed` uses `new_load`, which takes the next sequence value. It is a separate one-row CTE because `nextval` returns a new value for every row: inside `feed`, each earthquake would get its own load ID.
* `feed` also uses `latest_known`, which holds the latest staged version of each event. [`arg_max_null`](https://duckdb.org/docs/2.0/sql/functions/aggregates#arg_max_nullarg-val) with a [`COLUMNS`](https://duckdb.org/docs/2.0/sql/expressions/star#columns-expression) expression takes every collected column from the row with the highest `updated_at`, including `NULL` values; plain `arg_max` would skip them and take such a column from an older version.
* `log_written` writes the load log row with one aggregation over `feed`, using [`FILTER`](https://duckdb.org/docs/2.0/sql/query_syntax/filter) clauses for the counts per change. `count(id)` counts earthquakes rather than rows, so a feed without earthquakes gets an `event_count` of 0.

`new_load`, `feed` and `log_written` are [`MATERIALIZED`](https://duckdb.org/docs/2.0/sql/query_syntax/with#cte-materialization), so each runs exactly once: one load ID, one read of the feed, one log row.

Nothing refers to `log_written`. A regular CTE that nothing refers to is dead code and is never run, but DuckDB always runs a data-modifying CTE for its side effects ([#21634](https://github.com/duckdb/duckdb/pull/21634)). That's also why it needs no `RETURNING` clause.

The URL appears once, in the `usgs_feed` call. A client application can pass it in as a `$url` parameter of a [prepared statement](https://duckdb.org/docs/2.0/sql/query_syntax/prepared_statements).

### Parent Before Child

DuckDB runs data-modifying CTEs in the order they are defined, before the final `INSERT`, and later parts of the statement see their effects. The load log row therefore exists before the earthquakes are inserted, and the foreign key holds within a single statement: first the load is registered, then its data is loaded.

Swap the two writes, and the load fails on its first earthquake:

```text
Constraint Error:
Violates foreign key constraint because key "load_id: 1" does not exist in the referenced table
```

This order works because events are classified before anything is written: the load log row needs the counts, and `feed` has them before anything is inserted. The counts and the loaded rows also come from the same `change` column, so they always agree. And `earthquakes` is scanned only once.

### Loads That Find Nothing

A load that finds nothing new is still a load. `feed` always has at least one row, so such a load gets a log row too, also when the feed is already staged or empty. Comparing consecutive loads tells *why* a load found nothing:

```sql
SELECT
    load_id,
    event_count,
    new_event_count,
    revised_event_count,
    CASE
        WHEN new_event_count + revised_event_count > 0 THEN 'staged changes'
        WHEN feed_generated_at = lag(feed_generated_at) OVER (PARTITION BY feed_url ORDER BY load_id)
            THEN 'feed not regenerated'
        WHEN event_count = 0 THEN 'feed empty'
        ELSE 'no changes'
    END AS outcome
FROM load_log
ORDER BY load_id;
```

The first eight of 24 hourly loads of the live feed, starting on 30 December 2026 at 22:04 UTC:

| load_id | event_count | new_event_count | revised_event_count | outcome        |
|--------:|------------:|----------------:|--------------------:|----------------|
|       1 |          11 |              11 |                   0 | staged changes |
|       2 |          12 |               1 |                   0 | staged changes |
|       3 |          11 |               0 |                   0 | no changes     |
|       4 |          11 |               0 |                   0 | no changes     |
|       5 |          11 |               0 |                   0 | no changes     |
|       6 |          13 |               5 |                   0 | staged changes |
|       7 |          13 |               0 |                   0 | no changes     |
|       8 |          14 |               1 |                   0 | staged changes |

In these loads, most found nothing new. Load 6 ran eight hours after load 5 and found five new events.

Every distinct version is kept, so revisions are easy to inspect, including when each version was superseded:

```sql
SELECT
    id,
    load_id,
    updated_at,
    lead(updated_at) OVER (PARTITION BY id ORDER BY updated_at) AS superseded_at,
    magnitude
FROM earthquakes
WHERE id IN (FROM earthquakes SELECT id WHERE change = 'revised')
ORDER BY id, updated_at;
```

In all 24 loads, no revision changed a collected column, so this query returned no rows.

### All or Nothing

Because it's just one statement, all actions necessarily run in the same transaction: if any part fails, nothing is loaded and nothing is logged. A failed load leaves no log row. If it failed after taking its load ID, it also leaves a gap in the IDs; a feed that can't be read at all fails before that. To record failures, have the client log them in a separate transaction.

### Rejecting Bad Input

The `NOT NULL` constraint on `feed_generated_at` builds on this. `read_json` returns `NULL` for declared members that the document lacks, so a JSON response that isn't a feed, such as an error message, reads as a row of `NULL` values. Without the constraint, that load would be logged as an empty feed. With it, the load fails:

```text
Constraint Error:
NOT NULL constraint failed: load_log.feed_generated_at
```

This happens in practice: without `geojson := false`, the live feed reads as GeoJSON, and every column is `NULL`.

## Writing Files, Too

To also write each load's new versions to Parquet, first add a column for the file list to the load log:

```sql
ALTER TABLE load_log ADD COLUMN files VARCHAR[];
```

Then replace `log_written` in the load with these two CTEs. `files_written` writes the files, and `log_written` records them:

```sql
files_written AS MATERIALIZED (
    COPY (
        SELECT * EXCLUDE (feed_url, feed_generated_at)
        FROM feed
        WHERE change IS NOT NULL
    ) TO 'earthquakes_staging' (
        FORMAT parquet,
        PARTITION_BY (load_id),
        WRITE_PARTITION_COLUMNS true,
        APPEND,
        RETURN_FILES
    )
),
log_written AS MATERIALIZED (
    INSERT INTO load_log BY NAME
    SELECT
        load_id,
        any_value(feed_url) AS feed_url,
        any_value(feed_generated_at) AS feed_generated_at,
        count(id) AS event_count,
        count(*) FILTER (WHERE change = 'new') AS new_event_count,
        count(*) FILTER (WHERE change = 'revised') AS revised_event_count,
        any_value(files_written.Files) AS files
    FROM feed, files_written
    GROUP BY load_id
)
```

The Parquet files are a copy; `earthquakes` remains the record of known versions.

* [Partitioning](https://duckdb.org/docs/2.0/data/partitioning/partitioned_writes) by `load_id` gives each load its own `load_id=…` directory.
* `APPEND` lets later loads write into the existing directory, under unique file names. Without it, the second load fails with `Directory "earthquakes_staging" is not empty!`.
* `RETURN_FILES` makes `COPY` return one row with `Count` and `Files`, which `log_written` joins with `feed`.
* A load that finds nothing new writes no file and logs an empty `files` list.

For the first four loads:

| load_id | event_count | new_event_count | revised_event_count | files                                                                         |
|--------:|------------:|----------------:|--------------------:|-------------------------------------------------------------------------------|
|       1 |          11 |              11 |                   0 | [earthquakes_staging/load_id=1/6852d253-a5fe-446e-8909-0b5d9953a0e1.parquet] |
|       2 |          12 |               1 |                   0 | [earthquakes_staging/load_id=2/ba9a4bc3-19d0-4884-8801-410013276cb2.parquet] |
|       3 |          11 |               0 |                   0 | []                                                                            |
|       4 |          11 |               0 |                   0 | []                                                                            |

## Limitations

* **Only `COPY ... TO`.** `COPY ... FROM` [cannot be a CTE body](https://duckdb.org/docs/2.0/sql/statements/copy#copy--to) (`Parser Error: COPY FROM cannot be used as a CTE body`). Read data with a table function such as `read_json`, [`read_csv`](https://duckdb.org/docs/2.0/data/csv/overview) or [`read_parquet`](https://duckdb.org/docs/2.0/data/parquet/overview) instead. DDL statements are rejected too.
* **Top-level `WITH` only.** A data-modifying CTE cannot appear in a subquery, and `INSERT INTO t WITH ... SELECT` is rejected; write `WITH ... INSERT INTO t` (`Binder Error: WITH clause containing a data-modifying statement must be at the top level`).
* **Not recursive, not in views.** In a view, the modification would run on every query of the view.
* **No subqueries as table function arguments.** This is a general DuckDB restriction, not one of data-modifying CTEs, but it affects this pattern: a computed URL has to be prepared beforehand, in a [variable](https://duckdb.org/docs/2.0/sql/statements/set_variable) or a prepared statement parameter (`Binder Error: Table function cannot contain subqueries`).
* **One database per transaction.** DuckDB [writes to a single attached database per transaction](https://duckdb.org/docs/2.0/sql/statements/attach#transactional-semantics), so the load log and the staged tables share a database. Files written with `COPY ... TO` don't count.
* **Files and sequences are not transactional.** A failed load rolls back the tables, but its files and its sequence value remain. A per-load directory without a matching load log row is such a leftover.

A note on portability: DuckDB lets several CTEs modify the same table, each seeing the effects of the earlier ones ([#21997](https://github.com/duckdb/duckdb/pull/21997)). In PostgreSQL, all parts of a statement see the table as it was before the statement. The load in this post writes each table once, so this difference doesn't affect it.

## Conclusion

Data-modifying CTEs turn a multi-step staging routine into one statement: it reads the feed once, classifies, loads and logs. Tables are all or nothing; files, sequence values and failure records need separate handling.

For details, see [Data-Modifying CTEs](https://duckdb.org/docs/2.0/sql/query_syntax/with#data-modifying-ctes). Earthquake data: [U.S. Geological Survey](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php).
