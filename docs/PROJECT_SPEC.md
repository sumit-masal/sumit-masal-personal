# Pop Culture Pulse
### Project Specification

**Tagline:** The internet's reaction to entertainment's biggest moments.

**Project type:** Data Engineering + Analytics Engineering + AI-powered data product

**Status:** In development  
**Repository:** `sumit-masal-personal` (temporary repository name)

---

## 1. Project Overview

Pop Culture Pulse is an interactive data product that explores how people pay attention to entertainment titles across the internet.

It will collect and process publicly available signals from sources such as Wikipedia, news publications and, subject to access permissions, Reddit.

Users will be able to compare movies, games and other entertainment titles, explore attention trends, understand media coverage, investigate community discussions and ask questions through an AI-powered analyst.

The objective is to build a complete, portfolio-grade data platform that demonstrates skills across data ingestion, data modelling, orchestration, analytics, application development and agentic AI.

## 2. Problem Statement

Entertainment popularity is discussed across many disconnected platforms.

Someone interested in a movie or game might want to understand:

- How has public interest changed over time?
- Which title is receiving more media coverage?
- What are people discussing about a particular title?
- How did attention change around a release or announcement?
- What events may explain a spike in interest?

These signals are scattered across different platforms and are not always directly comparable.

Pop Culture Pulse brings selected signals into one place, while preserving the context and limitations of each source.

## 3. Project Objectives

### Primary objectives

1. Build reliable API-based data ingestion pipelines.
2. Store raw data in structured, reproducible formats.
3. Develop analytical models using DuckDB and dbt.
4. Implement data quality checks and documentation.
5. Automate ingestion and transformation workflows.
6. Build an interactive Streamlit application.
7. Develop a tool-using AI analyst that retrieves evidence before answering questions.
8. Deploy a publicly accessible version of the application.

### Portfolio objectives

Demonstrate practical experience with:

- Python and REST APIs
- Data engineering principles
- SQL and analytical data modelling
- dbt and DuckDB
- Data quality and testing
- Git and GitHub
- Workflow automation
- Streamlit
- Agentic AI and tool calling
- Documentation and engineering decisions

## 4. Target Users

- Entertainment enthusiasts interested in trends.
- Movie and gaming communities.
- Content creators and researchers.
- Anyone curious about online attention and public discussion.

## 5. Core Product Features

### 5.1 Home — Current Pulse

A landing page showing:

- Featured entertainment titles.
- Recent attention trends.
- Notable changes in news coverage.
- Recently updated datasets.
- Links to detailed analysis.

### 5.2 Battle Arena — Title Comparison

The main feature of the application.

Users can:

- Select two entertainment titles.
- Choose a date range.
- Compare Wikipedia pageview trends.
- Compare news coverage volume.
- Explore notable changes and timelines.
- View individual source metrics.

The application must not combine unrelated metrics into an arbitrary popularity score.

### 5.3 Media Pulse — News Analysis

Explore news coverage associated with entertainment titles.

Features:

- Article search and discovery.
- News coverage timelines.
- Source and date filters.
- Article links and publication dates.
- Coverage tone where supported by the source.

### 5.4 Community Explorer

Explore public community discussions and recurring themes.

Potential features:

- Discussion search.
- Topic and keyword exploration.
- Community activity trends.
- Discussion summaries.

**Important:** Reddit integration is conditional on API access and applicable permissions. We will not scrape Reddit or bypass its access restrictions. If access is unavailable, this feature will offer permitted alternatives such as links to discussions.

### 5.5 Pulse Analyst — AI Assistant

A natural-language interface that answers questions using project data.

Example questions:

- How has interest in Dune changed over the past two weeks?
- Compare media attention for Avengers and Dune.
- What were the biggest news events surrounding GTA VI?
- What are the most discussed themes in the available community data?

The AI assistant should:

1. Understand the question.
2. Select appropriate data retrieval tools.
3. Retrieve relevant data.
4. Validate the retrieved results.
5. Generate an evidence-based response.
6. Show source links, dates and relevant caveats.

It must not invent statistics or answer analytical questions without retrieving supporting evidence.

## 6. Initial Data Sources

| Source | Intended use | Priority |
|---|---|---|
| Wikimedia Pageviews API | Daily Wikipedia attention trends | High |
| GDELT DOC 2.0 | News articles and coverage timelines | High |
| TMDB API | Title metadata, genres, release dates and posters | High |
| Reddit Data API | Community discussion analysis | Conditional |
| Google Trends | Additional search-interest context | Optional |

### Source considerations

- Wikimedia: Respect API usage guidance, rate limits and attribution requirements.
- GDELT: Implement request throttling, caching and retry handling.
- TMDB: Follow API terms and include the required attribution notice.
- Reddit: Obtain the necessary access and permissions before collecting or processing its content.
- Google Trends: Use official access or manually exported data where appropriate. Do not rely on unofficial scraping as a core dependency.

## 7. Technology Stack

| Layer | Technology |
|---|---|
| Programming | Python |
| API integration | Requests / HTTPX |
| Data validation | Pydantic |
| Data processing | Pandas / PyArrow |
| Storage | JSON and Parquet |
| Analytical warehouse | DuckDB |
| Transformation | dbt Core |
| Application | Streamlit |
| AI agent | Python tool-calling framework and LLM |
| Local model option | Ollama |
| Version control | Git and GitHub |
| Initial orchestration | GitHub Actions |
| Future orchestration | Apache Airflow |
| Future cloud warehouse | Snowflake |
| Deployment | Streamlit Community Cloud |

