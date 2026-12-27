---
layout: post
title: "From SQL Bridge to Agent Infrastructure: DuckDB at Hex"
authors:
  - Caitlin Colgrove
  - Sam Harkness
  - Geertjan Wielenga
  - Tim Cox
thumb: "/images/blog/thumbs/hex.svg"
image: "/images/blog/thumbs/hex.png"
excerpt: "[Hex](https://hex.tech/) first adopted DuckDB in 2021 to let analysts query Python DataFrames with SQL. Today, it helps power an AI analytics platform where people across a company can explore data and build apps. With the recent release of Hex 4.0, Hex has rebuilt its execution engine in Rust, with DuckDB at its core. What began as a two-day prototype now supports a table store serving about 800 million queries a month."
tag: case-study
---

> Quote
>
> DuckDB has completely transformed our product. We couldn't have built what we built without DuckDB.
>
> — Caitlin Colgrove, co-founder and CTO, Hex

## Hex in Brief

Founded in 2019, [Hex](https://hex.tech/) began as a notebook for data teams. Today, it enables teams across a company to explore data and build apps and dashboards, all in plain language. Those workflows are guided by shared business context that data teams can observe, manage, and improve.

Hex works with the data warehouses a company already uses. Its own execution engine handles the analytical work that happens after data is retrieved, including further queries, transformations, and interactive app behavior. DuckDB is a core part of that engine.

Its role has grown in three stages: connecting SQL and Python, supporting agent-driven analysis, and becoming an embedded component of Hex's rebuilt execution engine.

## Stage One: Bridging SQL and Python

Hex first integrated DuckDB in 2021 to solve a specific problem: letting SQL queries build on each other. At the time, Hex's primary interface was a data notebook. In query editors built around a single SQL statement, analysts often squeezed an entire analysis into hundreds or thousands of lines.

**"It was really hard to debug,"** Colgrove recalls.

A notebook offered a way to break that work into smaller steps. But each query needed to operate on the result of the one before it. Once the first query had run against a warehouse, its results lived in memory inside Hex.

**"It's not actually obvious how you would run another query on it,"** she says.

The team considered several approaches, including working directly in pandas. Then they found DuckDB, which could query a pandas DataFrame as if it were a database table.

**"We had it stood up within a couple days,"** Colgrove says. **"It all runs locally. It's just a library, so it was incredibly easy for us to use."**

The resulting feature, DataFrame SQL, let users query their warehouse, work with the results in Python, and then query those results again in SQL. Instead of forcing the entire analysis into one statement, they could build a directed acyclic graph, or DAG, of connected steps.

**"It seems so simple,"** says Colgrove, **"but the quality-of-life upgrade that people working with data got from being able to stage their logic into a DAG, rather than all in these big monoliths, was enormous."**

For years afterward, it was one of the "aha" moments Hex showed new users. DuckDB was the bridge: Hex notebooks ran on a Python kernel, intermediate results lived in pandas DataFrames, and DuckDB let SQL work directly with those results.

## Stage Two: A Foundation for Agents

The execution model built for human analysts also suited AI agents. An analysis was already a graph of smaller transformations, each building on earlier results.

**"It turns out agents like to build things up piece by piece and build upon previous things, just like humans,"** Colgrove says.

That opened the workflow to people who had never written SQL or Python. A colleague in sales or operations can now describe what they want to investigate or build, and an agent selects the queries, examines the results, and chains together the transformations. DuckDB executes the SQL operations on data inside Hex.

Today, someone can ask a question in plain language, investigate further, and build an interactive app or dashboard from the findings. Agents can work directly with the underlying code, while people can use point-and-click controls for smaller edits. Shared context, including semantic models and written guidance, helps agents interpret the data; observability gives data teams a way to see where they need more guidance.

People can also ask through their preferred agent using the Model Context Protocol (MCP), bringing more analytical work to Hex from outside its own interface. DuckDB handles the queries and interactions running behind the scenes.

## Stage Three: Rebuilding for an Agent-Native Product

As agents took on more of the analysis, Hex rebuilt the execution engine around that way of working. Hex 4.0 treats projects as code that people and agents can build on, with explicit dependencies that let data teams trace how an answer or app was produced.

In the original architecture, pandas DataFrames were the common interchange format between cells. SQL queries, charts, pivots, maps, and spreadsheets all materialized results in the Python kernel's memory, even when the project never used those results in Python. In some projects, loading data and constructing DataFrames accounted for more than 90% of total runtime.

### Removing Python from the Mandatory Data Path

[Hex 4.0](https://hex.tech/blog/introducing-hex-4-0/) starts from a new execution architecture. A central Hub routes requests to independent Python, DuckDB, and warehouse workers. Written in Rust and heavily multithreaded, the Hub runs independent branches of an app in parallel and caches intermediate results as Arrow.

Python is involved only when a project runs user Python code. An app made entirely of warehouse SQL and DuckDB SQL cells doesn't need to start a Python process.

Each DuckDB worker is a Rust binary that embeds DuckDB, communicates with the Hub, and returns results as Arrow. The team could embed DuckDB directly rather than run it as a separate database service.

An agent can build an analysis across multiple dependent steps without rerunning the whole project after every change. The engine runs independent branches in parallel and reruns only the steps affected by an updated input.

### An Execution Engine, without Building a Database

Hex typically works with a subset of a customer's warehouse data, which users then explore, transform, and present in apps. DuckDB powers much of that work, including filtering, app interactivity, and CSV exports. Hex's table store now serves about 800 million queries a month.

**"DuckDB works incredibly quickly. It's very performant,"** Colgrove says.

Using an embedded database also helps Hex keep its engineering focus. As the team built out its internal systems, Colgrove once asked an engineer whether they were accidentally building a database.

**"We're not a database company. We don't want to be a database company,"** she says. **"That's just not our expertise."**

DuckDB provides the SQL execution foundation, letting Hex concentrate on the analytical experience built around it. **"It's hard to overstate how critical it is to the product just working at all."**

### Performance in Practice

Hex's work with DuckDB has produced substantial runtime improvements. Internally, Hex has seen 4–15× speedups across a wide range of critical apps:

<div class="center_aligned_header_table"></div>

| Test project | Runtime before | Runtime after | Speedup |
|---|---:|---:|---:|
| EPD KPIs | 144 s | 35 s | 4× |
| PLG Metrics | 180 s | 16 s | 11× |
| Agent Usage Metrics | 180 s | 12 s | 15× |
| CFO Dashboard | 30 s | 6 s | 5× |

## Where Hex Goes Next

Colgrove is also interested in using DuckDB to query lakehouse data.

**"If you squint, [Iceberg](https://iceberg.apache.org/) plus DuckDB looks a lot like a data warehouse,"** Colgrove says.

Earlier experiments encountered rough edges, but customers have expressed interest in that combination. With both a DuckDB connector and DuckDB embedded in its own infrastructure, Hex could offer a lighter-weight, Iceberg-based option alongside customers' existing warehouses.

Another possibility is client-side execution. With Python no longer required for every operation, more work could potentially run in the browser through DuckDB's WebAssembly (Wasm) build. Some interactions could then run locally instead of making a round trip to a server.

Hex already runs on AWS, so Colgrove also welcomed [DuckLabs joining AWS]({% post_url 2026-08-26-ducklabs-to-join-aws %}).

**"We have such a great relationship with AWS,"** Colgrove says, **"and them giving DuckDB the extra support just felt like it really did match."**

## A Library That Became a Foundation

Hex adopted DuckDB to make one workflow possible: querying the results of a previous step without sending them back to the warehouse. That two-day prototype grew into infrastructure supporting a much broader product, from interactive data apps to agents carrying out analysis on users' behalf.

Asked how to measure its impact, Colgrove finds it difficult to separate DuckDB from the product it helped make possible.

**"It's such a core piece of technology that we built on top of,"** she says. **"What do you want to measure? Our whole business?"**

## Sources

* Interview with Caitlin Colgrove and Sam Harkness, Hex, conducted by DuckLabs
* Dylan Scott, ["Lazier and faster: under the hood of our new compute engine"](https://hex.tech/blog/lazy-dataframes/), September 26, 2024
* Olivia Koshy, ["Introducing Hex 4.0"](https://hex.tech/blog/introducing-hex-4-0/), October 27, 2026
* DuckLabs, ["DuckLabs to Join AWS, Projects to Remain Open Source"]({% post_url 2026-08-26-ducklabs-to-join-aws %}), August 26, 2026
