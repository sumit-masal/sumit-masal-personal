# Pop Culture Pulse
## Engineering Decisions Log

**Document version:** 1.0  
**Status:** Active  
**Last updated:** November 2026

---

## 1. Purpose

This document records important technical and architectural decisions made during the development of Pop Culture Pulse.

For every major decision, we document:

- Context: What problem are we solving?
- Decision: What are we choosing?
- Alternatives: What else could we use?
- Reasoning: Why is this the preferred option?
- Trade-offs: What are the limitations?
- Revisit conditions: When should we reconsider?

The purpose is to make the project explainable, maintainable and easy to evolve.

---

## ADR-001: Use Python for Data Ingestion

**Status:** Accepted

### Context
We need to collect data from multiple external APIs and handle different response structures, pagination and rate limits.

### Decision
Use Python as the primary ingestion language.

### Alternatives
- Java
- Node.js
- Scala

### Reasoning
- Strong ecosystem for API integration.
- Excellent support for data processing.
- Easy integration with DuckDB and dbt.
- Suitable for AI agent development.
- Widely used in modern data engineering.

### Trade-offs
Python may require more careful optimization for high-throughput workloads than compiled languages.

### Revisit when
The workload requires significantly higher throughput or specialized distributed processing.

---

## ADR-002: Use DuckDB as the Initial Analytical Warehouse

**Status:** Accepted

### Context
We need an analytical database for local development and a publicly demonstrable project without incurring unnecessary cloud costs.

### Decision
Use DuckDB initially.

### Alternatives
- Snowflake
- PostgreSQL
- BigQuery
- SQLite

### Reasoning
- Free and lightweight.
- Excellent analytical SQL performance.
- Reads Parquet directly.
- Integrates with dbt.
- No database server required for local development.
- Easy to reproduce and demonstrate.

### Trade-offs
DuckDB is not a direct replacement for a managed cloud data warehouse in multi-user production environments.

### Revisit when
The project needs concurrent users, centralized cloud storage or a managed enterprise warehouse.

Potential extension: Snowflake.

---

## ADR-003: Use Parquet for Analytical Data Storage

**Status:** Accepted

### Context
The project will collect historical datasets and perform repeated analytical queries.

### Decision
Use Parquet for normalized analytical datasets.

Retain raw JSON responses where preserving the original API payload is valuable.

### Alternatives
- CSV
- JSON
- Avro
- ORC

### Reasoning
- Columnar storage.
- Efficient analytical reads.
- Compression.
- Schema and data type support.
- Direct compatibility with DuckDB.
- Better for larger analytical datasets than repeatedly parsing CSV.

### Trade-offs
Parquet is less convenient for manual inspection and individual record editing than CSV or JSON.

### Revisit when
A centralized data lake or additional streaming/storage requirements justify another format.

---

## ADR-004: Use dbt Core for Transformations

**Status:** Accepted

### Context
We need structured, testable SQL transformations with lineage and documentation.

### Decision
Use dbt Core with the DuckDB adapter.

### Alternatives
- Python-only transformations.
- SQL scripts executed manually.
- Spark SQL.
- Managed dbt platforms.

### Reasoning
- SQL-first transformation workflow.
- Modular models.
- Dependency management.
- Built-in testing.
- Documentation generation.
- Good alignment with Analytics Engineering practices.

### Trade-offs
dbt is primarily a transformation framework, not an ingestion or orchestration solution.

### Revisit when
Transformation complexity or execution scale requires a different engine.

---

## ADR-005: Use Streamlit for the Application

**Status:** Accepted

### Context
We need an interactive interface for exploring data without spending excessive time on frontend development.

### Decision
Use Streamlit.

### Alternatives
- React.
- Next.js.
- Flask.
- FastAPI with a separate frontend.

### Reasoning
- Python-native development.
- Fast prototyping.
- Native support for charts, tables and filters.
- Easy integration with analytical datasets.
- Suitable for a portfolio product.

### Trade-offs
Less frontend design flexibility than a dedicated frontend framework.

### Revisit when
The product requires advanced frontend interactions, user management or a more complex public-facing interface.

---

## ADR-006: Use GitHub Actions Before Apache Airflow

**Status:** Accepted

### Context
We need automated ingestion and transformation workflows.