Technology choices may evolve through documented engineering decisions.

## 8. Proposed Data Architecture

**Source systems → Ingestion → Raw storage → Transformation → Analytics marts → Application and AI agent**

### Ingestion layer

Python connectors will:

- Retrieve data from APIs.
- Handle pagination.
- Validate API responses.
- Handle rate limits and retries.
- Record ingestion timestamps.
- Store source responses for reproducibility.

### Storage layer

Raw API responses and processed datasets will be stored separately.

Preferred formats:

- JSON for raw API responses where appropriate.
- Parquet for analytical datasets.

### Transformation layer

DuckDB and dbt will transform raw data into:

- Staging models.
- Intermediate models.
- Analytical marts.

### Application layer

Streamlit will consume curated analytical datasets rather than directly querying external APIs on every page load.

### Automation layer

GitHub Actions will initially schedule ingestion and transformation workflows. Airflow may be introduced later to demonstrate more advanced orchestration.

## 9. Initial Data Model Concepts

Potential raw datasets:

- `raw_wikipedia_pageviews`
- `raw_gdelt_articles`
- `raw_gdelt_timeline`
- `raw_tmdb_titles`
- `raw_reddit_posts` (conditional)

Potential staging models:

- `stg_pageviews`
- `stg_gdelt_articles`
- `stg_tmdb_titles`
- `stg_reddit_posts` (conditional)

Potential intermediate models:

- `int_title_mentions`
- `int_daily_title_attention`

Potential analytical marts:

- `mart_daily_interest`
- `mart_media_pulse`
- `mart_release_comparison`
- `mart_reddit_topics` (conditional)

These are initial proposals. Final model names, grain, keys and relationships will be documented in the data dictionary and architecture document.

## 10. Engineering Principles

The project should follow these principles:

1. **Reproducibility:** The same inputs and transformations should produce consistent outputs.
2. **Idempotency:** Re-running an ingestion job should not create unintended duplicate records.
3. **Data quality:** Validate schemas, uniqueness, nullability and business rules.
4. **Separation of concerns:** Keep ingestion, transformation, application and AI logic separate.
5. **Observability:** Record ingestion status, timestamps, row counts and failures.
6. **Source transparency:** Every metric should be traceable to its originating source.
7. **Responsible data usage:** Respect API terms, licensing, attribution and retention requirements.
8. **Security:** Never commit API keys, credentials or personal tokens.
9. **Documentation:** Record architecture and important technical decisions.
10. **Incremental development:** Build and test one functional layer at a time.

## 11. AI Agent Principles

Pulse Analyst must be a genuine tool-using agent.

Initial tools may include:

- `get_title_metadata`
- `get_pageview_trend`
- `compare_title_interest`
- `search_news`
- `get_news_timeline`
- `search_reddit_discussions` (conditional)

The agent should use allowlisted tools and validated parameters. It must not receive unrestricted access to execute arbitrary SQL or modify project data.

Responses should distinguish measured facts from interpretation and clearly communicate missing data or source limitations.

Third-party content must only be sent to an AI model when the relevant source permissions allow it.

## 12. MVP Scope

The first publicly deployable version should include:

- A functioning Streamlit application.
- At least two working data connectors.
- Raw data storage.
- DuckDB analytical storage.
- dbt staging and mart models.
- Data quality tests.
- A title comparison experience.
- News coverage exploration.
- A working AI analyst using approved data and tools.
- GitHub-based workflow automation.
- Public deployment and project documentation.

Reddit integration, Airflow and Snowflake are not mandatory MVP dependencies.

## 13. Out of Scope for Initial MVP

- A complex multi-agent architecture.
- A custom-trained language model.
- Unapproved scraping of third-party platforms.
- Real-time streaming infrastructure.
- An arbitrary combined entertainment popularity score.
- Expensive cloud infrastructure.
- Production-grade user accounts and authentication.

These can be reconsidered if a genuine need emerges.

## 14. Development Approach

The project will be built incrementally across six stages:

1. **Foundation:** Repository, environment, documentation and architecture.
2. **Ingestion:** API exploration, connectors, validation and raw storage.
3. **Data engineering:** DuckDB, dbt models, tests and documentation.
4. **Application:** Streamlit interface and analytical features.
5. **AI agent:** Data retrieval tools, model integration and evidence-based answers.
6. **Automation and launch:** GitHub Actions, testing, deployment and portfolio presentation.

The initial target is approximately 30 development sessions, with flexibility based on learning and implementation challenges.

## 15. Definition of Success

The project is successful when:

- A visitor can explore and compare entertainment titles.
- Metrics are supported by traceable source data.
- Data ingestion and transformations can be rerun reliably.
- dbt models and tests execute successfully.
- The AI analyst retrieves actual project data before answering.
- The public application is accessible and understandable.
- The GitHub repository documents the architecture, decisions and implementation.
- The project demonstrates practical engineering ability rather than just visual dashboard development.

---

**Project philosophy:** Build a useful product first, engineer it properly, and make every important technical decision explainable.