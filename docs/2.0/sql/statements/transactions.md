---
layout: docu
redirect_from:
- /docs/sql/statements/transactions
- /docs/stable/sql/statements/transactions
- /docs/current/sql/statements/transactions
- /docs/lts/sql/statements/transactions
- /docs/preview/sql/statements/transactions
title: Transaction Management
---

DuckDB supports [ACID database transactions](https://en.wikipedia.org/wiki/Database_transaction).
Transactions provide isolation, i.e., changes made by a transaction are not visible from concurrent transactions until it is committed.
A transaction can also be aborted, which discards any changes it made so far.

## Statements

DuckDB provides the following statements for transaction management.

### Starting a Transaction

To start a transaction, run:

```sql
BEGIN TRANSACTION;
```

### Sharing a Transaction

> This feature is available in DuckDB 2.1 development builds.

Two connections to the same DuckDB instance can share a transaction. On the first connection, start a transaction and call `share_transaction()` to obtain its identifier:

```sql
CREATE TABLE measurements (value INTEGER);
BEGIN TRANSACTION;
INSERT INTO measurements VALUES (42);
SELECT share_transaction();
```

On the second connection, use the returned identifier to join the transaction. The connection must be outside a transaction when it joins. It can then read and modify the first connection’s uncommitted changes:

```sql
JOIN TRANSACTION '⟨transaction_identifier⟩';
SELECT value FROM measurements; -- 42
INSERT INTO measurements VALUES (43);
COMMIT;
```

The first connection can see both rows. Commit there to persist the changes:

```sql
SELECT value FROM measurements ORDER BY value; -- 42, 43
COMMIT;
```

The last participant to leave ends the transaction. All participants must commit for the changes to persist. If any participant rolls back or disconnects, the shared transaction rolls back and a final `COMMIT` reports an error.

### Committing a Transaction

You can commit a transaction to make it visible to other transactions and to write it to persistent storage (if using DuckDB in persistent mode).
To commit a transaction, run:

```sql
COMMIT;
```

If you are not in an active transaction, the `COMMIT` statement will fail.

### Rolling Back a Transaction

You can abort a transaction.
This operation, also known as rolling back, will discard any changes the transaction made to the database.
To abort a transaction, run:

```sql
ROLLBACK;
```

You can also use the abort command, which has an identical behavior:

```sql
ABORT;
```

If you are not in an active transaction, the `ROLLBACK` and `ABORT` statements will fail.

## Multi-Statement Transactions

When multiple SQL statements are submitted together (e.g., separated by semicolons), they are executed one after another in auto-commit mode: each statement that succeeds is committed immediately, and execution stops at the first statement that fails. Statements that ran before the failing one are *not* rolled back. To make a batch atomic, wrap it in an explicit transaction using `BEGIN TRANSACTION` and `COMMIT`.

## Isolation Level

DuckDB's concurrency model guarantees snapshot isolation. Transactions that violate this isolation level are aborted.

Using [PostgreSQL's transaction isolation levels](https://www.postgresql.org/docs/current/transaction-iso.html), DuckDB guarantees *repeatable reads*.

## Example

We illustrate the use of transactions through a simple example.

```sql
CREATE TABLE person (name VARCHAR, age BIGINT);

BEGIN TRANSACTION;
INSERT INTO person VALUES ('Ada', 52);
COMMIT;

BEGIN TRANSACTION;
DELETE FROM person WHERE name = 'Ada';
INSERT INTO person VALUES ('Bruce', 39);
ROLLBACK;

SELECT * FROM person;
```

The first transaction (inserting “Ada”) was committed but the second (deleting “Ada” and inserting “Bruce”) was aborted.
Therefore, the resulting table will only contain `<'Ada', 52>`.
