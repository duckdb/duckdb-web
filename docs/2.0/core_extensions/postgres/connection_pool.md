---
layout: docu
redirect_from:
- /docs/stable/core_extensions/postgres/connection_pool
- /docs/current/core_extensions/postgres/connection_pool
- /docs/lts/core_extensions/postgres/connection_pool
- /docs/preview/core_extensions/postgres/connection_pool
title: PostgreSQL Extension Connection Pool
---

PostgreSQL server spawns a backend process for every incoming client connection. This model leads to the two following points with the `postgres` extension that can cause performance problems:

 - opening a new connection is relatively expensive
 - the number of the connections opened at the same time should not be too high

To deal with these points the extensions uses an in-memory connection pool. With it a limited number of connections are kept open (and idle) after use and can be reused for subsequent queries.

## Parallel Scans

Due to DuckDB's multithreaded query processing, `postgres` extension can open multiple connections
even for queries that performs a scan for a single PostgreSQL table. The number of parallel queries running for a single table scan can be as high as the number of worker threads of the current DB instance (`threads` global configuration option).

When the `threads` parameter is set too high (that may be necessary for local processing of other queries on DuckDB side) this can lead to attempts to open an excessive number of PostgreSQL connections. To prevent this, these parallel queries (for the same table scan) are additionally limited by the maximum number of allowed connection in the connection pool (no more than 32 by default).

Even when the connection pool is configured to allow opening additional connections when all connection slots are taken (`force` acquire mode), the additional parallel queries always use the `try` mode. If connection for them is not available (the maximum number of connection in the pool is exceeded) - then that worker thread does not participate further in the processing of this table scan, that proceeds with the worker threads that were able to acquire a connection from the pool.

See the description of the [`postgres_configure_pool`]({% link docs/2.0/core_extensions/postgres/functions.md %}#postgres_configure_pool) function for details.

## Connection Proxies

Connection pool can be the most effective when DuckDB connects directly to a PostgreSQL server and a new backend process is started for every new connection. When an intermediate transparent proxy is used between DuckDB and PostgreSQL (for example, [PgBouncer](https://www.pgbouncer.org/)) then opening a new connections only causes a new networking socket to be opened, not a full backend process.

Thus in deployment environments with connection proxies it may be better to set the idle timeout to a lower value (using the [`pg_pool_idle_timeout_millis`]({% link docs/2.0/core_extensions/postgres/settings.md %}#pg_pool_idle_timeout_millis) setting or [`postgres_configure_pool`]({% link docs/2.0/core_extensions/postgres/functions.md %}#postgres_configure_pool) function) or to disable the pooling completely (by setting [`pg_pool_max_connections`]({% link docs/2.0/core_extensions/postgres/settings.md %}#pg_pool_max_connections) to `0`).

## Reaper Thread

The `postgres` extension supports running a background thread (so called “reaper thread”) that periodically scans idle connections in the pool and closes the ones of them that exceed `idle_timeout_millis` or `max_lifetime_millis` values.

Separate thread is run for each connections pool, it can be enabled/disabled using the [`pg_pool_enable_reaper_thread`]({% link docs/2.0/core_extensions/postgres/settings.md %}#pg_pool_enable_reaper_thread) setting.

When the reaper thread is not running, `idle_timeout_millis` or `max_lifetime_millis` values of the connections still can be checked, but they are only checked when a connection is taken from the pool or returned to the pool.

## Thread-Local Cache

Idle connection in a pool are available for any caller thread, be it a DuckDB internal worker thread or a new client thread. In some cases it may be beneficial to ensure, that subsequent queries from the same thread are run on the same connection as the first query.
To support this the [`pg_pool_enable_thread_local_cache`]({% link docs/2.0/core_extensions/postgres/settings.md %}#pg_pool_enable_thread_local_cache) setting can be used - it makes an idle connection to be returned to a thread-local (and thread-private) cache instead of the main cache shared between all threads.

> Warning
> Thread-local connection are not checked and not cleaned up by the reaper thread. Thread-local cache should be used with caution as cached connections, while not available to other threads, are still take the place in the pool, so can cause a “pool startvation”.

## Configuration Options

The settings that configure the connection pool are described in [Connection Pool]({% link docs/2.0/core_extensions/postgres/settings.md %}#connection-pool) on the Settings page.
