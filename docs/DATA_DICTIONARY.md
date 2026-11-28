# Pop Culture Pulse
## Data Dictionary

**Document version:** 1.0  
**Status:** Initial design

---

## 1. Purpose

This document defines the datasets, fields, grains, keys, relationships and metric definitions used by Pop Culture Pulse.

It acts as a common reference for:

- Python ingestion developers.
- dbt transformation developers.
- Streamlit application developers.
- Pulse Analyst AI tools.
- Anyone reviewing or extending the project.

Definitions may evolve as we inspect real API responses.

## 2. Core Data Modelling Principles

### 2.1 Grain

Grain defines what one row in a dataset represents.

Every table must have a clearly documented grain.

Examples:

- One Wikipedia article's pageviews for one date.
- One individual news article.
- One entertainment title.

### 2.2 Primary keys

Every analytical model should have a stable unique identifier or documented composite key.

### 2.3 Source traceability

Analytical records should retain enough information to identify their originating source and, where applicable, link back to the original record.

### 2.4 Timestamp standardization

- Store timestamps in UTC wherever the source provides sufficient precision.
- Store date-only observations as dates.
- Preserve original source timestamps when timezone interpretation is uncertain.

### 2.5 Metric separation

Do not combine metrics from different platforms into a single score without a defensible methodology.

---

## 3. Core Dimensions

### 3.1 dim_titles

**Purpose:** Central reference for entertainment titles.

**Grain:** One record per title and media type.

| Column | Data type | Description |
|---|---|---|
| title_id | VARCHAR | Internal stable title identifier |
| tmdb_id | BIGINT | TMDB identifier, when available |
| title_name | VARCHAR | Display title |
| original_title | VARCHAR | Original title |
| media_type | VARCHAR | Movie, TV, game, etc. |
| release_date | DATE | Release date |
| genre | VARCHAR | Genre information |
| wikipedia_article | VARCHAR | Matched Wikipedia article title |
| created_at | TIMESTAMP | Record creation time |
| updated_at | TIMESTAMP | Last update time |

**Primary key:** `title_id`

**Business rule:** The internal title identifier remains stable even if the display title changes.

---

### 3.2 dim_date

**Purpose:** Standard date dimension for analytical reporting.

**Grain:** One record per calendar date.

| Column | Data type | Description |
|---|---|---|
| date_key | INTEGER | Date key in YYYYMMDD format |
| full_date | DATE | Calendar date |
| year | INTEGER | Calendar year |
| quarter | INTEGER | Calendar quarter |
| month | INTEGER | Calendar month |
| month_name | VARCHAR | Month name |
| week | INTEGER | Week number |
| day | INTEGER | Day of month |
| day_name | VARCHAR | Day name |

**Primary key:** `date_key`

---

### 3.3 dim_source

**Purpose:** Maintain source system information.

**Grain:** One record per data source.

| Column | Data type | Description |
|---|---|---|
| source_id | VARCHAR | Internal source identifier |
| source_name | VARCHAR | Source name |
| source_type | VARCHAR | Pageviews, news, metadata, community |
| source_url | VARCHAR | Official source/API URL |
| attribution_required | BOOLEAN | Whether attribution is required |
| is_active | BOOLEAN | Whether the connector is active |

**Primary key:** `source_id`

---

## 4. Raw Datasets

Raw datasets preserve source information before analytical transformations.

### 4.1 raw_wikipedia_pageviews

**Purpose:** Preserve Wikipedia Pageviews API observations.

**Grain:** One source observation per article, project, access method, agent category and date.

| Column | Data type | Description |
|---|---|---|
| article | VARCHAR | Wikipedia article title |
| project | VARCHAR | Wikipedia project/language |
| access | VARCHAR | Access platform |
| agent | VARCHAR | Agent category |
| timestamp | VARCHAR | Source reporting timestamp |
| views | BIGINT | Number of pageviews |
| ingested_at | TIMESTAMP | Ingestion timestamp |
| ingestion_run_id | VARCHAR | Ingestion run identifier |

**Natural key:** `project + article + access + agent + timestamp`

**Important:** Preserve the original article identifier and source timestamp.

---

### 4.2 raw_gdelt_articles

**Purpose:** Preserve individual news article observations.

**Grain:** One observed news article per ingestion observation.

