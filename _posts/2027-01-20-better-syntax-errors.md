---
layout: post
title: "Better Syntax Errors in DuckDB 2.1"
authors:
  - Geertjan Wielenga
thumb: "/images/blog/thumbs/better-syntax-errors.svg"
image: "/images/blog/thumbs/better-syntax-errors.png"
excerpt: "Syntax errors in the upcoming DuckDB 2.1 tell you what is wrong with your query, and often how to fix it. In this post, we go through the new errors, look at when DuckDB suggests a fix, and explain how we test the suggestions."
tag: deep-dive
---

If you make a syntax error in DuckDB 2.0, the error message shows where the parser stopped, but you have to work out yourself what went wrong. Here is an example with `ORDER BY` and `GROUP BY` the wrong way around:

```sql
SELECT item, sum(amount) AS total
FROM sales
ORDER BY total
GROUP BY item;
```

```console
Parser Error: syntax error at or near "GROUP"

LINE 4: GROUP BY item;
        ^^^^^
```

In the upcoming DuckDB 2.1, the error is specific about the problem:

```console
Parser Error: syntax error at or near "GROUP"
GROUP BY must come before ORDER BY

LINE 4: GROUP BY item;
        ^^^^^
```

The corrected query is included in the error as well, so your editor or coding agent can pick it up.