### Decision
Start with GitHub Actions.

Introduce Apache Airflow when workflow complexity justifies it.

### Alternatives
- Apache Airflow from day one.
- Prefect.
- Dagster.
- Manual execution.

### Reasoning
- Already integrated with GitHub.
- Minimal initial infrastructure.
- Suitable for scheduled jobs.
- Supports automated testing and deployment.
- Keeps the initial project manageable.

### Trade-offs
GitHub Actions is not a complete replacement for a dedicated data orchestration platform.

### Revisit when
We need complex DAG dependencies, backfills, advanced scheduling, task-level monitoring or richer orchestration.

---

## ADR-007: Use Ollama for Local AI Development

**Status:** Accepted, subject to model evaluation

### Context
We want to build an AI agent that can query analytical data without incurring unnecessary API costs during development.

### Decision
Evaluate Ollama with a suitable local language model.

### Alternatives
- OpenAI API.
- Anthropic API.
- Gemini API.
- Other local model runtimes.

### Reasoning
- Local model execution.
- No per-request hosted API charge.
- Suitable for experimenting with tool calling.
- Allows development without transmitting data to an external model provider.

### Trade-offs
- Hardware-dependent performance.
- Tool-calling quality varies by model.
- Local inference cannot directly power the public Streamlit deployment without additional infrastructure.

### Revisit when
Model quality, hardware constraints or public deployment requirements justify a hosted model.

---

## ADR-008: Use Source-Specific Attention Metrics

**Status:** Accepted

### Context
The application compares entertainment titles using different sources.

### Decision
Display source-specific measurements rather than inventing a universal popularity score.

### Alternatives
- One combined hype score.
- Weighted average across sources.
- Ranking titles based on an arbitrary formula.

### Reasoning
Wikipedia pageviews, news coverage and community discussions measure different forms of activity.

Combining them without a validated methodology could create misleading conclusions.

### Trade-offs
The user must interpret multiple indicators instead of relying on a single ranking.

### Revisit when
We have sufficient historical evidence and a defensible normalization methodology to evaluate a composite metric.

---

## ADR-009: Make Reddit Integration Conditional

**Status:** Accepted

### Context
Community discussion data could improve the product, but Reddit imposes API access and content usage restrictions.

### Decision
Keep Reddit out of the critical path until access and processing permissions are confirmed.

### Alternatives
- Scraping public Reddit pages.
- Using unofficial third-party APIs.
- Making Reddit mandatory for the MVP.

### Reasoning
- Reduces legal and operational uncertainty.
- Avoids building around an unreliable data source.
- Allows the core product to function independently.

### Trade-offs
Community Explorer may initially have limited functionality.

### Revisit when
Required API access and permissions are confirmed.

---

## ADR-010: Use GitHub as the Source of Truth

**Status:** Accepted

### Context
The project will use ChatGPT, Claude and local VS Code during development.

We need a consistent place for code and technical documentation.

### Decision
GitHub will be the authoritative source for project files and implementation history.

### Reasoning
- Version control.
- Change history.
- Collaboration.
- Issue tracking.
- Portfolio visibility.
- Easy integration with CI/CD.

### Trade-offs
AI-generated suggestions must be reviewed and committed deliberately rather than treated as authoritative changes.

### Revisit when
No immediate change anticipated.

---

## 3. Future Decisions

The following decisions are intentionally deferred:

| Topic | Current approach | Revisit condition |
|---|---|---|
| Cloud warehouse | DuckDB | Managed cloud analytics needed |
| Object storage | Local files | Shared cloud storage needed |
| Orchestration | GitHub Actions | Complex DAGs needed |
| Containerization | Not initially required | Reproducible deployment needs |
| AI hosting | Local model | Public agent functionality |
| Community data | Conditional | Permissions confirmed |
| Streaming | Not in MVP | Genuine real-time requirement |

---

## 4. Decision Review Process

Whenever a major technology or architectural decision changes:

1. Identify the problem.
2. Research viable alternatives.
3. Compare cost, complexity and benefits.
4. Select the preferred approach.
5. Document trade-offs.
6. Update the relevant architecture documentation.

Do not introduce technologies merely to make the technology stack look impressive.

---

**Engineering principle:** Every technology should solve a real problem, and every important technical decision should be explainable.