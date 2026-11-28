# Pop Culture Pulse
## System Architecture

**Document version:** 1.0  
**Status:** Initial design  
**Last updated:** November 2026

---

## 1. Architecture Overview

Pop Culture Pulse follows a modular data engineering architecture.

The system separates data collection, storage, transformation, analytics and application delivery. This makes individual components easier to test, maintain and extend.

### High-level architecture

```text
                 EXTERNAL DATA SOURCES
       ┌────────────┬────────────┬────────────┐
       │ Wikimedia  │   GDELT    │    TMDB    │
       │ Pageviews  │  News API  │  Metadata  │
       └─────┬──────┴─────┬──────┴─────┬──────┘
             │            │            │
             └────────────┼────────────┘
                          ▼
                PYTHON INGESTION LAYER
          ┌──────────────────────────────┐
          │ API connectors               │
          │ Pagination and rate limiting │
          │ Response validation          │
          │ Retry and error handling     │
          └──────────────┬───────────────┘
                         ▼
                   RAW STORAGE
          ┌──────────────────────────────┐
          │ JSON responses               │
          │ Parquet datasets             │
          │ Ingestion metadata           │
          └──────────────┬───────────────┘
                         ▼
                ANALYTICAL WAREHOUSE
                       DuckDB
                         │
                         ▼
                    dbt CORE
          ┌──────────────────────────────┐
          │ Staging models               │
          │ Intermediate models          │
          │ Analytical marts             │
          │ Data quality tests           │
          └──────────────┬───────────────┘
                         ▼
                 CURATED DATA LAYER
          ┌──────────────────────────────┐
          │ Daily interest                │
          │ Media pulse                   │
          │ Release comparisons           │
          └──────────────┬───────────────┘
                         │
              ┌──────────┴──────────┐
              ▼                     ▼
        STREAMLIT APP          PULSE ANALYST
        User interface         AI agent
        Charts and filters     Tool calling
        Comparisons            Evidence retrieval
              │                     │
              └──────────┬──────────┘
                         ▼
                   END USERS
```

GitHub Actions will initially orchestrate ingestion and transformation workflows. Deployment will be handled separately through Streamlit Community Cloud.

---

## 2. Data Source Layer

The application will initially integrate three primary data sources.

### 2.1 Wikimedia Pageviews API

**Purpose:** Measure attention through Wikipedia article pageviews.

Expected data:

- Article title.
- Project/language.
- Date.
- View count.
- Access method.
- User agent category where available.

Expected grain: One record per article, project, access method and date.

This will be one of the primary signals for comparing attention trends.

### 2.2 GDELT

**Purpose:** Explore news coverage and media attention.

Expected data:

- Article URL.
- Article title.
- Publication timestamp.
- Source domain.
- Search query or matched title.
- Available tone or coverage metadata.

Expected grain: One record per article and ingestion observation, with duplicate handling based on a stable article identifier or normalized URL.

GDELT timeline results will be stored separately from article-level results because they represent aggregated observations rather than individual articles.

### 2.3 TMDB API

**Purpose:** Maintain entertainment title metadata.

Expected data:

- TMDB ID.
- Title.
- Original title.
- Media type.
- Release date.
- Genre.
- Poster path.
- Overview.

Expected grain: One current metadata record per TMDB title and media type, with historical snapshots added only if needed.

### 2.4 Conditional data sources

Reddit may be introduced after obtaining appropriate API access and permissions.

Google Trends may be introduced as an optional supplementary source.

Neither will be required for the initial architecture to function.

---

## 3. Python Ingestion Layer

Python is responsible for communicating with external APIs and persisting the responses.

Each source will have an independent connector.

Proposed structure:

```text
ingestion/
│
├── common/
│   ├── api_client.py
│   ├── retry.py
│   ├── logger.py
│   └── validators.py
│
├── wikipedia/
│   └── connector.py
│
├── gdelt/
│   └── connector.py
│
└── tmdb/
    └── connector.py
```

### Responsibilities

1. Make API requests.
2. Handle pagination where required.
3. Implement source-specific rate limiting.
4. Retry transient failures.
5. Validate response structures.
6. Normalize API responses into predictable records.
7. Persist raw responses.
8. Record ingestion metadata.

### Engineering considerations

**Idempotency**

Re-running an ingestion job should not create unintended duplicate records.

