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
excerpt: "Hex started using DuckDB in 2021 to let SQL query Python DataFrames. Since then it has rebuilt its engine around DuckDB and Arrow, cut project runtimes 5 to 10 times, and built a table store that serves about 800 million queries a month. Here is how a two-day prototype became the foundation of the product."
tag: case-study
---

The newly released Hex 4.0 rebuilds its compute engine in Rust, embedding DuckDB and Apache Arrow and taking Python out of the data path. That engine now powers Hex’s AI analytics experience, where agents help people investigate questions and build apps and dashboards in plain language.

> Quote
>
> DuckDB has completely transformed our product. We couldn’t have built what we built without DuckDB.
>
> — Caitlin Colgrove, co-founder and CTO, Hex
{: .quote-large}

## Hex in Brief

[Hex](https://hex.tech/) is an AI analytics platform where anyone can explore data, and build apps and dashboards in plain language, whether in Hex, in Slack, or through their preferred AI tools. It also gives data teams a suite of tools to manage shared business context and continuously improve answer quality. It works with whatever warehouses a company already runs, so it needs its own engine for everything that happens after data is pulled in. That engine is DuckDB.

DuckDB’s role at Hex has grown in three stages: a bridge between SQL and Python, the core of an engine that took Python out of the data path, and the infrastructure beneath a product where agents do more and more of the analysis.

## Stage One: Bridging SQL and Python

Hex first integrated DuckDB in 2021 to solve one specific problem: letting SQL queries build on each other. At the time, the primary interface in Hex was a data notebook. In older data tools, analysts typically got one query, so they contorted their logic into a single statement that could run to hundreds or thousands of lines.

**“It was really hard to debug,”** Colgrove recalls. Notebooks are popular because they let you work step by step. But to break analysis into a series of SQL queries, each step has to operate on the result of the one before.

That raised an awkward question. Once the first query had run against the data warehouse, its results lived in memory inside Hex, not in the warehouse. **“It’s not actually obvious how you would run another query on it,”** she says. The team looked at several options, including operating directly in pandas.

Then they found DuckDB, which could take a pandas DataFrame and query it as if it were a database table. **“We had it stood up within a couple days,” Colgrove says. “It all runs locally. It’s just a library, so it was incredibly easy for us to use.”**

The resulting feature, which Hex launched as DataFrame SQL, became one of Hex’s breakout moments. **”It seems so simple,”** says Colgrove, **”but the quality-of-life upgrade that people working with data got from being able to stage their logic into a DAG, rather than all in these big monoliths, was enormous.”** For years afterwards, it was one of the “aha” moments Hex pointed new users toward.

In this first stage, DuckDB was a bridge. Hex notebooks ran on a Python kernel, intermediate results lived in pandas DataFrames, and DuckDB let SQL access that Python memory as if it were a database.

## Stage Two: Agents and the Agent-Ready Architecture

The DAG architecture Hex built for human analysts turned out to be exactly what AI agents needed as well. The execution model behind Hex's original notebooks became the foundation for its AI analytics experience: a graph of data transformations, with DuckDB executing the steps. **”It turns out agents like to build things up piece by piece and build upon previous things, just like humans,”** Colgrove says.

That changes who drives the analysis. In early Hex, a person decided every step and built every cell by hand. Increasingly, an agent decides which queries to run and which transformations to chain, and DuckDB executes them.

Hex was among the first to ship a full data agent that does real analysis, not just text-to-SQL. Colgrove credits the speed to that substrate: agents can replicate what human analysts do, building an analysis step by step on a real data backend. 

The result is an analytics experience where anyone can ask questions, investigate further, and build interactive apps and dashboards in plain language. Agent can operate directly on the underlying code, while people can still use point-and-click editing for smaller changes. Underneath sits the context layer: semantic models, markdown files and observability that keep agent output trustworthy.

Agent traffic is scaling fast. Before, working with data was confined to a small set of experts working with a specialized tool. Now, anyone can work with data, whether in the Hex app or via their own agent over MCP. Every one of those queries lands on DuckDB.

## Stage Three: Taking Python out of the Data Path

Behind the scenes, the platform that now serves agents relies on a much deeper rework of Hex’s architecture. Originally, most data would be loaded into a Python kernel, where DuckDB would query the in-memory results. Python is still there for users who want it, but it is no longer the mandatory layer every piece of data passes through.

In a blog post on its new compute engine, engineer Dylan Scott explained that pandas DataFrames had served as the common interchange format between every cell. SQL, charts, pivots, maps and spreadsheets all materialized a DataFrame in the Python kernel’s memory, even when no Python touched the data. In some projects, that loading and DataFrame creation took up more than 90% of total runtime.

Hex is the backbone of a data execution engine that powers analytical queries. Cells now write their results as Arrow tables to a cache in Amazon S3. DuckDB queries the underlying data in Hex’s backend data service, and only final results reach the user.

The gains in performance are large. Hex typically operates at what they call "medium data" scale. Here are some performance improvements:

<div class="center_aligned_header_table"></div>

| Test project | Runtime before | Runtime after |
|---|---:|---:|
| Performance test project | 12 s | 1 s |
| Important internal project | 15–20 s | 3–5 s |
| Critical customer workload | over 2 min | under 30 s |

To achieve this performance improvement for smaller changes, Hex converted the backends of all its no-code cells from Python to SQL. Their operations are now written in HexQL, an internal language that Hex translates at runtime into DuckDB SQL or into other SQL dialects, so work can be pushed down into customer warehouses.

Hex 4.0 starts from a new foundation. A central ‘Hub’ routes each request to a pool of independent Python, DuckDB, and warehouse workers. Written in Rust and heavily multithreaded, the Hub runs independent branches of an app in parallel and caches intermediate results as Arrow. Python is only involved in running user Python code. An app consisting of only warehouse SQL and DuckDB SQL cells doesn’t even start a Python process.

Each DuckDB worker is a Rust binary that embeds DuckDB, talks to the Hub and returns results as Arrow. One of DuckDB’s underrated strengths is that it drops cleanly into a larger native application, which is exactly what Hex needed.

### Don’t build your own database

Users rarely pull their whole warehouse into Hex; they pull a segment of it and then slice and dice. **”DuckDB works incredibly quickly. It’s very performant,”** she says. It powers the filtering and interactivity behind the data apps Hex users build, as well as other core pieces of functionality, such as CSV export.

The arrangement lets Hex stay focused on what it is. About a year ago, as the team built out its internal systems, Colgrove turned to an engineer and asked whether they were accidentally building a database. **“We’re not a database company. We don’t want to be a database company,”** she says. **“That’s just not our expertise.”** Instead, all Hex-side transformation runs on DuckDB. **“It’s hard to overstate how critical it is to the product just working at all.”**


## Where Hex Goes Next

DuckDB is a powerful technology that enables a number of exciting future technical directions for Hex. One is the lakehouse. **”If you squint, [Iceberg](https://iceberg.apache.org/) plus DuckDB looks a lot like a data warehouse,”** Colgrove says. Earlier experiments hit rough edges, but many Hex customers want exactly this setup. Hex already has a built-in DuckDB connector and already runs DuckDB internally, so it could offer customers a lighter-weight, Iceberg-based option alongside their existing warehouse.

Another is client-side execution, something Hex has wanted for a long time. Because the platform no longer depends on a Python process, more analysis could in principle run in the browser with DuckDB using WASM, powering lightning-fast user interactions.

Hex was on AWS, so it welcomed DuckDB Labs joining AWS. **”We have such a great relationship with AWS,” Colgrove says, “and them giving DuckDB the extra support just felt like it really did match.”**

## A Library That Became a Foundation

Hex’s DuckDB story runs from a two-day prototype to infrastructure beneath an AI analytics product. It began as a bridge that let SQL read Python’s results. Now it is the backbone of a data execution engine that powers agent-driven analysis, helping more people work with data without having to write every query or build every step themselves.

Asked how to measure DuckDB’s impact, Colgrove struggles to isolate it. **”It’s such a core piece of technology that we built on top of,”** she says. **”What do you want to measure? Our whole business?”**

## Sources

* Interview with Caitlin Colgrove and Sam Harkness, Hex, conducted by DuckLabs
* Dylan Scott, “Lazier and faster: under the hood of our new compute engine,” [Hex blog](https://hex.tech/blog/), September 26, 2024
* “Introducing Hex 4.0,” [Hex blog](https://hex.tech/blog/introducing-hex-4-0/)
