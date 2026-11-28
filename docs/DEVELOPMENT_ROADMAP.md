# Pop Culture Pulse
## Development Roadmap

**Target:** 30 development sessions  
**Estimated commitment:** 8–10 hours per week  
**Approach:** Incremental implementation and testing

---

## Week 1 — Foundation

**Objective:** Establish the development environment and project structure.

- [x] Session 1: GitHub repository and local environment.
- [x] Session 2: Initial folder structure.
- [x] Session 3: Project specification.
- [x] Session 4: System architecture.
- [x] Session 5: Data dictionary.
- [ ] Session 6: Engineering decisions and roadmap.
- [ ] Session 7: Python environment, dependencies and project instructions.

**Deliverable:** Documented project foundation and working Python environment.

## Week 2 — Data Ingestion

**Objective:** Build reliable API connectors.

- [ ] Session 8: Explore Wikimedia Pageviews API.
- [ ] Session 9: Build Wikimedia connector.
- [ ] Session 10: Explore GDELT API.
- [ ] Session 11: Build GDELT connector.
- [ ] Session 12: Explore TMDB API and build connector.

**Deliverable:** At least three working source connectors.

## Week 3 — Data Engineering and dbt

**Objective:** Build the analytical data platform.

- [ ] Session 13: Data validation and raw storage.
- [ ] Session 14: Parquet and DuckDB integration.
- [ ] Session 15: Initialize dbt.
- [ ] Session 16: Build staging and intermediate models.
- [ ] Session 17: Build analytical marts, tests and documentation.

**Deliverable:** Reproducible data pipeline with tested analytical models.

## Week 4 — Streamlit Application

**Objective:** Build the user-facing product.

- [ ] Session 18: Streamlit application shell.
- [ ] Session 19: Battle Arena.
- [ ] Session 20: Media Pulse.
- [ ] Session 21: Community Explorer or permitted alternative.
- [ ] Session 22: Filters, caching and UI improvements.

**Deliverable:** Functional interactive application.

## Week 5 — AI Agent

**Objective:** Build Pulse Analyst.

- [ ] Session 23: Define agent architecture and use cases.
- [ ] Session 24: Build data retrieval tools.
- [ ] Session 25: Implement agent planning and tool calling.
- [ ] Session 26: Integrate a suitable language model.
- [ ] Session 27: Build the Streamlit agent interface.

**Deliverable:** Working evidence-based AI analyst.

## Week 6 — Automation and Launch

**Objective:** Make the application reproducible and publicly accessible.

- [ ] Session 28: GitHub Actions automation.
- [ ] Session 29: Integration tests, deployment and documentation.
- [ ] Session 30: Final demo, screenshots and LinkedIn launch.

**Deliverable:** Public portfolio project with documented implementation.

---

## Future Engineering Extensions

After MVP:

- Apache Airflow orchestration.
- Snowflake warehouse integration.
- AWS S3 storage.
- Docker.
- Advanced monitoring and observability.
- Additional data sources.

These are optional extensions and should not delay the first working product.

---

## Session Completion Standard

A session is complete when:

1. The planned task has been implemented.
2. The result has been tested.
3. Important errors and decisions have been documented.
4. Changes have been reviewed.
5. Relevant code has been committed to GitHub.

**Working principle:** A small working feature is better than a large unfinished implementation.