**Retries**

Transient failures should be retried with exponential backoff and appropriate handling of rate-limit responses.

**Logging**

Every run should record its start time, end time, status, source and relevant record counts.

**Configuration**

API credentials and configuration must be externalized. Credentials must never be committed to GitHub.

---

## 4. Storage Architecture

The initial implementation will use local files and DuckDB.

### 4.1 Raw storage

Raw storage preserves source responses and provides a reproducible record of what was collected.

Proposed layout:

```text
data/
│
└── raw/
    ├── wikipedia/
    │   └── pageviews/
    │
    ├── gdelt/
    │   ├── articles/
    │   └── timeline/
    │
    └── tmdb/
        └── titles/
```

Raw JSON will be used where preserving the original response is valuable.

Parquet will be used for normalized analytical datasets.

### 4.2 Processed storage

```text
data/
│
└── processed/
    ├── wikipedia/
    ├── gdelt/
    └── tmdb/
```

This layer contains validated and normalized datasets ready for analytical processing.

### 4.3 DuckDB

DuckDB will serve as the initial analytical warehouse.

Responsibilities:

- Read and query Parquet files.
- Store analytical tables and views.
- Support dbt transformations.
- Provide data to Streamlit and AI retrieval tools.

The database file will be stored locally during development.

We will avoid committing large raw datasets or local database files to GitHub.

---

## 5. dbt Transformation Architecture

dbt will transform the source datasets into reusable analytical models.

The models will follow three primary layers.

### 5.1 Staging layer

Purpose: Standardize individual source datasets.

Examples:

- `stg_wikipedia__pageviews`
- `stg_gdelt__articles`
- `stg_gdelt__timeline`
- `stg_tmdb__titles`

Responsibilities:

- Consistent column naming.
- Data type casting.
- Timestamp standardization.
- Basic null handling.
- Source-specific cleanup.

### 5.2 Intermediate layer

Purpose: Apply reusable business logic across source datasets.

Examples:

- `int_title_mentions`
- `int_daily_title_attention`
- `int_title_metadata_enriched`

Responsibilities:

- Matching articles to entertainment titles.
- Standardizing title identifiers.
- Aggregating observations.
- Handling duplicate records.
- Preparing data for analytical marts.

### 5.3 Mart layer

Purpose: Provide analytics-ready datasets to the application.

Examples:

- `mart_daily_interest`
- `mart_media_pulse`
- `mart_release_comparison`

Each mart must have a clearly documented grain and metric definition.

### Important modelling principle

Wikipedia pageviews and GDELT news coverage measure different things.

They must remain separate metrics.

We may display them together in the same comparison experience, but we must not imply that their values are directly equivalent.

---

## 6. Analytics and Data Quality

The dbt layer will include tests such as:

| Test | Purpose |
|---|---|
| Unique | Prevent duplicate primary keys |
| Not null | Ensure required fields exist |
| Accepted values | Validate known categories |
| Relationships | Validate foreign key relationships |
| Freshness | Identify stale source data |
| Custom tests | Validate business-specific rules |

Additional operational metadata:

- Ingestion run ID.
- Source name.
- Start timestamp.
- End timestamp.
- Execution status.
- Records fetched.
- Records written.
- Error details.

This information will support troubleshooting and operational visibility.

---

## 7. Orchestration Architecture

### Initial approach: GitHub Actions

GitHub Actions will initially execute:

1. Python ingestion scripts.
2. Data validation.
3. dbt transformations.
4. Data quality tests.
5. Build and deployment checks.

Workflows will be defined under:

```text
.github/
└── workflows/
```

We will initially use scheduled and manually triggered workflows.

### Future approach: Apache Airflow

Airflow may replace or supplement GitHub Actions when the project has enough pipeline complexity to justify it.

Potential DAG:

```text
START
  |
  ▼
Fetch TMDB metadata
  |
  ▼
Fetch Wikipedia pageviews
  |
  ▼
Fetch GDELT articles
  |
  ▼
Validate raw data
  |
  ▼
Load analytical datasets
  |
  ▼
Run dbt models
  |
  ▼
Run dbt tests
  |
  ▼
Publish curated data
  |
  ▼
END
```

Dependencies, retries, task status and execution history will be managed by the orchestrator.

---

## 8. Streamlit Application Architecture

Streamlit will provide the user-facing experience.

