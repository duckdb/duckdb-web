# Contributing

- [Contributing](#contributing)
  - [Code of Conduct](#code-of-conduct)
  - [Contributing to the DuckDB Documentation](#contributing-to-the-duckdb-documentation)
  - [Eligibility](#eligibility)
  - [Adding a New Page](#adding-a-new-page)
  - [Blog Posts](#blog-posts)
  - [Frontmatters for Blog / Event / Library Entries](#frontmatters-for-blog--event--library-entries)
  - [Style Guide](#style-guide)
    - [Formatting](#formatting)
    - [Headers](#headers)
    - [SQL Style](#sql-style)
    - [Python Style](#python-style)
    - [Spelling](#spelling)
  - [Example Code Snippets](#example-code-snippets)
  - [Cross-References](#cross-references)
  - [Documentation Versions](#documentation-versions)
  - [Generated Pages](#generated-pages)
    - [Generated SQL Function Lists](#generated-sql-function-lists)
  - [Notice](#notice)

## Code of Conduct

This project and everyone participating in it is governed by a [Code of Conduct](code_of_conduct.md). By participating, you are expected to uphold this code. Please report unacceptable behavior to [quack@duckdb.org](mailto:quack@duckdb.org).

## Contributing to the DuckDB Documentation

Contributions to the [DuckDB Documentation](https://duckdb.org/) are welcome. To submit a contribution, please open a [pull request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests) in the [`duckdb/duckdb-web`](https://github.com/duckdb/duckdb-web) repository.

## Eligibility

Before submitting a contribution, please check whether your contribution is eligible.

1. Before creating a new page, please search the existing documentation for similar pages.
2. In general, guides for third-party tools using DuckDB should not be included in the DuckDB documentation. Rather, these tools and their documentation should be collected in the [Awesome DuckDB community repository](https://github.com/davidgasquez/awesome-duckdb).

## Adding a New Page

Thank you for contributing to the DuckDB documentation!

Each new page requires at least 2 edits:

* Create a new Markdown file in `docs/<major.minor>/`, the directory of the latest stable release (see [Documentation Versions](#documentation-versions)). Use the `snake_case` naming convention and follow the format of the other `.md` files in that directory.
* The side menu of the release is in `_data/menu_docs_<major><minor>.json` (note: here there is no dot separating the major and minor version). Add a link to the new page. For example, pages in `docs/2.0/` are listed in `_data/menu_docs_20.json`. Each link is an entry with the title shown in the side menu (`page`) and the page's URL path, without the `.md` extension (`path`). Add the entry next to related pages, e.g., the `SELECT` statement's page `docs/2.0/sql/statements/select.md` is listed under SQL > Statements as:
   ```json
   {
     "page": "SELECT",
     "path": "/docs/2.0/sql/statements/select"
   }
   ```

The addition of a new guide requires one additional edit:

* Add a link to the new page on the Guides landing page of that release: `docs/<major.minor>/guides/overview.md`.

Before creating a pull request, please perform the following steps:

* Preview your changes in the browser using the [site build guide](BUILDING.md).
* Run the linters with `scripts/lint.sh` to show potential issues and run `scripts/lint.sh -f` to perform the fixes for markdownlint.

When creating a PR, please check the box to “Allow edits from maintainers”. This allows the maintainers to make small adjustments before merging a pull request.

## Blog Posts

The `duckdb.org` blog contains engineering insights and user stories. We only publish original, high-quality blog posts. Each post should convey a story: what problem you faced, what you tried, what you learned, and why it matters to DuckDB users. Posts should not focus on coding instructions – step-by-step tutorials are better published as [guides](#adding-a-new-page).

Topics that fit the blog, along with their `tag` values:

* Deep dives into how a DuckDB feature or component works internally (`deep-dive`).
* Benchmarks with a clearly described, reproducible methodology (`benchmark`).
* Case studies of how an organization or project uses DuckDB, including the trade-offs behind choosing it (`case-study`).
* Overviews of DuckDB features and the workflows they enable (`using-duckdb`).
* Introductions to DuckDB extensions (`extensions`).

Topics that do not fit the blog:

* Tutorials and how-to articles. Contribute these as guides instead.
* Announcements or promotional content for third-party tools. Add these to the [Awesome DuckDB community repository](https://github.com/davidgasquez/awesome-duckdb).
* Content that has already been published elsewhere.

To submit a blog post:

* Please reach out to the DuckDB team (`gabor@ducklabs.com`, `geertjan@ducklabs.com`) to discuss the idea.
* Copy [`_posts/.template.md`](_posts/.template.md) to `_posts/⟨yyyy-mm-dd⟩-⟨short-title⟩.md`, where the date is the planned publication date. Maintainers may adjust the date before merging.
* Fill in the front matter as described in the [next section](#frontmatters-for-blog--event--library-entries). The `excerpt` is a 1–3 sentence summary shown on the post's card and should make readers want to click.
* Add each author to [`_data/authors.yml`](_data/authors.yml) with a `picture` pointing to a square photo (e.g., 256×256 pixels) in `images/blog/authors/`.
* Put the post's images in a dedicated folder, `images/blog/⟨topic⟩/`.
* **Do not create a thumbnail.** Instead, send us a brief description of what the thumbnail should contain and we'll add it into the post.
* Follow the [style guide](#style-guide) and make code examples self-contained so readers can reproduce them.

## Frontmatters for Blog / Event / Library Entries

Blog posts (`_posts`), library entries (`_library`), events (`_events`), and Everywhere entries (`_everywhere`) share one front matter schema, so that their cards and filters work the same on every overview page.
Each folder contains a `.template.md` file to start from.

```yaml
layout: post
title: "DuckPGQ: Efficient Property Graph Queries in an Analytical RDBMS"
authors:
  - Daniel ten Wolde
  - Tavneet Singh
  - Gábor Szárnyas
  - Peter Boncz
excerpt: ""
tag: paper
category: community
venue: "CIDR 2023"
```

* `authors` is always a list, even for a single person. Write names exactly as in [`_data/authors.yml`](_data/authors.yml) to show an avatar and, if set there, a `role` below the name on the post page. Organizations such as `DuckDB` or `The DuckDB team` are valid entries.
* `tag` holds exactly one lowercase value, which is the filter value on the overview page:
    * blog: `using-duckdb`, `case-study`, `benchmark`, `deep-dive`, `extensions`, `release`
    * library: `article`, `book`, `paper`, `podcast`, `talk`
    * events: `meetup`, `conference`, `workshop`, `talk`, `duckcon`
    * Everywhere: `servers`, `pcs`, `phones`, `other`
* `category` is `core` or `community` for library entries, events, and Everywhere entries. Official DuckDB events are `core`. Blog posts do not use `category`.
* `thumb` is the card image in a 1.91:1 format, `image` is the social media preview (PNG or JPG). Without `thumb`, the card shows a placeholder in the color of its source (DuckDB, DuckLake, or community), e.g. for papers that have no thumbnail yet.
* `venue` is the conference, series, or publication (e.g., `VLDB 2025`, `Data Engineering Podcast`). Events additionally use `location` for the physical place, `sponsored: true` for sponsored events, and optionally `end_date` and `library`.
* Library entries may add `episode` and `length`. Blog posts may add `external_post_url`.
* Labels and headings for the filters are defined in [`_data/post_types.yml`](_data/post_types.yml).

Once an event has taken place, the nightly [`scripts/archive_past_events.py`](scripts/archive_past_events.py) job handles it based on its `library` flag:

* `library: true` moves it to `_library` with its front matter unchanged except for a redirect from the old event URL; `location`, `sponsored`, and `library` are ignored there.
* `library: false` deletes it, unless other files still link to it.
* Without the flag, talks (`tag: talk`) are deleted the same way and other events are kept.

## Style Guide

Please adhere the following style guide when submitting a pull request.

Some of this style guide is automated with GitHub Actions, but feel free to run [`scripts/lint.sh`](scripts/lint.sh) to run them locally.

### Formatting

* Use [GitHub's Markdown syntax](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax) for formatting.
* Do not hard-wrap lines in blocks of text.
* Format code blocks with the appropriate language (e.g., \`\`\`sql CODE\`\`\`).
* For a SQL code block to start with DuckDB's `D` prompt, use the `plsql` language tag (e.g., \`\`\`plsql CODE\`\`\`). The two use the same syntax highlighter as SQL, the only difference is the presence of the `D` prompt.
* Code blocks using the `batch` language tag automatically receive `$` prompt when rendered. To typeset a Bash code block without a prompt, use the `bash` language tag (e.g., \`\`\`batch CODE\`\`\`). The two use the same syntax highlighter, the only difference is the absence of the prompt.
* To display blocks of text without a language (e.g., output of a script), use \`\`\`text OUTPUT\`\`\`.
* To display error messages, use \`\`\`console ERROR MESSAGE\`\`\`.
* Quoted blocks (lines starting with `>`) are rendered as [colored boxed](https://duckdb.org/docs/current/data/insert). The following box types are available: `Note` (default), `Warning`, `Tip`, `Bestpractice`, `Deprecated`, `Quote`.
    * As `Note` is the default box type, note blocks should not start with the word `Note`. For example, write `> DuckDB supports…` instead of `> Note DuckDB supports…`.
* Always format SQL code, variable names, function names, etc. as code. For example, when talking about the `CREATE TABLE` statement, the keywords should be formatted as code.
* When presenting SQL statements, do not include the DuckDB prompt (`D `).
* SQL statements should end with a semicolon (`;`) to allow readers to quickly paste them into a SQL console.
* Tables with predominantly code output (e.g., the result of a `DESCRIBE` statement) should be prepended with an empty div that has the `monospace_table` class: `<div class="monospace_table"></div>`.
* Tables where the headers should be center-aligned (opposed to the left-aligned default) should be prepended with an empty div that has the `center_aligned_header_table` class: `<div class="center_aligned_header_table"></div>`.
* Do not introduce hard line breaks if possible. Therefore, avoid using the `<br/>` HTML tag and avoid [double spaces at the end of a line in Markdown](https://spec.commonmark.org/0.28/#hard-line-breaks).
* Single and double quote characters (`'` and `"`) are not converted to smart quotation marks automatically. To insert these, use `“` `”` and `‘` `’`.
* When referencing other articles, put their titles in quotes, e.g., `see the [“Lightweight Compression in DuckDB” blog post]({% post_url 2022-10-28-lightweight-compression %})`.
* For unordered lists, prefer using an asterisk (`*`) over a dash/hypen (`-`). If the list has multiple levels, use **4 spaces** for indentation.
    * **Note:** YAML front matter (between `---` markers) requires `-` for lists as per YAML syntax. The `*` marker is only for Markdown content.

> [!TIP]
> In VS Code, you can configure the [Markdown All in One extension](https://marketplace.visualstudio.com/items?itemName=yzhang.markdown-all-in-one) to use asterisk as the default marker when generating a table of content for a page using the following setting in `settings.json`:
> `"markdown.extension.toc.unorderedList.marker": "*"`

### Headers

* The title of the page should be encoded in the front matter's `title` property. The body of the page should not start with a repetition of this title.
* In the body of the page, restrict the use of headers to the following levels: h2 (`##`), h3 (`###`), and h4 (`####`).
* Use headline capitalization as defined in the [Chicago Manual of Style](https://capitalizemytitle.com/style/Chicago/).

### SQL Style

* Use **4 spaces** for indentation.
* Use uppercase SQL keywords, e.g., `SELECT 42 AS x, 'hello world' AS y FROM ...;`.
* Use lowercase function names, e.g., `SELECT cos(pi()), date_part('year', DATE '1992-09-20');`.
* Use snake case (lowercase with underscore separators) for table and column names, e.g., `SELECT departure_time FROM train_services;`
* Add spaces around commas and operators, e.g., `SELECT FROM tbl WHERE x > 42;`.
* Add a semicolon to the end of each SQL statement, e.g., `SELECT 42 AS x;`.
* Commas should be placed at the end of each line.
* _Do not_ add clauses or expressions purely for aligning lines. For example, avoid adding `WHERE 1 = 1` and `WHERE true`.
* _Do not_ include the DuckDB prompt. For example, avoid the following: `D SELECT 42;`.
* Employing DuckDB's syntax extensions, e.g., the [`FROM-first` syntax](https://duckdb.org/docs/current/sql/query_syntax/from) and [`GROUP BY ALL`](https://duckdb.org/docs/current/sql/query_syntax/groupby#group-by-all), is allowed but use them sparingly when introducing new features.
* Larger returned tables should be formatted using the DuckDB CLI's markdown mode (`.mode markdown`) and NULL values rendered as `NULL` (`.nullvalue NULL`). For smaller tables, using the default `.mode duckbox` is acceptable.
* Output printed on the system console should be formatted as code with the `text` language tag. For example:
   ````
   ```text
   DuckDB v1.3.1 (Ossivalis) 2063dda3e6
   ```
   ````
* Error messages should be formatted as code with the `console` language tag. For example:
   ````
   ```console
   Error: Constraint Error: Duplicate key "i: 1" violates primary key constraint.
   ```
   ````
* To specify placeholders (or template-style code), use left angle and right angle characters, `⟨` and `⟩`, also known as chevrons or angle brackets. These will be highlighted in red and typeset in monospace bold italic to draw the reader's attention to them.
     * For example, you could write: To create a table from a Parquet file, run: `CREATE TABLE ⟨your_table_name⟩ AS FROM '⟨your_filename⟩.parquet'`.
     * Copy the characters from here: `⟨⟩`.
     * These characters are known in LaTeX code as `\langle` and `\rangle`.
     * Inline code snippets containing placeholders should be highlighted as SQL code. This can be achieved by appending `{:.language-sql .highlight}` after the code snippet (no space is required before the curly brace).
     * *Avoid* using arithmetic comparison characters, `<` and `>`, brackets, `[` and `]`, braces, `{` and `}`, for this purpose.
* To show the DuckDB CLI prompt with the current database (e.g., to illustrate `ATTACH` or `USE`), put the database name in guillemets (`«»`) followed by `D`, e.g., `«memory» D ATTACH 'my_database.duckdb';`. Use the `sql` language tag for these code blocks, as `plsql` would add a second `D` prompt.

### Python Style

* Use **4 spaces** for indentation.
* Use double quotes (`"`) by default for strings.

### Spelling

* Use [American English (en-US) spelling](https://en.wikipedia.org/wiki/Oxford_spelling#Language_tag_comparison).
* Use the [Oxford comma](https://en.wikipedia.org/wiki/Serial_comma) in lists of three or more items, e.g., “CSV, Parquet, and JSON”.
* Refer to versions without the `v` prefix, e.g., “DuckDB 1.5.0” and “DuckLake 1.0” (not “DuckDB v1.5.0” and “DuckLake v1.0”). The form “DuckDB version 1.5.0” is also acceptable. Keep the original form in titles of talks, podcasts, papers, and blog posts, and in verbatim program output (e.g., `DuckDB v1.3.1 (Ossivalis) 2063dda3e6`).

## Example Code Snippets

* Examples that illustrate the use of features are very welcome. Where applicable, consider starting the page with a few simple examples that demonstrate the most common uses of the feature described.
* If possible, examples should be self-contained and reproducible. For example, the tables used in the example must be created as a part of the example code snippet.

## Cross-References

* Where applicable, add cross-references to relevant other pages in the documentation.
* Use Jekyll's [link tags](https://jekyllrb.com/docs/liquid/tags/#link) to link to pages.
    * For example, to link to the Example section on the `SELECT` statement's page, use `{% link docs/2.0/sql/statements/select.md %}#examples`.
    * Link tags ensure that the documentation is only compiled and deployed if links point to existing pages.
    * Note that the paths must contain the correct extension (most often `.md`) and they must be relative to the repository root and use the release's directory, e.g., `docs/2.0/`.
    * :x: ```see [the `SELECT` statement](../../sql/statements/select)```
    * :white_check_mark: ```see [the `SELECT` statement]({% link docs/2.0/sql/statements/select.md %})```
* Avoid using the term “here” for links. For the rationale, see a [detailed explanation on why your links should never say “click here”](https://uxmovement.com/content/why-your-links-should-never-say-click-here/).
    * :x: `see [here]({% link docs/2.0/sql/statements/copy.md %}#copy-from)`
    * :white_check_mark: ```see the [`COPY ... FROM` statement]({% link docs/2.0/sql/statements/copy.md %}#copy-from)```
* Reference a specific section when possible:
    * :x: ```see the [`COPY ... FROM` statement]({% link docs/2.0/sql/statements/copy.md %})```
    * :white_check_mark: ```see the [`COPY ... FROM` statement]({% link docs/2.0/sql/statements/copy.md %}#copy-from)```
* In most cases, linking related GitHub issues/discussions is discouraged. This allows the documentation to be self-contained.

## Documentation Versions

Each DuckDB release series has its own documentation directory, `docs/<major.minor>/`. `<major.minor>` is a placeholder for the major and minor version number of the release, e.g., `docs/0.10/`, `docs/1.5/` and `docs/2.0/`. Patch releases share the directory of their series: DuckDB 2.0.0 and 2.0.1 are both documented in `docs/2.0/`.

* The directory of the latest stable release is listed with the status `current` in `_data/versions.csv`. **Most pull requests should target this directory.**
* The directories of older releases contain documentation for old stable versions of DuckDB. We generally only accept contributions to the latest stable version. Older pages are only maintained if they contain a critical error.

Always use the numbered directory in paths, including in `{% link %}` tags. Do not use `docs/current/` or `docs/lts/`: these directories contain no pages. On the website, `/docs/current/` and `/docs/lts/` URLs are redirects to a numbered release, and the release they point to changes over time.

The side menu of each release is in `_data/menu_docs_<major><minor>.json`. The site finds a release's menu by this name.

| Documentation directory | Menu file |
|---|---|
| `docs/0.10/` | `_data/menu_docs_010.json` |
| `docs/1.5/` | `_data/menu_docs_15.json` |
| `docs/2.0/` | `_data/menu_docs_20.json` |

## Generated Pages

Many of the documentation's pages are auto-generated. Before editing, please check the [`scripts/generate_all_docs.sh`](scripts/generate_all_docs.sh) script. Avoid directly editing the generated content, instead, edit the source files (often found in the [`duckdb` repository](https://github.com/duckdb/duckdb)), and run the generator script.

> [!TIP]
> Dynamic page regeneration might not apply to includes, railroad diagrams, or other content.
> To force regeneration of a page or include so that it is rendered in your localhost browser, perform the steps described in the `BUILDING.md` guide's “Jekyll Content Not Rendering Properly” section.

### Generated SQL Function Lists

The documentation concerning SQL functions in directory `docs/<major.minor>/sql/functions/` is partly auto-generated by script [`scripts/generate_sql_function_docs.py`](scripts/generate_sql_function_docs.py).
Specific sections in the function documentation pages will list available functions together with their descriptions and standard examples. These sections will be generated by querying the DuckDB catalog directly. Updating the function descriptions and examples, therefore, should be done in the [`duckdb` repository](https://github.com/duckdb/duckdb) (search for files named `functions.json`).

To insert a function list on a doc page, add the following two lines:

```md
<!-- Start of section generated by scripts/generate_sql_function_docs.py; categories: [text_similarity] -->
<!-- End of section generated by scripts/generate_sql_function_docs.py -->
```

The function list will be added between these lines and will be synced with the DuckDB catalog every time the docs are generated.
Note that the function categories to include in the list need to be set at end of the first line, e.g.: `categories: [string,regex]`.
To check the category labels for the functions in the catalog, the following query can be used:

```sql
SELECT DISTINCT function_name, categories
FROM duckdb_functions()
WHERE categories != [];
```

All data (e.g., parameter names, descriptions, examples) comes from the output of `duckdb_functions()`. Any deviations (exclusion, additions, or overrides), need to be hardcoded in the script [`generate_sql_function_docs.py`](scripts/generate_sql_function_docs.py) via variables `OVERRIDES` and `EXCLUDES`.

Example: `blob.md`

```md
---
layout: docu
title: Blob Functions
---

<!-- markdownlint-disable MD001 -->

This section describes functions and operators for examining and manipulating [`BLOB` values]({% link docs/2.0/sql/data_types/blob.md %}).

<!-- Start of section generated by scripts/generate_sql_function_docs.py; categories: [blob] -->
<!-- End of section generated by scripts/generate_sql_function_docs.py -->
```

## Notice

We reserve full and final discretion over whether or not we will merge a pull request. Adhering to these guidelines is not a guarantee that your pull request will be merged.
