---
layout: post
title: "How DuckDB Learned Arabic, Czech, and Gen Z Slang"
authors:
  - Daniël ten Wolde
  - Geertjan Wielenga
thumb: "/images/blog/thumbs/building-sql-dialects.svg"
image: "/images/blog/thumbs/building-sql-dialects.png"
excerpt: "DuckDB 2.0 lets extensions add their own SQL dialect. Two of us at DuckLabs tried it out, and you can now write queries in Arabic, Czech, Shakespeare's English, and Gen Z slang. In this post, we show how these dialects work and what we ran into while building them."
tag: deep-dive
---

For April Fools' Day last year, Daniël created [EendDB]({% post_url 2026-04-01-duckdb-now-speaks-dutch %}), an extension that lets you write DuckDB queries in Dutch.

Then DuckDB 2.0 came out, which has a [new feature for adding your own SQL dialect](https://github.com/duckdb/duckdb/pull/25508). We wanted to see what we could do with it. It got a bit out of hand, and there are now four more extensions.

Geertjan pointed his AI at EendDB, which was written for DuckDB 1.5. He asked it to write dialects for Arabic, Czech, and Shakespeare's English, inspired by EendDB but using the latest APIs. The AI found the new dialect feature in DuckDB 2.0 and used that.

These are the results:

* [BattaDB](https://github.com/geertjanw/BattaDB) for Arabic (*batta* is Arabic for duck)
* [KachnaDB](https://github.com/geertjanw/KachnaDB) for Czech (*kachna* is Czech for duck)
* [ToBeDB](https://github.com/geertjanw/ToBeDB) for Shakespeare's English

And Daniël made [genzql](https://github.com/Dtenwolde/genzql), for Gen Z slang.

Here are a few ducks:

```sql
CREATE TABLE ducks (id INTEGER, name VARCHAR, weight DECIMAL(5, 2));
INSERT INTO ducks VALUES
    (1, 'Donald', 1.2),
    (2, 'Daffy', 1.5),
    (3, 'Daisy', 1.8),
    (4, 'Scrooge', NULL);
```

To list the ones that weigh more than 1.3 kilograms in Czech, you write:

```sql
SET current_dialect = 'czech';

VYBER name, weight Z ducks KDE weight > 1.3 SEŘAĎ PODLE weight SESTUPNĚ;
```

In Shakespeare's English:

```sql
SET current_dialect = 'shakespearean';

PRITHEE SHOW name, weight FROM OUT ducks WHEREIN weight DOTH EXCEED 1.3 RANKED BY weight THE MIGHTIEST FIRST;
```

And in Gen Z slang:

```sql
SET current_dialect = 'genzql';

slay name, weight outta ducks lowkey weight mogs 1.3 tier list weight fell off;
```

> The colors in these examples are not quite right, because the syntax highlighter of this website only knows the English keywords. The [section on syntax highlighting](#syntax-highlighting) shows what the queries look like in a shell that knows the dialect.

All three return the same result:

```text
┌─────────┬──────────────┐
│  name   │    weight    │
│ varchar │ decimal(5,2) │
├─────────┼──────────────┤
│ Daisy   │         1.80 │
│ Daffy   │         1.50 │
└─────────┴──────────────┘
```

We did this for fun, but you can use the same feature for more serious work, such as accepting the syntax of another database system. In this post, we show how our extensions work, so that you can build a dialect of your own.

## The Hard Way: Bringing Your Own Parser

When Daniël wrote EendDB, DuckDB 1.5 had an [experimental PEG parser]({% post_url 2026-03-09-announcing-duckdb-150 %}#peg-parser), but extensions couldn't change its grammar. What they could do was replace the parser completely, using a hook called `parser_override`. DuckDB passes the text of the query to the extension and gets parsed statements back.

So that's what EendDB does. It has its own copy of the PEG parser, with a grammar in which all the keywords are Dutch:

```text
SelectClause <- 'SELECTEER' DistinctClause? TargetList
DeleteStatement <- WithClause? 'VERWIJDEREN' 'VAN' TargetOptAlias DeleteUsingClause? WhereClause? ReturningClause?
```

This works well, and it is easy to follow, because the grammar files show you exactly which Dutch is allowed.

The downside is the size: EendDB has almost 16,000 lines of C++, and most of that is parser code copied from DuckDB. If DuckDB gets new syntax or a bug is fixed in the parser, EendDB doesn't get it until somebody copies the code again.

The extension is [available for DuckDB 1.5]({% link community_extensions/extensions/eenddb.md %}), but not for 2.0 yet.

## Dialects in DuckDB 2.0

In DuckDB 2.0, the [PEG parser]({% link docs/2.0/sql/peg_parser.md %}) became the default, and extensions can now change it. There are two ways to do this:

* A **grammar extension** ([#24919](https://github.com/duckdb/duckdb/pull/24919)) adds syntax to DuckDB's SQL. You can activate several of them at once. There's an [example at the end of this post](#writing-a-grammar-extension).
* A **dialect** ([#25508](https://github.com/duckdb/duckdb/pull/25508)) can change everything about how a query is read, including how the text is split into words. Only one dialect is active at a time.

The four new extensions are all dialects. An extension registers a dialect when it's loaded, and you select it with the [`current_dialect` setting]({% link docs/2.0/configuration/overview.md %}#current_dialect). The `duckdb_dialects()` function lists what you have. If you load all four extensions and go back to regular SQL, you get:

```sql
RESET current_dialect;
FROM duckdb_dialects();
```

```text
┌───────────────┐
│ dialect_name  │
│    varchar    │
├───────────────┤
│ arabic        │
│ shakespearean │
│ czech         │
│ genzql        │
│ genzql_unc    │
└───────────────┘
```

(We'll come back to `genzql_unc` later.)

To write a dialect, you create a subclass of [`DialectExtension`](https://github.com/duckdb/duckdb/blob/v2.0.1/src/include/duckdb/parser/peg/dialect_extension.hpp). It has four methods, and you only override the ones you need:

```cpp
virtual void ApplyGrammarChanges(GrammarChangesInput &input);
virtual unique_ptr<Tokenizer> CreateTokenizer(CreateTokenizerInput &input);
virtual unique_ptr<PEGKeywordHelper> CreateKeywordHelper(CreateKeywordHelperInput &input);
virtual unique_ptr<MatcherFactory> CreateMatcherFactory(CreateMatcherFactoryInput &input);
```

The methods correspond to the parts of the parser:

* The *tokenizer* splits the text of the query into tokens.
* The *keyword helper* knows which words are keywords.
* The *grammar* describes what a valid query looks like.
* The *matchers* compare the tokens with the grammar.

DuckDB calls these methods the first time you use the dialect and keeps the result. Building a grammar takes time, so you don't want to do it for each query (see issue [#25783](https://github.com/duckdb/duckdb/issues/25783) for a case where this went wrong).

DuckDB uses this mechanism itself, too. If you `CONNECT` to a remote database, a built-in “passthrough” dialect accepts any statement and hands it over as it is ([#25990](https://github.com/duckdb/duckdb/pull/25990)).

You don't have to touch anything that comes after parsing. For example, `EXPLAIN` gives you an ordinary query plan for a Czech query:

```sql
EXPLAIN VYBER name Z ducks KDE weight > 1.3;
```

```text
╭─ Seq Scan ───────────────╮
│ Table: memory.main.ducks │
│ Type: Sequential Scan    │
│ Projections: name        │
│ Filters: weight > 1.30   │
│ ~1 row                   │
╰──────────────────────────╯
```

This is also why the new extensions are so much smaller:

| Extension | Language | How it works | Lines of C++ |
| --- | --- | --- | ---: |
| EendDB | Dutch | Own parser | 15,800 |
| BattaDB | Arabic | Translates words | 640 |
| ToBeDB | Shakespeare's English | Translates phrases | 420 |
| KachnaDB | Czech | Translates phrases, looks at the words around them | 710 |
| genzql | Gen Z slang | Changes the grammar | 1,750 |

(We rounded the numbers and left out generated files. For genzql, they include the list of slang and a few functions, such as one that translates regular SQL to slang.)

## BattaDB: Translating Words

The simplest way to add a language is to translate the keywords and leave the grammar alone. BattaDB does this in the tokenizer. This is a query on an Arabic version of the `ducks` table:

```sql
اختر اسم، وزن
من بط
حيث وزن > ١٫٣
رتّب حسب وزن تنازلي;
```

The tokenizer looks up each word in a list of translations and replaces it with the English keyword. It also replaces Arabic digits and punctuation:

| In the query | What the grammar sees |
| --- | --- |
| `اختر` | `SELECT` |
| `اسم` | `NAME` |
| `،` | `,` |
| `حيث` | `WHERE` |
| `وزن` | `وزن` |
| `١٫٣` | `1.3` |
| `تنازلي` | `DESC` |

After this step, DuckDB's own grammar can parse the query. There were a few things Geertjan had to take care of, though.

### Error Messages

If you replace words in the text of the query, the errors point at the wrong place. BattaDB therefore only replaces the text of the token, and keeps its position in the original query:

```console
Binder Error: Referenced column "لون" not found in FROM clause!
Candidate bindings: "وزن", "رقم"

LINE 1: اختر لون من بط;
             ^^^
```

### Names

The word `اسم` means “name”, and `NAME` is one of DuckDB's keywords. It's also a common name for a column, and nobody wants their column to be renamed to `NAME`.

The tokenizer can't tell the difference, because it doesn't know the grammar. The matchers do. When they find a translated keyword where the grammar expects a name, they put back the word that you typed.

This doesn't work for [reserved keywords]({% link docs/2.0/sql/dialect/keywords_and_identifiers.md %}) such as `FROM`. To use the translation of one of those as a name, put it in double quotes.

### Word Order

In Arabic, the noun comes first. You write `اربط يسار` (“join left”) for `LEFT JOIN` and `مفتاح أساسي` (“key primary”) for `PRIMARY KEY`. The tokenizer swaps these words, so that the grammar finds them in the order it expects.

### Casts

There is one place where BattaDB does change the grammar. The Arabic word for `AS` sounds odd in a cast, so it accepts `TO` as well:

```cpp
input.parsed_grammar.ReplaceRule("CastArguments <- Expression ('AS' / 'TO') Type", std::move(transform_process));
```

## ToBeDB: Translating Phrases

Shakespeare didn't limit himself to one word per keyword, so in ToBeDB, a phrase can stand for a keyword, for several keywords, or for something else altogether:

| Phrase | What the grammar sees |
| --- | --- |
| `THE MIGHTIEST FIRST` | `DESC` |
| `LET THERE BE A TABLE NAMED` | `CREATE TABLE` |
| `FALLETH SHORT OF` | `<` |
| `A SCORE` | `20` |
| `A FORTNIGHT` | `INTERVAL 14 DAYS` |
| `EXEUNT` | `;` |
| `FORSOOTH` | *(a comment)* |

The tokenizer starts at each word and looks for the longest phrase it knows. This is why `FALLETH SHORT OF` is read as `<`, even though `OF` is a keyword on its own. Words like `FORSOOTH` are turned into comments, so you can put them anywhere:

```sql
FORSOOTH PRITHEE SHOW DATE '1599-09-21' PLUS A FORTNIGHT HIGHT later;
```

```text
┌─────────────────────┐
│        later        │
│      timestamp      │
├─────────────────────┤
│ 1599-10-05 00:00:00 │
└─────────────────────┘
```

And yes, `TO BE` is `EXISTS`, and `NOT TO BE` is `NOT EXISTS`.

Here is a longer example in the ToBeDB shell, based on *Julius Caesar*:

![The ToBeDB shell with a table of three conspirators and the number of daggers each of them has. The first query shows what Caesar says to each of them, the second one adds up the daggers to 23 wounds, and the last one shows that there are still three conspirators after a rollback.]({% link images/blog/building-sql-dialects/tobedb-julius-caesar.png %})

This is what happens:

* `LET THERE BE A TABLE NAMED` creates the table, and `ADMIT UNTO` inserts the conspirators. Cassius brings `A DOZEN` daggers, which is stored as the number 12. `AYE` and `NAY` are `TRUE` and `FALSE`.
* `CONSIDER PERCHANCE ... FINIS` is a `CASE` expression. It looks up what Caesar says to each of them. Only Brutus is a friend, so only he gets “Et tu?”.
* `THE SUM OF` adds up the daggers, and `TO BE` checks whether there was a friend among them. The total is 23, the number of times Caesar is said to have been stabbed.
* `THE CURTAIN RISES` begins a transaction, and `BANISH` deletes Brutus. `IT WAS BUT A DREAM` rolls it back, so there are still three conspirators at the end.

The words in gray, such as `HARK` and `IF IT PLEASE THEE`, are the ones that are turned into comments. The statements end with `EXEUNT` instead of a semicolon.

## KachnaDB: Looking at the Words Around It

Czech turned out to be harder than Arabic, because some of its most common words are very short. `A` is `AND`, `S` is `WITH`, `V` is `IN`, and `Z` is `FROM`. These are also the names that people like to use for table aliases:

```sql
VYBER a.id Z ducks a KDE a.id > 1 A a.id < 3;
```

The same letter is used as an alias here (`a`) and as `AND` (`A`). You can't tell them apart by looking at the case, because SQL keywords are not case-sensitive. KachnaDB looks at what comes next instead:

* If there's a dot after the `a`, it's a name.
* If the next word is `KDE` (`WHERE`), it's also a name, because `AND` can't be followed by `WHERE`.

Other words have more than one translation. `NA` is `ON` in a join, but it is `TO` if you rename a column:

```sql
ZMĚŇ TABULKU ducks PŘEJMENUJ SLOUPEC name NA jméno;
```

These rules don't always get it right, but if they don't, you can put double quotes around the name.

## genzql: Changing the Grammar

Geertjan's three extensions translate the query before it gets to the grammar. Daniël did it the other way around in genzql: most of the words stay as they are, and the grammar learns to understand them.

This is DuckDB's rule for the `WHERE` clause:

```text
WhereClause <- 'WHERE' Expression
```

When you select the dialect, genzql goes through DuckDB's grammar and replaces the keywords in each rule with a reference to a new rule, which contains the slang. The result looks like this (we've changed the name of the new rule to make it easier to read):

```text
WhereClause <- SlangWhere Expression
SlangWhere <- 'lowkey' / 'WHERE'
```

As the grammar knows where it is in the query, the same slang can have several meanings:

* `glow up` is `UPDATE` at the start of a statement, and `ASC` in an `ORDER BY`.
* `built different` is `DISTINCT` in a query, and `UNIQUE` in a table definition.

You don't need the kind of guesswork that KachnaDB does.

You may have noticed that `WHERE` is still in there. That's because genzql wants to know when you use it:

```sql
SELECT name FROM ducks;
```

```console
Parser Error: ok boomer. "SELECT" is cheugy, it's "slay" now

LINE 1: SELECT name FROM ducks;
        ^^^^^^
```

If the grammar didn't accept `SELECT` at all, you'd only get a regular syntax error. Instead, genzql lets the query through, checks which keywords you used, and then raises its own error.

If you can't live without regular SQL, use the `genzql_unc` dialect, which accepts both. BattaDB, ToBeDB, and KachnaDB always accept the English keywords as well.

genzql also has its own tokenizer, for the parts that the grammar never gets to see: emojis, comments that start with `fr fr`, and words like `situationship` (`LEFT JOIN`), which it splits into `situation` and `ship`.

## Syntax Highlighting

Of course, a query language also needs syntax highlighting. This is what Czech looks like in the KachnaDB shell:

![The KachnaDB shell with a CREATE TABLE statement, an INSERT statement, and a query in Czech. The Czech keywords are blue, the numbers are purple, and the strings are green.]({% link images/blog/building-sql-dialects/kachnadb-syntax-highlighting.png %})

You don't get this by just loading the extension. The [DuckDB shell]({% link docs/2.0/clients/cli/syntax_highlighting.md %}) highlights queries using DuckDB's own list of keywords, which are all in English. In a regular shell, the Czech keywords don't get a color.

BattaDB, ToBeDB, and KachnaDB solve this with a [small patch](https://github.com/geertjanw/KachnaDB/blob/main/patches/shell.patch) for the shell, which is applied when you build the extension. With the patch, the shell uses the tokenizer of the active dialect:

```cpp
grammar->GetTokenizer().TokenizeInput(behavior);
```

That tokenizer already knows that `VYBER` is a keyword. It also keeps the position of each word in the original query, so the shell knows which part to color. If you switch to another dialect, the colors change with it.

There are a few details:

* `DATUM` isn't blue in the screenshot, because `DATE` isn't a keyword in DuckDB. It's the name of a type.
* In ToBeDB, a phrase such as `DOTH EXCEED` stands for an operator. The patch colors it like a keyword anyway, because it consists of words.
* BattaDB's patch does a bit more, because Arabic is written from right to left. It adds invisible marks to the output, so that the terminal shows queries and result tables in the right order.

As the patch isn't part of DuckDB, you only get the colors in the shells that come with these extensions.

## Which One Should You Use?

If you want to build a dialect yourself, here's what we'd recommend:

* If you only want to add a few pieces of syntax to DuckDB's SQL, you don't need a dialect. [Write a grammar extension](#writing-a-grammar-extension) instead. Several grammar extensions can be active at the same time, so people can use yours together with somebody else's. With dialects, they'd have to choose one.
* If your dialect uses other words for the same syntax, translate them in the tokenizer. You need very little code, and you can keep the translations in a separate file, so that people can help with them without knowing C++.
* If the meaning of a word depends on where it is in the query, change the grammar. It takes more work, but you don't have to guess.

In all cases, keep the position of the tokens in the original query, or your users will get confusing errors.

### Writing a Grammar Extension

A grammar extension works in much the same way as a dialect, but you only describe what you want to add. You create a subclass of [`GrammarExtension`](https://github.com/duckdb/duckdb/blob/v2.0.1/src/include/duckdb/parser/grammar_extension.hpp) and return a list of changes to the grammar.

DuckDB's repository has a [complete example](https://github.com/duckdb/duckdb/blob/v2.0.1/test/extension/loadable_grammar_extension_demo.cpp), which adds [pipe syntax](https://docs.cloud.google.com/bigquery/docs/reference/standard-sql/pipe-syntax). These are some of its changes:

```cpp
changes.push_back(GrammarChange::AddRule("PipeSelectAtom <- PipeSource PipeStage+", StartPipeSelectAtomTransform));
changes.push_back(GrammarChange::AddRule("PipeStage <- '|>' PipeOperator"));
changes.push_back(GrammarChange::AddRule("PipeWhere <- WhereClause"));
changes.push_back(GrammarChange::PrependChoice("SelectAtom", "PipeSelectAtom"));
```

The first three lines add new rules, which can use DuckDB's own rules, such as `WhereClause`. The last line tells DuckDB to try the pipe syntax wherever a `SELECT` can start. `StartPipeSelectAtomTransform` is a function that turns the result into a regular query.

Once the extension is loaded, you activate the syntax by its name:

```sql
CALL add_grammar_extension('pipe_query_syntax');

FROM ducks
|> WHERE weight > 1.3
|> ORDER BY weight DESC;
```

To see which grammar extensions you have and which ones are active, run `FROM duckdb_grammar_extensions();`.

Daniël's [post on the new parser]({% post_url 2026-08-20-duckdb-20-peg-parser %}#extending-the-parser) explains the pipe syntax example in more detail. It was written before the release of DuckDB 2.0 and the API has changed since then, so use the example in the repository as your starting point.

## Vibe Coding Your Own Dialect

You don't have to write all of this by hand. Geertjan vibe coded his three extensions with Claude. BattaDB came first, with EendDB as the example. For ToBeDB and KachnaDB, Claude could look at BattaDB as well, which already worked with DuckDB 2.0.

You can do this too. Point your AI at one or more of these repositories and ask for a variation:

```text
Look at https://github.com/geertjanw/BattaDB and https://github.com/geertjanw/KachnaDB.
Create a DuckDB extension that works in the same way, but for Portuguese.
Include tests that compare each query with its English equivalent.
```

It helps to pick the example that is closest to what you want:

* **BattaDB** if your language has its own script, digits, or word order.
* **ToBeDB** if you need several words for one keyword.
* **KachnaDB** if words change their endings, or if short words have more than one meaning.
* **genzql** if you want to change the grammar itself.

Do ask for the tests. The test suites of BattaDB, ToBeDB, and KachnaDB run each statement next to the English version and compare the results, so the AI can find its own mistakes. What the tests can't tell you is whether the translations sound right. For that, you need somebody who speaks the language.

## Things to Know

There are a few things to keep in mind when you work with dialects in DuckDB 2.0:

* The dialect is set per connection, so you have to select it again when you reconnect.
* Run `SET current_dialect` on its own. If there's another query on the same line, DuckDB still reads it with the old dialect.
* Grammar extensions are ignored while a dialect is active.
* An extension that uses DuckDB's C++ API only works with the DuckDB version it was built for. BattaDB, ToBeDB, KachnaDB, and genzql are built for DuckDB 2.0.1.

You don't have to worry about your database files. DuckDB stores views as regular SQL, whatever you used to create them:

```sql
SET current_dialect = 'czech';

VYTVOŘ POHLED heavy JAKO VYBER name, weight Z ducks KDE weight > 1.3;

SELECT sql FROM duckdb_views() WHERE view_name = 'heavy';
```

```text
CREATE VIEW heavy AS SELECT "name", weight FROM ducks WHERE (weight > 1.3);
```

This means that your colleagues can use the view without installing KachnaDB or learning Czech.

## Trying It Out

genzql is available as a [community extension]({% link community_extensions/extensions/genzql.md %}):

```sql
INSTALL genzql FROM community;
LOAD genzql;
SET current_dialect = 'genzql';
```

For BattaDB and KachnaDB, you can download a DuckDB shell with the extension built in from the releases page of the repository ([BattaDB](https://github.com/geertjanw/BattaDB/releases), [KachnaDB](https://github.com/geertjanw/KachnaDB/releases)). For ToBeDB, follow the [build instructions](https://github.com/geertjanw/ToBeDB#or-build-it-yourself).

Neither of us is a native speaker of Arabic or Czech, and the translations haven't been reviewed by one yet, so if something sounds wrong to you, please open an issue or a pull request. And if you build a dialect for your own language, let us know!

## Further Reading

* [PEG Parser]({% link docs/2.0/sql/peg_parser.md %}) in the DuckDB documentation
* [Keywords and Identifiers]({% link docs/2.0/sql/dialect/keywords_and_identifiers.md %}) in the DuckDB documentation
* [“DuckDB v2.0: Your Database Deserves a Better Parser”]({% post_url 2026-08-20-duckdb-20-peg-parser %})
* [“Runtime-Extensible SQL Parsers Using PEG”]({% post_url 2024-11-22-runtime-extensible-parsers %})
* [Add `DialectExtension` extension API](https://github.com/duckdb/duckdb/pull/25508) (pull request #25508)
* [Add `GrammarExtension` extension API](https://github.com/duckdb/duckdb/pull/24919) (pull request #24919)
* [Connect passthrough](https://github.com/duckdb/duckdb/pull/25990) (pull request #25990), where DuckDB uses a dialect itself
