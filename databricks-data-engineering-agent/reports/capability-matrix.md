# Capability Matrix — Databricks Data Engineering Agent

> **Last updated:** 2024-12-24  
> **Purpose:** Single status view for all agent capabilities  
> **Update rule:** The orchestrator must inspect this matrix before choosing the next task

---

## Status Legend

| Status | Meaning |
|--------|---------|
| Not started | No work begun |
| Researching | Gathering documentation and design information |
| Planned | Design complete, awaiting implementation |
| In progress | Implementation underway |
| Testing | Implementation complete, running tests |
| Passed | All acceptance criteria met with evidence |
| Partially passed | Some tests pass, known gaps documented |
| Blocked | Cannot proceed — blocker documented |
| Not supported in current edition | Feature unavailable in Free Edition |
| Deferred | Intentionally postponed with rationale |

---

## Capability Status

| # | Capability | Skill / Sub-Agent | Status | Test Evidence | Report | Known Blockers | Next Step |
|---|-----------|-------------------|--------|--------------|--------|---------------|-----------|
| 1 | Workspace discovery | workspace-discovery | Planned | — | — | — | Connect to workspace and inspect |
| 2 | SQL & data objects | sql-and-objects | Planned | — | — | — | Create test schema and table |
| 3 | Notebooks & reusable code | notebooks | Planned | — | — | — | Create parameterised notebook |
| 4 | Data quality | data-quality | Planned | — | — | — | Test native expectations |
| 5 | Medallion pipelines | medallion | Planned | — | — | — | Build Bronze → Silver → Gold flow |
| 6 | SDP / Lakeflow pipelines | lakeflow-sdp | Planned | — | — | — | Build declarative pipeline |
| 7 | API ingestion | api-ingestion | Planned | — | — | — | Jira sample extraction |
| 8 | Jobs / workflows | lakeflow-jobs | Planned | — | — | — | Orchestrate tested components |
| 9 | Test & evaluation | testing-and-reporting | Not started | — | — | — | Define test framework |
| 10 | Documentation & reporting | testing-and-reporting | Not started | — | — | — | Generate data dictionary |

---

## Milestone Progress

| Milestone | Description | Status | Dependencies |
|-----------|------------|--------|-------------|
| **M0 — Research & Readiness** | Research, architecture, CLI/SDK connection, workspace readiness report | In progress | None |
| **M1 — First Small Capability** | Test schema, Delta table, view, insert/read, validation | Not started | M0 |
| **M2 — Parameterised Notebook** | Notebook with parameters, transformations, unit tests | Not started | M1 |
| **M3 — Data Quality** | Native expectations, valid/invalid record tests, DQX evaluation | Not started | M2 |
| **M4 — Medallion Pipeline** | Bronze → Silver → Gold with audit, metadata, reruns | Not started | M2 |
| **M5 — SDP / Lakeflow & Orchestration** | Declarative pipeline, Jobs orchestration, monitoring | Not started | M4 |
| **M6 — API Ingestion** | Jira or test API with pagination, retries, incremental state | Not started | M4 |

---

## Decision Log

| Date | Decision | Rationale | Impact |
|------|----------|-----------|--------|
| 2024-12-24 | Agent is standalone — does not depend on existing Metadata Driven Medallion Framework | The brief specifies a self-contained agent; the existing framework is a separate project | Agent builds its own metadata model and pipeline patterns |
| 2024-12-24 | Schema-per-layer recommended for Free Edition | Single catalog in Free Edition; schema-per-layer avoids catalog limit issues | Bronze/Silver/Gold as schemas within `main` catalog |
| 2024-12-24 | SDK preferred over raw REST API | `databricks-sdk` provides typed bindings, auth management, and pagination | REST fallback only for endpoints SDK doesn't cover |
| 2024-12-24 | PAT for Free Edition testing | No account console for OAuth service principal setup | OAuth M2M recommended for production |
| 2024-12-24 | Native Lakeflow expectations before DQX | DQX is Labs project with unverified Free Edition compatibility | DQX evaluated separately after native DQ works |
