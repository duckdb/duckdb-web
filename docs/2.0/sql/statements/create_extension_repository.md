---
layout: docu
railroad: statements/create_extension_repository.js
redirect_from:
- /docs/current/sql/statements/create_extension_repository
- /docs/lts/sql/statements/create_extension_repository
- /docs/preview/sql/statements/create_extension_repository
- /docs/stable/sql/statements/create_extension_repository
title: CREATE EXTENSION REPOSITORY Statement
---

<!-- ref: duckdb/duckdb#24777 duckdb/duckdb#28719 -->

> New The `CREATE EXTENSION REPOSITORY` statement was introduced in DuckDB 2.0.0. This page describes the state as of DuckDB 2.0.1.

The `CREATE EXTENSION REPOSITORY` statement registers a [custom extension repository]({% link docs/2.0/extensions/extension_repositories.md %}). An extension repository is identified by its name. The [`INSTALL` and `LOAD` statements]({% link docs/2.0/sql/statements/load_and_install.md %}) refer to an extension repository by this name in their `FROM` clause, to install and load extensions from it.

## Syntax

<div id="rrdiagram"></div>

A `CREATE EXTENSION REPOSITORY` statement registers an extension repository in one of two ways:

* By its host name. Since DuckDB 2.0.1, the statement can name the host name of the extension repository's publisher. The host name is also the name of the extension repository. DuckDB reads `https://⟨host_name⟩/.well-known/duckdb-extension-repo.json`{:.language-sql .highlight} and takes the prefix of the extension repository from it. DuckDB then pins the public keys published for that prefix. See [“Adding an Extension Repository by Its Host”]({% link docs/2.0/extensions/extension_repositories.md %}#adding-an-extension-repository-by-its-host).
* With a `PREFIX` clause. The statement names the extension repository and gives its prefix. See [“Adding an Extension Repository by Its Prefix”]({% link docs/2.0/extensions/extension_repositories.md %}#adding-an-extension-repository-by-its-prefix).

> Note `CREATE EXTENSION REPOSITORY` can be refused, depending on the value of [`allow_extension_repositories`]({% link docs/2.0/configuration/overview.md %}#configuration-reference), and while [`lock_configuration`]({% link docs/2.0/configuration/overview.md %}#configuration-reference) is `true`. See [“Controlling Which Extension Repositories Can Be Added”]({% link docs/2.0/extensions/extension_repositories.md %}#controlling-which-extension-repositories-can-be-added).

### Extension Repository Names

A host name consists of two or more labels separated by dots. A label consists of letters and digits joined by single dashes, or is a punycode label that starts with `xn--`. The last label consists of letters only. `localhost` is not a host name.

An extension repository name that is registered with a `PREFIX` clause consists of letters, digits, `_`, `-` and `.`. It does not start or end with one of `_`, `-` and `.`, and it does not contain two of them in a row. The names of the built-in extension repositories cannot be used. The [`duckdb_extension_repositories()` metadata function]({% link docs/2.0/sql/meta/duckdb_table_functions.md %}#duckdb_extension_repositories) lists the built-in extension repositories with the type `CORE` or `COMMUNITY`.

A name can be quoted or unquoted. A quoted name is enclosed in single quotes (`'`) or double quotes (`"`), as in `'my-repo'`. An unquoted name is folded to lowercase. It can consist of parts separated by dots, as in `extensions.example.org`. A name must be quoted if it consists of a single part that contains a dash, as `my-repo` does, or if one of its labels starts with `xn--`.

### `PREFIX` Clause

The `PREFIX` clause gives the location of the extension repository as a string, e.g., a local path or an `https` or `s3` URL. Without a `PUBLIC KEY` clause, DuckDB reads the public keys from `⟨prefix⟩/.well-known/duckdb-extension-repo.json`{:.language-sql .highlight} and pins them. The keyword `WITH` is optional.

### `PUBLIC KEY` Clause

The `PUBLIC KEY` clause gives the public keys to pin, as a comma-separated list of strings. Each public key is in PEM format, or is the base64-encoded body of the PEM format. The keywords `KEY` and `KEYS` are interchangeable. The keyword `USING` is optional. A `PUBLIC KEY` clause requires a `PREFIX` clause.

### `OR REPLACE` and `IF NOT EXISTS`

`CREATE OR REPLACE EXTENSION REPOSITORY` registers the extension repository. If an extension repository with the same name is registered, it is replaced.

`CREATE EXTENSION REPOSITORY IF NOT EXISTS` registers the extension repository if no extension repository with the same name is registered. If one is registered, the statement changes nothing and returns the registered extension repository.

`OR REPLACE` and `IF NOT EXISTS` cannot be combined.

### Result

The statement returns one row with the columns `repository_name`, `prefix` and `key_fingerprints`. `key_fingerprints` lists the SHA-256 fingerprint of each pinned public key.

## Examples

Register an extension repository by its host name:

```sql
CREATE EXTENSION REPOSITORY extensions.example.org;
```

Register an extension repository with a `PREFIX` clause, and pin a public key. Registering an extension repository with a `PREFIX` clause requires `allow_extension_repositories` to be `allowed`:

```sql
SET allow_extension_repositories = 'allowed';
CREATE EXTENSION REPOSITORY my_repo
    WITH PREFIX 'https://extensions.example.org'
    USING PUBLIC KEY 'MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAt9+KeDkWJa7SiBb7AMdXAPV2qpRunztoC2c7DtRmN9+Lq2YQm4rMQmmAQcwyxTxcK8vwPKOiE4mLMwmQMvTty9tL+buREfvg5KJ+FY3Bv05cZYsf7VuYgUDcw41zSEE5W1thh5PiafcrMn7CPF0jN0oFfVvAHB/fAM0yaZGPKs3WYqnHAHa6v/cVMeiWZ/lQORCBqqL2hii1fEiuIqw6AOEoZVsN0/lqm7GfnD899zrzLOPRuP4YFg46drL1UyNdg+4TquJ2OV9kR4CAfdGRexqHFWLmoxkTfnUxJ4yL+gkV57K1H+smEdKrDhDX68pEFM/34E2eVKZoRU/0paxDZQIDAQAB';
```

<!-- markdownlint-disable MD034 -->

<div class="monospace_table"></div>

| repository_name | prefix                         | key_fingerprints                                                          |
|-----------------|--------------------------------|---------------------------------------------------------------------------|
| my_repo         | https://extensions.example.org | [sha256:172c29bbb3cd41c70a8225d36ba3a53c94ca9236389fba11a71d45ef0524fa3b] |

<!-- markdownlint-enable MD034 -->

Register an extension repository with a `PREFIX` clause, and pin the public keys published under the prefix:

```sql
SET allow_extension_repositories = 'allowed';
CREATE EXTENSION REPOSITORY my_repo
    WITH PREFIX 'https://extensions.example.org';
```

Replace a registered extension repository, and pin two public keys:

```sql
CREATE OR REPLACE EXTENSION REPOSITORY my_repo
    WITH PREFIX 'https://extensions.example.org'
    USING PUBLIC KEYS '⟨current_key⟩', '⟨next_key⟩';
```

## Errors

Registering an extension repository with a name that is already registered raises a `Catalog Error`. The message names the extension repository and suggests `CREATE OR REPLACE`:

```sql
SET allow_extension_repositories = 'allowed';
CREATE EXTENSION REPOSITORY my_repo
    WITH PREFIX 'https://extensions.example.org'
    USING PUBLIC KEY 'MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAt9+KeDkWJa7SiBb7AMdXAPV2qpRunztoC2c7DtRmN9+Lq2YQm4rMQmmAQcwyxTxcK8vwPKOiE4mLMwmQMvTty9tL+buREfvg5KJ+FY3Bv05cZYsf7VuYgUDcw41zSEE5W1thh5PiafcrMn7CPF0jN0oFfVvAHB/fAM0yaZGPKs3WYqnHAHa6v/cVMeiWZ/lQORCBqqL2hii1fEiuIqw6AOEoZVsN0/lqm7GfnD899zrzLOPRuP4YFg46drL1UyNdg+4TquJ2OV9kR4CAfdGRexqHFWLmoxkTfnUxJ4yL+gkV57K1H+smEdKrDhDX68pEFM/34E2eVKZoRU/0paxDZQIDAQAB';
CREATE EXTENSION REPOSITORY my_repo
    WITH PREFIX 'https://extensions.example.org'
    USING PUBLIC KEY 'MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAt9+KeDkWJa7SiBb7AMdXAPV2qpRunztoC2c7DtRmN9+Lq2YQm4rMQmmAQcwyxTxcK8vwPKOiE4mLMwmQMvTty9tL+buREfvg5KJ+FY3Bv05cZYsf7VuYgUDcw41zSEE5W1thh5PiafcrMn7CPF0jN0oFfVvAHB/fAM0yaZGPKs3WYqnHAHa6v/cVMeiWZ/lQORCBqqL2hii1fEiuIqw6AOEoZVsN0/lqm7GfnD899zrzLOPRuP4YFg46drL1UyNdg+4TquJ2OV9kR4CAfdGRexqHFWLmoxkTfnUxJ4yL+gkV57K1H+smEdKrDhDX68pEFM/34E2eVKZoRU/0paxDZQIDAQAB';
```

```console
Catalog Error: Extension repository with name "my_repo" already exists!
Use CREATE OR REPLACE to overwrite it
```

A statement that combines `OR REPLACE` and `IF NOT EXISTS` raises a `Parser Error`:

```sql
CREATE OR REPLACE EXTENSION REPOSITORY IF NOT EXISTS my_repo
    WITH PREFIX 'https://extensions.example.org';
```

```console
Parser Error: Cannot combine OR REPLACE with IF NOT EXISTS
```

A `CREATE EXTENSION REPOSITORY` statement without a `PREFIX` clause names a host name. If the name is not a [host name](#extension-repository-names), the statement raises an `Invalid Input Error`. The message lists the rules for a host name and suggests a `PREFIX` clause. For example, `my_repo` consists of a single label:

```sql
CREATE EXTENSION REPOSITORY my_repo;
```

```console
Invalid Input Error: Cannot create extension repository 'my_repo': 'my_repo' is not a host name. A host has two or more labels separated by dots, each label words of letters and digits joined by single dashes (or a punycode label, 'xn--...'), the last label letters only, and is not localhost
Use `WITH PREFIX '<url>'` to name the repository's location directly
```

A `CREATE EXTENSION REPOSITORY` statement that names a host name cannot contain a `PUBLIC KEY` clause. The reason is that the public keys of such an extension repository are the ones its host publishes: the host's metadata file is the only source of the public keys that the host vouches for. A `PUBLIC KEY` clause without a `PREFIX` clause raises a `Parser Error`:

```sql
CREATE EXTENSION REPOSITORY extensions.example.org
    USING PUBLIC KEY '⟨key⟩';
```

```console
Parser Error: syntax error at or near "USING"
```

The name of a [built-in extension repository](#extension-repository-names), such as `core`, raises an `Invalid Input Error`. The message names the extension repository:

```sql
CREATE EXTENSION REPOSITORY core
    WITH PREFIX 'https://extensions.example.org';
```

```console
Invalid Input Error: Cannot create extension repository 'core': this is a built-in repository name
```

The `allow_extension_repositories` setting decides which extension repositories can be registered. Its default value is `hosts`. With `hosts`, an extension repository can be registered by its host name, but not with a `PREFIX` clause. A statement with a `PREFIX` clause then raises a `Permission Error`. The message names the value of the setting. It suggests changing the setting, or registering the extension repository by its host name:

```sql
CREATE EXTENSION REPOSITORY my_repo
    WITH PREFIX 'https://extensions.example.org';
```

```console
Permission Error: Cannot create extension repository 'my_repo': allow_extension_repositories is 'hosts', which does not allow adding arbitrary repositories, only repositories named by their host.
Consider changing the setting, or creating the repository by its host: `CREATE EXTENSION REPOSITORY <host>` without a prefix.
Check the docs: https://duckdb.org/docs/stable/extensions/extension_repositories
```

A public key that is not a 2048-bit RSA public key raises an `Invalid Input Error`. The message names the accepted formats:

```sql
SET allow_extension_repositories = 'allowed';
CREATE EXTENSION REPOSITORY my_repo
    WITH PREFIX 'https://extensions.example.org'
    USING PUBLIC KEY 'notakey';
```

```console
Invalid Input Error: Invalid public key: extensions are signed using 2048 bit RSA keys, provide the public key either in PEM format or as the base64 encoded body of the PEM format
```

While `lock_configuration` is `true`, every `CREATE EXTENSION REPOSITORY` statement raises an `Invalid Input Error`. The message explains that extension repositories are part of the configuration, because they decide which signing keys are trusted:

```sql
SET allow_extension_repositories = 'allowed';
SET lock_configuration = true;
CREATE EXTENSION REPOSITORY my_repo
    WITH PREFIX 'https://extensions.example.org'
    USING PUBLIC KEY 'MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAt9+KeDkWJa7SiBb7AMdXAPV2qpRunztoC2c7DtRmN9+Lq2YQm4rMQmmAQcwyxTxcK8vwPKOiE4mLMwmQMvTty9tL+buREfvg5KJ+FY3Bv05cZYsf7VuYgUDcw41zSEE5W1thh5PiafcrMn7CPF0jN0oFfVvAHB/fAM0yaZGPKs3WYqnHAHa6v/cVMeiWZ/lQORCBqqL2hii1fEiuIqw6AOEoZVsN0/lqm7GfnD899zrzLOPRuP4YFg46drL1UyNdg+4TquJ2OV9kR4CAfdGRexqHFWLmoxkTfnUxJ4yL+gkV57K1H+smEdKrDhDX68pEFM/34E2eVKZoRU/0paxDZQIDAQAB';
```

```console
Invalid Input Error: Cannot add or drop extension repositories while the configuration is locked (lock_configuration is true): they decide which signing keys are trusted, so they are part of the configuration
```

## Related Statements

After an extension repository is registered, the following SQL statements work with it, in the order in which they are typically used:

* [`INSTALL … FROM`, `LOAD … FROM` and `INSTALL AND LOAD … FROM`]({% link docs/2.0/sql/statements/load_and_install.md %}) install and load extensions from the extension repository.
* Since DuckDB 2.0.1, [`UPDATE EXTENSIONS`]({% link docs/2.0/sql/statements/update_extensions.md %}) also updates the extensions installed from the extension repository.
* [`DROP EXTENSION REPOSITORY`](#drop-extension-repository) removes the extension repository.

The `duckdb_extension_repositories()` metadata function lists the registered extension repositories, with their prefixes and pinned public keys.

## `DROP EXTENSION REPOSITORY`

The `DROP EXTENSION REPOSITORY` statement removes a registered extension repository, together with its pinned public keys:

```sql
DROP EXTENSION REPOSITORY [IF EXISTS] ⟨name⟩;
```

`⟨name⟩` is the name that was used to register the extension repository. It can be quoted or unquoted, as described in [“Extension Repository Names”](#extension-repository-names). `DROP EXTENSION REPOSITORY IF EXISTS` removes the extension repository if it is registered. If it is not registered, the statement does nothing.

The extensions installed from the extension repository stay in its subdirectory of the extension directory. They cannot be installed or loaded `FROM ⟨name⟩`{:.language-sql .highlight} until an extension repository with that name is registered again.

`allow_extension_repositories` does not restrict `DROP EXTENSION REPOSITORY`. While `lock_configuration` is `true`, `DROP EXTENSION REPOSITORY` raises the same error as `CREATE EXTENSION REPOSITORY`.

Register an extension repository, remove it, and check that it is no longer listed:

```sql
SET allow_extension_repositories = 'allowed';
CREATE EXTENSION REPOSITORY my_repo
    WITH PREFIX 'https://extensions.example.org'
    USING PUBLIC KEY 'MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAt9+KeDkWJa7SiBb7AMdXAPV2qpRunztoC2c7DtRmN9+Lq2YQm4rMQmmAQcwyxTxcK8vwPKOiE4mLMwmQMvTty9tL+buREfvg5KJ+FY3Bv05cZYsf7VuYgUDcw41zSEE5W1thh5PiafcrMn7CPF0jN0oFfVvAHB/fAM0yaZGPKs3WYqnHAHa6v/cVMeiWZ/lQORCBqqL2hii1fEiuIqw6AOEoZVsN0/lqm7GfnD899zrzLOPRuP4YFg46drL1UyNdg+4TquJ2OV9kR4CAfdGRexqHFWLmoxkTfnUxJ4yL+gkV57K1H+smEdKrDhDX68pEFM/34E2eVKZoRU/0paxDZQIDAQAB';
DROP EXTENSION REPOSITORY my_repo;
SELECT count(*) AS repositories
FROM duckdb_extension_repositories()
WHERE repository_name = 'my_repo';
```

| repositories |
|-------------:|
| 0            |

Dropping a name that is not registered raises a `Catalog Error`. The message names the extension repository:

```sql
DROP EXTENSION REPOSITORY my_repo;
```

```console
Catalog Error: Extension repository with name "my_repo" does not exist!
```

A built-in extension repository cannot be dropped, also not with `IF EXISTS`. The statement raises a `Not implemented Error` that names the extension repository:

```sql
DROP EXTENSION REPOSITORY IF EXISTS core;
```

```console
Not implemented Error: Extension repository 'core' is built in and cannot be dropped
```