Proposed structure:

```text
app/
│
├── Home.py
├── pages/
│   ├── 1_Battle_Arena.py
│   ├── 2_Media_Pulse.py
│   ├── 3_Community_Explorer.py
│   └── 4_Ask_Pulse_Analyst.py
│
├── components/
├── services/
└── utils/
```

### Application responsibilities

- Display curated data.
- Provide title selection.
- Apply date and source filters.
- Display comparison charts.
- Present article links and source references.
- Communicate with the AI agent.

The application should consume curated datasets instead of making unnecessary external API requests whenever a user opens a page.

Caching will be used where appropriate.

---

## 9. Pulse Analyst — AI Agent Architecture

Pulse Analyst will be a tool-using AI agent.

It will retrieve data through controlled Python functions.

### Proposed flow

```text
USER QUESTION
      |
      ▼
LLM INTERPRETS QUESTION
      |
      ▼
SELECT APPROPRIATE TOOL
      |
      ▼
EXECUTE PYTHON DATA TOOL
      |
      ▼
RETRIEVE CURATED DATA
      |
      ▼
VALIDATE RESULTS
      |
      ▼
GENERATE EVIDENCE-BASED RESPONSE
      |
      ▼
DISPLAY SOURCES AND CAVEATS
```

### Initial tools

| Tool | Responsibility |
|---|---|
| `get_title_metadata` | Retrieve entertainment metadata |
| `get_pageview_trend` | Retrieve pageview trends |
| `compare_title_interest` | Compare title attention |
| `search_news` | Search available news records |
| `get_news_timeline` | Retrieve news coverage trends |
| `search_reddit_discussions` | Retrieve permitted discussion data |

### Agent design principles

- Use structured tool parameters.
- Validate inputs and outputs.
- Restrict tools to approved operations.
- Avoid unrestricted SQL execution.
- Return source URLs and dates.
- Clearly communicate data limitations.
- Do not invent unavailable metrics.

### Model strategy

Local development may use Ollama with a suitable open model.

A hosted model may be considered for public deployment, subject to API costs, availability and data-source permissions.

The public application must continue to work when the AI service is unavailable.

---

## 10. Deployment Architecture

### Development environment

- Windows.
- VS Code.
- Local Python virtual environment.
- Local DuckDB database.
- Git and GitHub.

### Public deployment

- GitHub: source code and version control.
- GitHub Actions: scheduled workflows and testing.
- Streamlit Community Cloud: application hosting.

### Important deployment consideration

Local Ollama cannot simply be accessed by a publicly hosted Streamlit application.

Therefore, we will keep local model integration separate from the public application.

The deployed version may use a hosted model API or a restricted demo mode backed by precomputed data.

---

## 11. Security and Reliability

The system must follow these rules:

1. Store API credentials in environment variables or deployment secrets.
2. Include `.env` in `.gitignore`.
3. Never expose API keys in application code or logs.
4. Validate external API responses.
5. Use retries and rate limits.
6. Keep source-specific retention and deletion policies.
7. Respect third-party API terms and attribution requirements.
8. Avoid storing unnecessary user information.
9. Make the application resilient to unavailable external services.
10. Keep the AI agent's tool access restricted.

---

## 12. Future Architecture Extensions

These are potential improvements, not initial dependencies.

| Technology | Potential role |
|---|---|
| Apache Airflow | Advanced pipeline orchestration |
| Snowflake | Cloud data warehouse |
| AWS S3 | Centralized object storage |
| AWS | Cloud infrastructure and deployment |
| Docker | Reproducible environments |
| CI/CD enhancements | Automated deployment and quality gates |
| Monitoring | Pipeline health and operational visibility |

Each addition should solve a real architectural problem or demonstrate a meaningful engineering capability.

---

## 13. Architecture Evolution

We will build the architecture in stages:

**Phase 1 — Local MVP**

Python, local files, DuckDB, dbt and Streamlit.

**Phase 2 — Automated data platform**

GitHub Actions, automated testing, repeatable ingestion and deployment.

**Phase 3 — Agentic analytics**

Pulse Analyst, structured tools and evidence-based responses.

**Phase 4 — Advanced engineering**

Airflow, Snowflake and cloud infrastructure where justified.

---

**Architecture principle:** Keep the initial system simple enough to build and understand, but modular enough to evolve into a production-style data platform.