In this post, we go through the new errors, look at when DuckDB suggests a fix (and when it doesn't), and explain how we test the suggestions.

> We used a [preview build]({% link install/preview.md %}) of DuckDB 2.1 for the examples in this post, so the exact wording may still change before the release.

## What the New Errors Look Like

DuckDB 2.0 switched from the PostgreSQL-derived parser to [our own PEG parser]({% post_url 2026-08-20-duckdb-20-peg-parser %}). When a statement fails to parse, we can go back to the grammar and try a few things. Would another keyword fit here? Does the statement parse if we move this clause?

Here are a few more mistakes. In DuckDB 2.0, all of them give you just `syntax error at or near ...`:

| Mistake | What DuckDB 2.1 adds |
| --- | --- |
| `SELECT a FROM t ORDR BY a;` | `Did you mean "ORDER"?` |
| `SELECT a FROM t GROUPBY a;` | `Did you mean "GROUP BY"?` |
| `SELECT a FROM t LIMIT 5, 10;` | `LIMIT offset, count is not supported: the offset follows the count, after OFFSET, write LIMIT 10 OFFSET 5` |
| `SELECT a FROM t WHERE b IS NULL NOT;` | `in a test for NULL the negation comes before NULL, write NOT NULL` |
| `SELECT * FROM t1 OUTER JOIN t2 ON t1.a = t2.a;` | `OUTER JOIN needs a side: LEFT JOIN, RIGHT JOIN or FULL JOIN` |

The error also points at the right place more often. In the first example, DuckDB 2.0 complains about `BY`, because it takes `ORDR` to be an alias for `t`. DuckDB 2.1 points at `ORDR` itself.

If you run a statement that isn't finished, DuckDB tells you which bracket is still open:

```sql
SELECT a FROM t WHERE b IN (SELECT a FROM t WHERE
```

```console
Parser Error: syntax error at end of input
The statement is incomplete. Expected an expression. The "(" at line 1, column 28 is not closed

LINE 1: SELECT a FROM t WHERE b IN (SELECT a FROM t WHERE
                                                    ^^^^^
```

## When DuckDB Suggests a Fix

We only want to suggest a fix if we're fairly sure that it's the right one. DuckDB therefore looks for repairs that make the statement parse, and only suggests a corrected statement if there is a single plausible one. Otherwise, you just get a description of the problem.

Take this query, where something is missing between the two numbers:

```sql
SELECT 1 2;
```

```console
Parser Error: syntax error at or near "2"
Missing ","

LINE 1: SELECT 1 2;
                 ^
```

You may have forgotten a comma, but it could also be a `+` or another operator. DuckDB mentions the comma, but doesn't suggest a corrected statement.

Misspelled keywords work the same way. If you write `NULLS FAST`, you may have meant `NULLS FIRST` or `NULLS LAST`, so DuckDB lists both:

```console
"FAST" is not a keyword here; "LAST" and "FIRST" are spelled alike
```

Another common mistake is using a keyword as a column name. For `SELECT order FROM t;`, DuckDB 2.0 complains about `FROM`. DuckDB 2.1 points at `order` and shows how to quote it:

```console
Parser Error: syntax error at or near "order"
ORDER is a keyword (expected after it: "BY"); if it is meant as a name here, quote it: "order"

LINE 1: SELECT order FROM t;
               ^^^^^
```

The parser doesn't know whether `t` has a column called `order`, so DuckDB leaves it to you to decide whether to add the quotes.

## Recovery Rules

For some mistakes, the grammar alone is not enough. If you're used to writing `MINUS`, for example, DuckDB has to know that you're looking for [`EXCEPT`]({% link docs/2.0/sql/query_syntax/setops.md %}). We wrote **recovery rules** for these cases.

A recovery rule is a pattern for a common mistake, together with the message to show. The patterns are written in the same PEG notation as the grammar itself. Here is the rule for `LIMIT 5, 10` (we added line breaks to make it easier to read):

```text
# fires: SELECT * FROM t LIMIT 5, 10
# valid: SELECT * FROM t LIMIT 10 OFFSET 5
LimitOffsetComma <- 'LIMIT' @ offset:NumberLiteral ',' count:NumberLiteral
    => "LIMIT offset, count is not supported: the offset follows the count, after OFFSET"
    ->* "LIMIT {count} OFFSET {offset}"
```

The `@` marks where the error should point, `=>` introduces the message, and `->*` gives the replacement text. The two comments are tests: the first statement must trigger the rule, and the second must parse.

We currently have 146 recovery rules. Only 29 of them suggest a replacement, and the others just explain the mistake. If you write `OUTER JOIN`, for example, we can't tell whether you want a left, right, or full join.

### Keeping the Rules Up to Date

We keep adding syntax to DuckDB, so a rule may end up complaining about something that has become valid. We have two checks to catch this:

* Every rule keeps a fingerprint of the grammar rules it uses. If one of them changes, the build fails and lists the recovery rules that we have to look at again.
* The tests run the rules against valid SQL to make sure that they don't match anything they shouldn't. We use the TPC-H and TPC-DS queries, DuckDB's own test files, and random statements generated from the grammar.

Queries that parse are not affected by any of this. DuckDB only loads the recovery rules the first time a statement fails to parse.

## Testing the Suggestions

In an early version of the [pull request](https://github.com/duckdb/duckdb/pull/29658), DuckDB also suggested a fix for SQL Server's `TOP` clause: it removed `TOP 1` and added `LIMIT 1` to the end of the statement. That works for simple queries, but not for nested ones like this:

```sql
SELECT count(*) FROM (SELECT TOP 1 * FROM range(10)) AS q;
```

DuckDB suggested the following query:

```sql
SELECT count(*) FROM (SELECT * FROM range(10)) AS q LIMIT 1;
```

This runs without an error, but the `LIMIT` is in the wrong place. It applies to the outer query, so you get 10 instead of 1. Our review bot spotted this. It also found that the `LIMIT` could end up inside a comment at the end of the query.

The final version no longer suggests a query for `TOP`. You only get an explanation:

```console
TOP is not supported: LIMIT at the end of the query limits the number of rows; a branch of a set operation such as UNION needs parentheses around it to have a LIMIT of its own
```

We also added tests that run both the suggested query and the query the user meant to write, and check that they return the same result. The tests repeat this with extra comments and with the query inside a subquery, a CTE, or a `UNION`.

By the way, the pull request itself was written with an AI coding agent.

## Suggestions for Tools and Agents

If you're building a tool on top of DuckDB, you don't have to search the error message for the corrected query. Turn on the [`errors_as_json` option]({% link docs/2.0/configuration/overview.md %}) to get the error as JSON:

```sql
SET errors_as_json = true;
```

For the query at the start of this post, you get the following (formatted for readability):

```json
{
    "exception_type": "Parser",
    "exception_message": "syntax error at or near \"GROUP\"\nGROUP BY must come before ORDER BY",
    "suggestion_verified": "parse",
    "failing_statement_offset": "0",
    "location": "[60,5]",
    "position": "60",
    "failing_statement_length": "73",
    "suggested_statements": "[\"SELECT item, sum(amount) AS total\\nFROM sales\\nGROUP BY item ORDER BY total\"]",
    "error_subtype": "SYNTAX_ERROR"
}
```

These are the fields to look at:

* `suggested_statements` contains the corrected statement, as a JSON array encoded in a string. The field is missing if DuckDB has no suggestion.
* `failing_statement_offset` and `failing_statement_length` tell you which part of the query text to replace. Both are in bytes.
* `suggestion_suppressed` tells you why DuckDB found a fix but did not suggest it, e.g., `the repair may not be what was meant`.

Be careful if you send several statements at once, as the ones before the syntax error may already have run. Continue from the corrected statement and don't run the whole script again.

If your agent uses the CLI, there is nothing to set up, as [agent mode]({% post_url 2026-10-09-agent-mode %}) already turns this option on.

## Limitations

DuckDB checks that the suggested statement parses, but it doesn't check whether the tables and columns exist.

The suggestion may also not do what you wanted. In this query, the `WHERE` clause comes after the `LIMIT`:

```sql
SELECT a FROM t LIMIT 3 WHERE a > 1;
```

DuckDB suggests `SELECT a FROM t WHERE a > 1 LIMIT 3`, which filters the rows first and then returns three of them. If you wanted to pick three rows first and filter those, you need a subquery.

## Trying It Out

DuckDB 2.1 is planned for the first half of 2027 (see the [release calendar]({% link release_calendar.md %})). If you don't want to wait, you can install a preview build, e.g., for Python:

```batch
pip install --upgrade --pre duckdb
```

## Conclusion

With DuckDB 2.1, you should spend less time staring at syntax errors. DuckDB explains more of them, and if it's clear what you meant, you get the corrected query as well.

We'd like to hear about errors that are confusing and suggestions that are wrong. Please [open an issue](https://github.com/duckdb/duckdb/issues) and include the statement.

## Further Reading

* [Syntax errors: repairs suggested only where unambiguous, recovery rules checked against the grammar](https://github.com/duckdb/duckdb/pull/29658) (pull request #29658)
* [Recovery rules in the parser's README](https://github.com/duckdb/duckdb/blob/main/src/parser/peg/README.md#recovery-rules)
* [“DuckDB v2.0: Your Database Deserves a Better Parser”]({% post_url 2026-08-20-duckdb-20-peg-parser %})
