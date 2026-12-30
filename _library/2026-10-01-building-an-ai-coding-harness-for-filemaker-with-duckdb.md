---
layout: post
title: "Building an AI Coding Harness for FileMaker with DuckDB"
authors:
  - Marcel Moré
tag: talk
length: "63 min"
category: community
excerpt: ""
venue: "EngageU 2026"
---

<div class="video-container">
<iframe width="560" height="315" src="https://www.youtube-nocookie.com/embed/vqk7O5w6gXw" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
</div>

|-------|-------|
| **Event** | [EngageU 2026, Malmö](https://engageu.eu/) |
| **Speaker** | [Marcel Moré](https://www.linkedin.com/in/marcel-more/) |
| **Slide deck** | [Download](https://blog.marcel-more.de/wp-content/uploads/2026/10/Building%20an%20AI%20Coding%20Harness%20for%20FileMaker%20-%20Marcel%20More%CC%81.pdf) |
| **Blog post** | [Building an AI Coding Harness for FileMaker](https://blog.marcel-more.de/2026/10/01/building-an-ai-coding-harness-for-filemaker/) |
| **Source code** | [FM-Lab](https://github.com/marcel-more/fm-lab) |
| **YouTube** | [Building an AI Coding Harness for FileMaker](https://www.youtube.com/watch?v=vqk7O5w6gXw) |

## Abstract

This talk explores an unconventional use of DuckDB: as the architectural backbone of an entire agentic coding harness for FileMaker, an established low-code development platform.

FM-Lab leverages DuckDB’s high-performance data transformation capabilities, expressive SQL dialect, and analytical query engine to provide AI agents with a structured understanding of complex applications.

At its core, a parser implemented in DuckDB SQL transforms application structures into a generic knowledge graph enriched with domain-specific semantics. Even large-scale applications become accessible to AI agents through flexible ad hoc SQL queries, enabling real-time dependency analysis, static code analysis, graph traversal, and exploration of business semantics.

The programming language specification itself is represented as a data model within DuckDB, providing a formal foundation for reliable code generation and validation.

The project demonstrates how a single embedded database engine can serve multiple architectural roles in agentic software development, extending well beyond traditional analytical workloads.

FM-Lab is available as open-source software under the MIT license.
