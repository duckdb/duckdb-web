---
layout: post
title: "The dux Local User Interface for DuckDB (Preview)"
authors:
  - Hannes Mühleisen
thumb: "/images/blog/thumbs/dux.svg"
image: "/images/blog/thumbs/dux.png"
excerpt: "We're previewing dux, a new native DuckDB app for macOS and Windows. It bundles DuckDB with a local AI, so you can drag in a data file and ask questions in plain language while your data never leaves your laptop. dux also includes a modern SQL editor with instant execution and a plain terminal mode. It is open source and available as a preview for download below."
tag: release
redirect_from:
- /2026/12/16/on-graphical-user-interfaces
- /2026/12/16/the-duckdb-user-experience
- /dux
---

## Data User Experience

I started my programming career at age 16 as a ([avant la lettre](https://en.wiktionary.org/wiki/avant_la_lettre)) full stack engineer using the [LAMP](https://en.wikipedia.org/wiki/LAMP_(software_bundle)) stack. I was making everything from the web-based front-end to the database schema in the back. I vividly remember fighting [Internet Explorer](https://en.wikipedia.org/wiki/Internet_Explorer) and [Netscape](https://en.wikipedia.org/wiki/Netscape) around various CSS versions and bugs to align stuff correctly on the page. At some point I somehow naturally gravitated to the [M](https://en.wikipedia.org/wiki/MySQL) part of LAMP, the mighty database. Much later, we created DuckDB, the world's friendliest data management system.

Many people (including agents) use DuckDB directly through its [Command Line Interface (CLI)]({% link docs/2.0/clients/cli/overview.md %}), even though a [web-based UI]({% post_url 2025-03-12-duckdb-ui %}) has existed for some time. But telling someone that they have to enter this ancient arcane world of the terminal on their otherwise shiny MacBook, in order to type in [obscure commands](https://en.wikipedia.org/wiki/Bash_(Unix_shell)), so they can see another cursor, that now – surprise – understands a *different* [70s language]({% link docs/2.0/sql/introduction.md %}) has always been a bit of a stretch. Sure, it did not matter to the [die-hards](https://en.wikipedia.org/wiki/Donald_Chamberlin) out there, but we want to be there for everyone. We want to increase everyone's confidence when working with data. So we started thinking about User Experience (UX) for DuckDB again.

![The DuckDB command line client in a terminal window, running a SELECT 'Hello, World!' query]({% link images/blog/dux/cli.png %})

So how do people interact with data? From my LAMP days, I remember [phpMyAdmin](https://www.phpmyadmin.net/) (screenshot below). This was much better than running the MySQL command line client on my Windows PC back then. It had the classical layout starting back in 1998, schema in the left column, query box and results on the right. This layout is still widespread, and you will probably instantly recognize it. If you're lucky you're getting some autocomplete, syntax highlighting, multi-tab support for queries etc. But that's pretty much it and everyone was (somewhat) happy for many years.

![phpMyAdmin: the databases and tables in the left column, a query and its results on the right]({% link images/blog/dux/phpmyadmin.png %})

But at some point working with data was no longer about writing queries alone: [Data Science](https://en.wikipedia.org/wiki/Data_science) appeared. People started demanding interacting with their data in obscure things called “Data Frames”, and started mixing data wrangling, analysis, plotting, exporting, basically everything in horrid Python scripts. This turned out to be such a nightmare in readability and maintainability that everyone quickly switched to notebooks for doing the Data Science. Notebooks consist of smaller blocks of code (“cells”, mostly Python, but also SQL) that are conceptually run in sequence. The most popular example is [Jupyter notebooks](https://en.wikipedia.org/wiki/Project_Jupyter). Those cells can produce text, but also tables or graphics. This was a user experience improvement, even if we consider the random opaque dependencies between cells and the random state of memory when run out-of-order.

![A Jupyter notebook with a cell containing a SPARQL query and its result rendered as a table below it]({% link images/blog/dux/jupyter-notebook.png %})

## Talking to Your Data

And now, we have arrived at the next inflection point, where humans no longer write cryptic 70s languages in order for things to happen, but instead “chat” using natural language. The basic loop is similar, type, something happens, type again and so on. Even people like us who spent the last decade making SQL better can see the appeal. Working with data with e.g. Claude has opened up data analysis to a huge new group of users and we're here for it. By the way, Claude and their colleagues routinely recommend and use DuckDB to solve data analysis questions, even if it's just about parsing a gnarly CSV.

Remember, we are thinking about User Experience here. We want to give everyone confidence when working with data. So what should the UX for data look like in 2027? Terminal? Probably not. phpMyAdmin-style? Probably not. Notebooks? Probably not. Chat? Probably this. But you can already hook your agent of choice up to DuckDB? What's new? Well, so far, chatting with your data has meant shipping it off to someone else's computer, which is a non-starter for a lot of the data people actually care about. Allow us to present **fully local mode**!

<img src="{% link images/blog/dux/dux-icon.png %}" alt="The dux app icon" width="135" />

## The dux App Preview

We're pleased to show you a *preview* of a new DuckDB User eXperience (dux, predictably pronounced “ducks”) today. dux is a native app for macOS and Windows that bundles a local AI together with DuckDB. The entire thing runs right there on your laptop, including the clever AI bits. Your data never leaves your device, which makes dux a good fit for data you would rather not upload anywhere. dux contains a conversational mode where you just drag in a data file and start asking questions. The local AI is able to interact with DuckDB (and DuckDB only), creating SQL queries, inspecting files, summarizing them, coming up with complex queries and so on. It can even plot things using its own VegaLite renderer. dux itself is written in [Swift]({% link docs/2.0/clients/tertiary_clients/swift.md %}) (mostly) and is open source, you can find the code on [GitHub](https://github.com/duckdb/dux).

![The conversational mode: a question about the penguins dataset, the SQL query the local AI ran, and the scatter plot it drew]({% link images/blog/dux/conversational-mode.png %})

On first launch, dux will ask you which AI model you would like to use. This is mostly a trade-off with your memory size and internet download speed. We recommend one based on your RAM setup. And of course, you can switch later. We use the excellent llama.cpp to run the local agent on different versions of the [Qwen 3.5](https://en.wikipedia.org/wiki/Qwen) model.

![The list of models: Qwen3.5 35B-A3B, 27B, 9B and 4B, each with the size of its download and the memory it needs, one of them in use]({% link images/blog/dux/models.png %})

But wait, there's more! While we are here, we have also added a more traditional database client into dux, just in a different tab. Here, we have some modern twists. First of all, we have [instant SQL execution](https://motherduck.com/blog/introducing-instant-sql/), where queries are already being executed as you type. You will see the query results (or errors, alas) immediately as you type. Also while you type, we will auto-format your SQL query for you so you look like a SQL pro without even trying. Try it, it's addictive! We also have the usual stuff like extensive autocomplete (powered by our [new parser]({% post_url 2026-08-20-duckdb-20-peg-parser %})), automatic visual column statistics, expression at CTE previews, and so on. There is even a special way of rendering [geometry-typed columns]({% link docs/2.0/sql/data_types/geometry.md %}) that shows you a little graphical preview right there in the table! We can also inspect the actual query execution profile in a nice visual format to see what DuckDB was doing and where the time went.

![The SQL editor: the sidebar with the tables of a database, a query in a tab, its result in a grid and the Column Explorer with statistics beside it]({% link images/blog/dux/sql-editor.png %})

And finally, there is also just a plain terminal mode for the die-hards. The binary that is run here is also reachable through terminal directly, we will add this to your `$PATH` if you want. Fun fact, this whole thing initially started by us thinking about a better installation method for the command-line version of DuckDB. We may have gotten carried away a tiny little bit.

![Terminal mode: the DuckDB command line client in the window, with three queries on the database and their results]({% link images/blog/dux/terminal-mode.png %})

What do I need to run this? The local AI is the hungry part, not DuckDB itself. The new top-notch SQL editor (and the terminal of course) will work fine on almost any laptop. For local AI to be *fun*, you will need some sort of hardware acceleration. dux uses [Metal](https://developer.apple.com/metal/) on macOS and [Vulkan](https://vulkan.org/) on Windows to make the local model run reasonably fast on suitable hardware. Also you will need some RAM: The smallest model (Qwen 3.5 4B) is a 2.7 GB download and runs comfortably on a laptop with 8 GB of RAM, while the largest (35B-A3B) wants 24 GB RAM or more. In general, bigger models write better queries and cope better with messy questions, smaller ones answer faster.

So please give this preview a try. Please [let us know](https://github.com/duckdb/dux/issues) if you run into any issues. Also let us know if you love dux, our world view is sometimes very skewed towards problems! dux is available for Mac and Windows (for now). And yes, there is a dark mode. In the future, we plan to expand dux to more platforms, e.g. a web-based version, a more polished terminal based UI, or even a phone app!

You can download the [dux](https://github.com/duckdb/dux) preview here:

* [macOS](https://github.com/duckdb/dux/releases/latest/download/dux.dmg)
* [Windows 11 (ARM)](https://github.com/duckdb/dux/releases/latest/download/dux-windows-arm64.msi)
* [Windows 11 (x86)](https://github.com/duckdb/dux/releases/latest/download/dux-windows-x64.msi)

And yes, it's been a lot of fun to finally write a blog post about DuckDB with a lot of pictures in it.

## Bonus Round

On the Mac we add a bunch of QuickLook plugins so you can now preview your data files straight from Finder. For DuckDB databases, SQLite databases, Parquet files etc.

In Finder, selecting a Parquet file shows its row count, columns, and types in the preview pane:

![Finder with a Parquet file selected, its row count, columns and types shown in the preview pane]({% link images/blog/dux/quicklook-parquet-finder.png %})

Pressing the space bar opens the full QuickLook preview with the first 1,000 rows:

![QuickLook preview of a Parquet file, showing the first 1,000 rows in a table]({% link images/blog/dux/quicklook-parquet.png %})

For a DuckDB database, the preview pane lists its tables and their row counts:

![Finder with a DuckDB database selected, its tables and their row counts shown in the preview pane]({% link images/blog/dux/quicklook-duckdb-finder.png %})

The full QuickLook preview shows the columns of the selected table and its first 100 rows:

![QuickLook preview of a DuckDB database, showing its tables, the columns of the selected table and its first 100 rows]({% link images/blog/dux/quicklook-duckdb.png %})