| Column | Data type | Description |
|---|---|---|
| article_url | VARCHAR | Original article URL |
| article_title | VARCHAR | Article headline |
| source_domain | VARCHAR | Publishing domain |
| published_at | TIMESTAMP | Publication timestamp |
| matched_title_id | VARCHAR | Matched entertainment title |
| query_term | VARCHAR | Search term used |
| source_country | VARCHAR | Available country information |
| tone | DOUBLE | Source-provided tone where available |
| ingested_at | TIMESTAMP | Ingestion timestamp |
| ingestion_run_id | VARCHAR | Ingestion run identifier |

**Deduplication candidate:** Normalized article URL.

**Important:** An article may mention multiple entertainment titles. Title matching should therefore be represented carefully rather than assuming every article belongs to only one title.

---

### 4.3 raw_gdelt_timeline

**Purpose:** Preserve aggregated GDELT timeline observations.

**Grain:** One timeline observation per query, time bucket and returned series.

| Column | Data type | Description |
|---|---|---|
| query_term | VARCHAR | Search query |
| bucket_timestamp | TIMESTAMP | Timeline bucket |
| series_name | VARCHAR | Returned series/category |
| value | DOUBLE | Source-provided value |
| ingested_at | TIMESTAMP | Ingestion timestamp |
| ingestion_run_id | VARCHAR | Ingestion run identifier |

**Important:** Timeline values must retain their source-defined meaning and must not automatically be interpreted as raw article counts.

---

### 4.4 raw_tmdb_titles

**Purpose:** Preserve TMDB title metadata responses.

**Grain:** One metadata observation per TMDB title and ingestion run.

| Column | Data type | Description |
|---|---|---|
| tmdb_id | BIGINT | TMDB title identifier |
| media_type | VARCHAR | Movie or TV |
| title | VARCHAR | Display title |
| original_title | VARCHAR | Original title |
| release_date | DATE | Release date |
| overview | VARCHAR | Description |
| genre_ids | VARCHAR | Genre identifiers |
| poster_path | VARCHAR | Poster path |
| ingested_at | TIMESTAMP | Ingestion timestamp |
| ingestion_run_id | VARCHAR | Ingestion run identifier |

**Natural key:** `tmdb_id + media_type`

---

### 4.5 raw_reddit_posts (Conditional)

**Purpose:** Preserve permitted community discussion records.

This dataset will only be implemented after appropriate Reddit API access and permission have been obtained.

**Grain:** One permitted post or comment observation.

Potential fields:

- Platform identifier.
- Community identifier.
- Content type.
- Creation timestamp.
- Permitted text fields.
- Public URL.
- Ingestion timestamp.

Retention, deletion and model-processing requirements must follow applicable Reddit terms and permissions.

---

## 5. Staging Models

Staging models standardize source data.

| Model | Source | Main responsibility |
|---|---|---|
| stg_wikipedia__pageviews | raw_wikipedia_pageviews | Clean and standardize pageviews |
| stg_gdelt__articles | raw_gdelt_articles | Normalize news article records |
| stg_gdelt__timeline | raw_gdelt_timeline | Standardize timeline observations |
| stg_tmdb__titles | raw_tmdb_titles | Standardize title metadata |

### Common staging conventions

- Consistent column names.
- Explicit data types.
- Standardized timestamps.
- Basic null handling.
- Source identifiers retained.
- Duplicate handling where appropriate.

Staging models should avoid unnecessary business logic.

---

## 6. Intermediate Models

### 6.1 int_title_mentions

**Purpose:** Represent the relationship between news articles and entertainment titles.

**Grain:** One article-to-title match.

Potential fields:

- article_id.
- title_id.
- match_method.
- match_confidence.
- created_at.

An article may match more than one title.

### 6.2 int_daily_title_attention

**Purpose:** Prepare daily title-level observations from available attention sources.

**Grain:** One title, source, source-specific metric and date.

Potential fields:

- title_id.
- source_id.
- metric_name.
- metric_date.
- metric_value.
- metric_unit.

This model must preserve the meaning and unit of each source metric.

---

## 7. Analytical Marts

### 7.1 mart_daily_interest

**Purpose:** Explore daily Wikipedia attention trends.

**Grain:** One title, Wikipedia project, access category and date.

