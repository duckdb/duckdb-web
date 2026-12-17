---
layout: post
title: "From Spreadsheets to Decision Intelligence: Building Ziran ADI with DuckDB"
authors:
  - Marco Zara
  - Geertjan Wielenga
  - Tim Cox
thumb: "/images/blog/thumbs/duckdb.svg"
image: "/images/blog/thumbs/duckdb.png"
excerpt: "Marco Zara observed a gap between spreadsheet tools and expensive enterprise analytics platforms. He built Ziran ADI, a desktop application that lets business analysts move from raw data to actionable decisions in a single interface. DuckDB provides the data preparation and statistical engine beneath the surface."
tag: case-study
---

> Quote
>
> I built this product because I feel that the classic analytic user is being left behind.
>
> — Marco Zara, creator of [Ziran ADI](https://www.ziran.ai/)
{: .quote-large}

## The Gap Between Tools

Marco Zara worked at Fastweb, an Italian telecommunications company, when analytics software was expanding but still accessible. He saw how [Alteryx](https://www.alteryx.com/) let business users run machine-learning models without writing code. Analysts could move beyond spreadsheets without becoming data engineers.

That changed. Licensing for tools like Alteryx became prohibitively expensive. Companies centralized around platforms like Databricks, designed for data engineering teams. The gap between spreadsheets and enterprise platforms widened. **"The market went back by ten years for a lot of users,"** Marco says. Business analysts who needed to explore data, test ideas, and explain results to management had fewer tools and fewer choices.

At the same time, new technology was opening up. DuckDB emerged as a lightweight analytical engine. Cloud platforms specialized in infrastructure. And enterprise software increasingly required server deployment. Marco saw an opening. He set out to build a tool that would bridge the gap again.

## Building With AI Assistance

Marco is a business analyst and data science consultant. He is not a software engineer. Rather than learn to build an application from the ground up, he asked an AI system to act as a software architect. He provided a detailed requirements list: local analytics with a visual interface, machine-learning support, the ability to generate portable SQL, and all of it free, running offline.

The AI suggested DuckDB for the analytical engine. That recommendation proved sound.

Over ten months, working in his free time, Marco developed Ziran ADI. AI handled most of the coding. Marco tested each piece, wrote acceptance criteria, and decided what was acceptable. **"AI did the coding, of course,"** he says. **"I'm doing the testing and the protocols where I decide what's good and what is not."** The result is a Windows desktop application that remains under active development.

The discovery matters: a business analyst with domain expertise can reach developers and solutions that a data engineer might not. His path to DuckDB came not through a database community, but through an AI system evaluating his requirements. That is a different route to adoption than technical channels usually see.

## The Architecture

Ziran uses DuckDB for data preparation and statistical computation. Python handles machine learning and causal-analysis workflows. Small language models, run locally through [LM Studio](https://lmstudio.ai/), provide explanations and suggestions without uploading data to the cloud.

The architecture is conceptual and clean. Data flows in from local files, databases via ODBC, PostgreSQL, MySQL, or cloud storage. DuckDB executes SQL, handles data wrangling, and computes statistics. Where Python is needed—machine-learning feature engineering or causal discovery—it takes over. When a suggestion or explanation is useful, the local language model turns deterministic computations into natural language.

The key design choice is this separation: **"DuckDB does the descriptive statistics and feeds it to the model,"** Marco explains, **"and the model transforms this into natural-language suggestions."** The user sees guidance, not a black box. Generated SQL is visible, auditable, and portable. Workflow steps can be inspected. Local language-model inference is a tool for explanation, not decision-making.

The visual interface offers more than 100 tools—data connectors, preparation workflows, exploratory analysis, model building, and decision-support features. It draws inspiration from Alteryx's approachability: formulas are guided, visual nodes represent SQL operations, and Excel users can recognize the pattern. **"The workflows are, of course, based on DuckDB SQL,"** Marco says. **"They use DuckDB query optimizer, but they are fully guided."**

## The Use Case: Statistical Triage in Decision Analysis

The strongest engineering example is what Marco calls statistical triage in causal discovery. When a business analyst wants to understand what causes an outcome—say, customer churn—they can build a statistical model to explore relationships in the data. That exploration requires testing many candidate variables and relationships. It is computationally intensive.

An earlier Python-only implementation of this workflow took several minutes. With DuckDB handling the statistical preprocessing, Marco reports the same workflow now takes seconds. DuckDB's vectorized execution and optimized group-by operations make the difference.

That speedup enables a different workflow. **"This used to run using Python in several minutes,"** Marco says. **"With DuckDB, as you've seen, takes seconds."** When an analyst can test hypotheses in seconds instead of waiting minutes, they can explore more ideas. The nature of the work changes.

The causal analysis itself still requires human judgment. The statistical hypotheses must be validated. The choice of variables and the assumptions behind the model matter. But DuckDB's performance means those decisions can be made interactively, with feedback, rather than in batch.

## From Local to Portable

Ziran generates portable SQL and Python. If an idea that starts in Ziran proves valuable, the SQL can be exported, reviewed, and executed elsewhere. It can be migrated to Databricks, to a data warehouse, or to a production pipeline. The local exploration becomes the prototype for production work.

That is Marco's intended workflow: local experimentation, and then portability if the idea justifies it. **"You can push it to production via SQL or Python,"** he says. **"If you need to scale, there are ways to scale."**

The user remains in control throughout. They build workflows visually, they inspect the SQL, they can export and audit each step. They can explain what the tool did to colleagues who may not be technical. And if they need to move the work outside the application, the SQL and Python exports preserve the logic.

## The Business Model

Marco is releasing Ziran as a free Windows desktop application, distributed through the Windows Store. He envisions revenue from support, training, and customization, following a model similar to free and open-source software. **"My aim is not to sell software,"** he says. **"What I think is going to be a revenue creator is support—training and support on one side, and customization on the other side."**

He is deliberately avoiding a server offering, both for philosophical reasons and because he does not consider himself ready to build a sufficiently secure server infrastructure. Local execution is intentional. It keeps data and processing on the user's machine. It removes dependencies on cloud infrastructure. And it aligns with DuckDB's design as an embedded analytical engine.

The application is in alpha. A public beta is targeted for the end of 2026. Some tools are still being refined. The generative BI features, in particular, are a work in progress: working with small language models rather than frontier cloud services requires careful tuning.

## Why DuckDB Mattered

For Marco's requirements—local analytics, data wrangling, statistical preprocessing, portable SQL—DuckDB was the right choice. It runs in process. It handles complex analytical queries efficiently. It compiles to a WASM target and can be embedded in many languages. And it performs well enough that workflows that took minutes in Python became interactive at the second scale.

Ziran illustrates a category of applications that did not exist a few years ago: local, analytical applications that move from raw data to decision support without uploading to the cloud. It is a use case that starts with DuckDB's design philosophy and builds on it with visual interfaces and decision-intelligence workflows.

If you use DuckDB with Ziran or similar applications, we would like to hear from you, as would Marco. Ziran is available at [ziran.ai](https://www.ziran.ai/), and the first release is coming soon. For the latest updates and to try the alpha, follow Marco's development. If you use DuckDB and want to share your story, email [geertjan@ducklabs.com](mailto:geertjan@ducklabs.com).
