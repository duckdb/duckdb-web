---
layout: post
title: "From Spreadsheets to Decision Intelligence: Building Ziran ADI with DuckDB"
authors:
  - Marco Zara
  - Geertjan Wielenga
  - Tim Cox
thumb: "/images/blog/thumbs/local-analytics-without-a-database-server.svg"
image: "/images/blog/thumbs/local-analytics-without-a-database-server.png"
excerpt: "[Marco Zara](https://www.linkedin.com/in/marco-zara-7b852a89/) observed a gap between spreadsheet tools and expensive enterprise analytics platforms. He built [Ziran ADI](https://www.dataziran.com/), a desktop application that lets business analysts move from raw data to actionable decisions in a single interface. DuckDB provides the data preparation and statistical engine beneath the surface."
tag: case-study
---

> Quote
>
> I built this product because I feel that the classic analytic user is being left behind.
>
> — Marco Zara, creator of Ziran ADI
{: .quote-large}

## The Gap Between Tools

Marco worked at Fastweb, an Italian telecommunications company, when analytics software was expanding but still accessible. He saw how platforms and technologies such as [Alteryx](https://www.alteryx.com/) let business users run machine-learning models without writing code. Analysts could move beyond spreadsheets without becoming data engineers.

That changed. Licensing became prohibitively expensive. Companies centralized around platforms like Databricks, designed for data engineering teams. The gap between spreadsheets and enterprise platforms widened. **"The market went back by ten years for a lot of users,"** Marco says. Business analysts who needed to explore data, test ideas, and explain results to management had fewer tools and fewer choices.

At the same time, new technologies were opening up. DuckDB emerged as a lightweight analytical engine, while Cloud platforms specialized in infrastructure. And enterprise software increasingly required server deployment. Marco saw an opening. He set out to build a tool that would bridge the gap again.

## Building With AI Assistance

Marco is a business analyst and data science consultant. He is not a software engineer. Rather than learn to build an application from scratch from the ground up, he asked an AI system to act as his software architect. He provided a detailed requirements list: local analytics with a visual interface, machine-learning support, the ability to generate portable SQL, and all of it free, running offline.

The AI came back with DuckDB for the analytical engine, and it turned out to be the right call.

Over ten months, working in his free time, Marco developed Ziran ADI. AI handled most of the coding. Marco tested each piece, wrote acceptance criteria, and decided what was acceptable. **"AI did the coding, of course,"** he says. **"I'm doing the testing and the protocols where I decide what's good and what is not."** The result is a Windows desktop application that remains under active development.

Marco found DuckDB this way, not through a database forum or a technical blog post, but because an AI system picked it for him when he described what he needed.

## The Architecture

Ziran uses DuckDB for data preparation and statistical computation. Python handles machine learning and causal-analysis workflows. Small language models, run locally through [LM Studio](https://lmstudio.ai/), provide explanations and suggestions without uploading data to the Cloud.

The Assisted Modeling Wizard configures an AutoML training run without requiring the user to write any code.

<div style="border: 1px solid #000; padding: 8px; display: inline-block; margin-top: 20px;">
  <a href="https://www.dataziran.com/" target="_blank">
    <img src="/images/blog/ziran-adi-duckdb/automl-modeling-wizard.png" alt="Ziran ADI's Assisted Modeling Wizard, configuring a FLAML AutoML training run with a time budget, train/test split, and optimization metric" style="display: block; max-width: 100%;">
  </a>
</div>
<p style="margin: 8px 0 0 0; font-size: 0.9em; text-align: center;"><a href="https://www.dataziran.com/" target="_blank" style="text-decoration: none;">Ziran ADI's Assisted Modeling Wizard, configuring a FLAML AutoML training run</a></p>

Data flows in from local files, databases via ODBC, PostgreSQL, MySQL, or cloud storage. DuckDB executes SQL, handles data wrangling, and computes statistics. Where Python is needed, for machine-learning feature engineering or causal discovery, it takes over. When a suggestion or explanation is useful, the local language model turns deterministic computations into natural language.

The key design choice is this separation: **"DuckDB does the descriptive statistics and feeds it to the model,"** Marco explains, **"and the model transforms this into natural-language suggestions."** The user sees guidance, not a black box. Generated SQL is visible, auditable, and portable. Workflow steps can be inspected. Local language-model inference is a tool for explanation, not decision-making.

A Gen-BI dashboard pairs KPI tiles and charts with an AI-generated narrative that explains what the numbers mean.

<div style="border: 1px solid #000; padding: 8px; display: inline-block; margin-top: 20px;">
  <a href="https://www.dataziran.com/" target="_blank">
    <img src="/images/blog/ziran-adi-duckdb/gen-bi-dashboard-storyteller.png" alt="Ziran ADI's Gen-BI dashboard with KPI tiles and charts alongside an AI-generated Data Storyteller narrative summarizing revenue, profit margin by category, and the impact of discounting" style="display: block; max-width: 100%;">
  </a>
</div>
<p style="margin: 8px 0 0 0; font-size: 0.9em; text-align: center;"><a href="https://www.dataziran.com/" target="_blank" style="text-decoration: none;">Ziran ADI's Gen-BI dashboard with an AI-generated Data Storyteller narrative</a></p>

The visual workflow builder joins several source tables and shows the exact DuckDB SQL each step generates.

<div style="border: 1px solid #000; padding: 8px; display: inline-block; margin-top: 20px;">
  <a href="https://www.dataziran.com/" target="_blank">
    <img src="/images/blog/ziran-adi-duckdb/visual-workflow-sql-lineage.png" alt="Ziran ADI's visual workflow builder, joining several source tables into a Formula step whose configuration panel shows the equivalent DuckDB SQL it generates" style="display: block; max-width: 100%;">
  </a>
</div>
<p style="margin: 8px 0 0 0; font-size: 0.9em; text-align: center;"><a href="https://www.dataziran.com/" target="_blank" style="text-decoration: none;">Ziran ADI's visual workflow builder, showing the DuckDB SQL it generates</a></p>

The visual interface offers more than 100 tools, including data connectors, preparation workflows, exploratory analysis, model building, and decision-support features. It draws inspiration from the approachability of similar tools: formulas are guided, visual nodes represent SQL operations, and Excel users can recognize the pattern. **"The workflows are, of course, based on DuckDB SQL,"** Marco says. **"They use the [DuckDB query optimizer](https://duckdb.org/2024/11/14/optimizers), significantly improving performance further, and they are fully guided."**

## The Use Case: Statistical Triage in Decision Analysis

The strongest engineering example is what Marco calls "statistical triage in causal discovery". When a business analyst wants to understand what causes an outcome, such as customer churn, they can build a statistical model to explore relationships in the data. That exploration requires testing many candidate variables and relationships, which is computationally intensive.

An earlier Python-only implementation of this workflow took several minutes. With DuckDB handling the statistical preprocessing, Marco reports the same workflow now takes seconds. DuckDB's vectorized execution and optimized group-by operations make the difference.

The Decision Lab classifies customers into uplift quadrants and lets an analyst ask the assistant to explain a result, such as an E-Value, in plain language.

<div style="border: 1px solid #000; padding: 8px; display: inline-block; margin-top: 20px;">
  <a href="https://www.dataziran.com/" target="_blank">
    <img src="/images/blog/ziran-adi-duckdb/decision-lab-uplift-quadrants.png" alt="Ziran ADI's Decision Lab showing targeting policy rules and uplift quadrants that classify customers as Responders, Averse, Insensitive-Positive, or Insensitive-Negative, with the Zeta Assistant explaining an E-Value" style="display: block; max-width: 100%;">
  </a>
</div>
<p style="margin: 8px 0 0 0; font-size: 0.9em; text-align: center;"><a href="https://www.dataziran.com/" target="_blank" style="text-decoration: none;">Ziran ADI's Decision Lab, classifying customers into uplift quadrants</a></p>

That speedup enables a different workflow. **"This used to run using Python in several minutes,"** Marco says. **"With DuckDB, it takes seconds."** When an analyst can test hypotheses in seconds instead of waiting minutes, they can simply try more of them.

The causal analysis itself still requires human judgment. The statistical hypotheses must be validated. The choice of variables and the assumptions behind the model are important and require human judgement. But DuckDB's performance means those decisions can be made interactively, with feedback, rather than in batch.

## From Local to Portable

Ziran generates portable SQL and Python. If an idea that starts in Ziran proves valuable, the SQL can be exported, reviewed, and executed elsewhere. It can be migrated to Databricks, to a data warehouse, or to a production pipeline. The local exploration becomes the prototype for production work.

That is Marco's intended workflow: local experimentation, and then portability if the idea justifies it. **"You can push it to production via SQL or Python,"** he says. **"If you need to scale, there are ways to scale."**

The user remains in control throughout. They build workflows visually, they inspect the SQL, they can export and audit each step. They can explain what the tool did to colleagues who may not be technical. And if they need to move the work outside the application, the SQL and Python exports preserve the logic.

## The Business Model

Marco is releasing Ziran as a free Windows desktop application, distributed through the Windows Store. He envisions revenue from support, training, and customization, following a model similar to free and open-source software. **"My aim is not to sell software,"** he says. **"What I think is going to be a revenue creator is support, with training and support on one side, and customization on the other side."**

He is deliberately avoiding a server offering, both for philosophical reasons and because he does not consider himself ready to build a sufficiently secure server infrastructure. Local execution is intentional. It keeps data and processing on the user's machine. It removes dependencies on Cloud infrastructure. And it aligns with DuckDB's design as an embedded analytical engine.

Ziran's open beta is now available. Some tools are still being refined, and the generative BI features in particular are a work in progress: working with small language models rather than frontier Cloud services requires careful tuning.

## The DuckDB Fit

For Marco's requirements, which include local analytics, data wrangling, statistical preprocessing, portable SQL, DuckDB was the right choice. It runs in process. It handles complex analytical queries efficiently. It compiles to a WASM target and can be embedded in many languages. And it performs well enough that workflows that took minutes in Python became interactive at the second scale.

Ziran puts a visual, guided interface on top of that engine, so a business analyst can go from raw data to a decision without anything leaving their machine.

If you use DuckDB with Ziran or similar applications, we would like to hear from you, as would Marco. Ziran ADI's open beta is available now at [dataziran.com](https://www.dataziran.com/).

## Further Reading

* [Ziran ADI](https://www.dataziran.com/)
* [DuckDB WASM documentation]({% link docs/2.0/clients/wasm/overview.md %})
* [DuckDB Python Client documentation]({% link docs/2.0/clients/python/overview.md %})
* [DuckDB SQL Introduction]({% link docs/2.0/sql/introduction.md %})
* [DuckDB query optimizer](https://duckdb.org/2024/11/14/optimizers)

We would like to thank Marco for the conversation. If you are using DuckDB and would like to share your story, reach out to us at [geertjan@ducklabs.com](mailto:geertjan@ducklabs.com).