| Column | Description |
|---|---|
| title_id | Entertainment title |
| metric_date | Observation date |
| article | Wikipedia article |
| project | Wikipedia project |
| access | Access category |
| pageviews | Total pageviews |
| previous_day_pageviews | Previous day's pageviews |
| day_over_day_change_pct | Percentage change from previous day |

**Metric definition:**

Day-over-day percentage change:

`(current_pageviews - previous_day_pageviews) / previous_day_pageviews * 100`

If the previous day's pageviews are zero or missing, return NULL rather than dividing by zero.

### 7.2 mart_media_pulse

**Purpose:** Explore media coverage.

**Grain:** One title and reporting date.

| Column | Description |
|---|---|
| title_id | Entertainment title |
| metric_date | Reporting date |
| article_count | Distinct matched articles |
| unique_source_count | Distinct publishing domains |
| average_tone | Average available article tone |

Article count must be based on distinct article identities, not repeated ingestion observations.

### 7.3 mart_release_comparison

**Purpose:** Provide a comparison-ready dataset.

**Grain:** One title, source, metric and date.

| Column | Description |
|---|---|
| title_id | Entertainment title |
| metric_date | Reporting date |
| source_name | Originating source |
| metric_name | Metric identifier |
| metric_value | Metric value |
| metric_unit | Unit of measurement |

This mart supports flexible comparison without mixing incompatible measures.

### 7.4 mart_reddit_topics (Conditional)

**Purpose:** Summarize permitted community discussions.

Potential measures:

- Post volume.
- Comment volume.
- Topic frequency.
- Sentiment distribution.

All metrics depend on approved data access and appropriate processing permissions.

---

## 8. Metric Definitions

| Metric | Definition | Source |
|---|---|---|
| Wikipedia pageviews | Number of reported article views | Wikimedia |
| Daily pageview change | Percentage change against previous day | Wikimedia |
| News article count | Distinct matched news articles | GDELT |
| Unique publishers | Distinct publishing domains | GDELT |
| Average tone | Average available source-provided tone | GDELT |
| Discussion volume | Permitted post/comment observations | Reddit, conditional |

### Important interpretation rules

1. Pageviews are not equivalent to unique people.
2. News coverage volume is not equivalent to positive sentiment.
3. Average tone is not a universal sentiment score.
4. Missing data must not be treated as zero unless the source semantics justify it.
5. Different source metrics must not be directly added together.
6. Comparisons must communicate the selected dates and source coverage.

---

## 9. Relationships

Proposed logical relationships:

```text
dim_titles
    |
    | title_id
    |
    ├──────── mart_daily_interest
    |
    ├──────── mart_media_pulse
    |
    └──────── mart_release_comparison

dim_date
    |
    ├──────── mart_daily_interest
    ├──────── mart_media_pulse
    └──────── mart_release_comparison

dim_source
    |
    └──────── mart_release_comparison
```

The `int_title_mentions` model bridges articles and titles where an article matches multiple titles.

---

## 10. Data Quality Rules

Initial tests should include:

### Uniqueness

- `dim_titles.title_id`
- `dim_source.source_id`
- `dim_date.date_key`
- Appropriate composite keys in staging and mart models.

### Not null

- Title identifiers.
- Source identifiers.
- Metric dates.
- Required metric values.
- Required article identifiers.

### Accepted values

- Known source categories.
- Known media types.
- Valid access categories where applicable.

### Relationships

- Mart title IDs should reference valid titles.
- Mart source IDs should reference valid sources.
- Date keys should reference valid dates.

### Business rules

- Pageviews cannot be negative.
- Article counts cannot be negative.
- Percentage calculations must handle zero denominators.
- Future dates should be validated against source semantics.
- Duplicate article ingestion must not inflate reporting metrics.

---

## 11. Open Modelling Decisions

The following items will be finalized after inspecting actual API responses:

1. Exact GDELT article identity and deduplication strategy.
2. GDELT timeline metric interpretation.
3. Wikipedia article matching rules for entertainment titles.
4. Handling of multiple title matches per article.
5. Historical versus current TMDB metadata.
6. Whether to introduce snapshots for changing metadata.
7. Reddit data model, if approved.

Do not finalize model schemas based solely on assumptions about external API responses.

---

**Data modelling principle:** Every table must have a defined grain, every metric must have a clear definition, and every analytical result must be traceable to its source.