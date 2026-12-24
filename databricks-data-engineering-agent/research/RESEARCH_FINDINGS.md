# Research Findings — Databricks Data Engineering Agent

> **Research date:** 2024-12-24  
> **Scope:** Official Databricks documentation, official GitHub repositories, Databricks Labs projects, and community resources  
> **Purpose:** Inform the architecture and implementation of a modular Databricks Data Engineering Agent targeting Free Edition

---

## 1. Research Scope

This document captures findings from researching:
- Databricks CLI, Python SDK, REST APIs, and unified authentication
- Unity Catalog: catalogs, schemas, tables, views, volumes, permissions
- Delta Lake: table design, schema evolution, constraints, transactions
- Lakeflow Pipelines (formerly DLT): Python and SQL declarative pipelines
- Lakeflow Jobs: task types, dependencies, parameters, scheduling
- Auto Loader and file ingestion patterns
- Data quality: expectations, event logs, DQX framework
- SQL scripting, stored procedures, functions
- Databricks Free Edition feature limits
- Declarative Automation Bundles (DABs)
- Existing agent skills and MCP server projects

---

## 2. Official Documentation Index

### Authentication & SDK
| Topic | URL | Date Checked | Key Finding |
|-------|-----|-------------|-------------|
| Unified Authentication | [docs.databricks.com/aws/en/dev-tools/auth](https://docs.databricks.com/aws/en/dev-tools/auth) | 2024-12-24 | OAuth M2M preferred for production; PAT practical for Free Edition |
| Python SDK Auth | [docs.databricks.com/aws/en/dev-tools/auth/oauth-u2m](https://docs.databricks.com/aws/en/dev-tools/auth/oauth-u2m) | 2024-12-24 | SDK supports all auth methods via `WorkspaceClient()` |
| CLI Authentication | [docs.databricks.com/aws/en/dev-tools/cli/authentication](https://docs.databricks.com/aws/en/dev-tools/cli/authentication) | 2024-12-24 | CLI reads `~/.databrickscfg` profiles or env vars |
| SDK Reference | [docs.databricks.com/aws/en/dev-tools/sdk-python](https://docs.databricks.com/aws/en/dev-tools/sdk-python) | 2024-12-24 | `databricks-sdk` provides typed Python bindings for all workspace APIs |

### Unity Catalog & Data Objects
| Topic | URL | Date Checked | Key Finding |
|-------|-----|-------------|-------------|
| Catalogs API | [docs.databricks.com/api/uc-catalogs/v1/catalog](https://docs.databricks.com/api/uc-catalogs/v1/catalog) | 2024-12-24 | REST `POST /api/2.1/unity-catalog/catalogs`, paginate with `max_results` + `next_page_token` |
| Schemas API | [docs.databricks.com/api/uc-schemas/v1/schema](https://docs.databricks.com/api/uc-schemas/v1/schema) | 2024-12-24 | Standard CRUD with full_name as `catalog.schema` |
| Tables API | [docs.databricks.com/api/uc-tables/v1/table](https://docs.databricks.com/api/uc-tables/v1/table) | 2024-12-24 | List with `omit_columns=true` for performance; `max_results=0` returns max page |
| Volumes API | [docs.databricks.com/api/volumes/v1/volume](https://docs.databricks.com/api/volumes/v1/volume) | 2024-12-24 | Managed and external volumes; path format `/Volumes/<catalog>/<schema>/<volume>/` |

### Lakeflow Pipelines (formerly DLT)
| Topic | URL | Date Checked | Key Finding |
|-------|-----|-------------|-------------|
| Pipeline Concepts | [docs.databricks.com/aws/en/ldp/concepts](https://docs.databricks.com/aws/en/ldp/concepts) | 2024-12-24 | Renamed from DLT; `@table` for streaming tables, `@materialized_view`, `@temporary_view` |
| Spark Declarative Pipelines | [docs.databricks.com/aws/en/ldp/concepts/spark-declarative-pipelines](https://docs.databricks.com/aws/en/ldp/concepts/spark-declarative-pipelines) | 2024-12-24 | Python and SQL authoring with `dlt` library |
| Expectations | [docs.databricks.com/aws/en/ldp/expectations](https://docs.databricks.com/aws/en/ldp/expectations) | 2024-12-24 | `@expect` (warn), `@expect_or_drop`, `@expect_or_fail` decorators |
| Where is DLT? | [docs.databricks.com/aws/en/ldp/concepts/where-is-dlt](https://docs.databricks.com/aws/en/ldp/concepts/where-is-dlt) | 2024-12-24 | DLT → Lakeflow Declarative Pipelines → Spark Declarative Pipelines |
| Pipeline API | [docs.databricks.com/api/pipelines/v2/pipelines](https://docs.databricks.com/api/pipelines/v2/pipelines) | 2024-12-24 | CRUD at `/api/2.0/pipelines/`; updates via POST `/{id}/updates` |

### Jobs & Workflows
| Topic | URL | Date Checked | Key Finding |
|-------|-----|-------------|-------------|
| Jobs API v2.2 | [docs.databricks.com/api/jobs/v2/create-job](https://docs.databricks.com/api/jobs/v2/create-job) | 2024-12-24 | Multi-task jobs with dependencies, parameters, retries |
| Run Management | [docs.databricks.com/api/jobs/v2/runs](https://docs.databricks.com/api/jobs/v2/runs) | 2024-12-24 | `run-now`, `runs/submit`, `runs/get`, `runs/list`, `runs/cancel` |
| Task Types | [docs.databricks.com/aws/en/jobs](https://docs.databricks.com/aws/en/jobs) | 2024-12-24 | notebook_task, sql_task, pipeline_task, python_wheel_task, spark_jar_task |

### Files & Ingestion
| Topic | URL | Date Checked | Key Finding |
|-------|-----|-------------|-------------|
| Files API v3 | [docs.databricks.com/api/files/v3/upload-file](https://docs.databricks.com/api/files/v3/upload-file) | 2024-12-24 | PUT to `/api/3.0/fs/files/{path}` for ≤5GB; multipart for larger |
| Auto Loader | [docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader) | 2024-12-24 | `cloudFiles` format for streaming file ingestion from volumes |
| ETL Approaches | [docs.databricks.com/aws/en/data-engineering/choose-etl-approach](https://docs.databricks.com/aws/en/data-engineering/choose-etl-approach) | 2024-12-24 | Decision tree: notebooks for ad-hoc, Lakeflow for declarative, Jobs for orchestration |

### Free Edition
| Topic | URL | Date Checked | Key Finding |
|-------|-----|-------------|-------------|
| Free Edition Limits | [docs.databricks.com/aws/en/getting-started/free-edition-limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations) | 2024-12-24 | 1 SQL warehouse (2X-Small max), 5 concurrent job tasks, 1 active pipeline per type, 3 apps, serverless only, no account console |
| Free Edition Overview | [docs.databricks.com/aws/en/getting-started/free-edition](https://docs.databricks.com/aws/en/getting-started/free-edition) | 2024-12-24 | Non-commercial experimentation, no SLA, usage quotas may apply |
| Free vs Trial | [docs.databricks.com/aws/en/getting-started/free-trial-vs-free-edition](https://docs.databricks.com/aws/en/getting-started/free-trial-vs-free-edition) | 2024-12-24 | Free Edition persists; trial expires after 14 days |

### DABs & Deployment
| Topic | URL | Date Checked | Key Finding |
|-------|-----|-------------|-------------|
| DABs Overview | [docs.databricks.com/aws/en/dev-tools/bundles](https://docs.databricks.com/aws/en/dev-tools/bundles) | 2024-12-24 | Declarative project structure with `databricks.yml`; deploy notebooks, jobs, pipelines |
| CLI Tutorial | [docs.databricks.com/aws/en/dev-tools/cli/tutorial](https://docs.databricks.com/aws/en/dev-tools/cli/tutorial) | 2024-12-24 | `databricks bundle init`, `deploy`, `run` commands |

---

## 3. GitHub Repository Comparison

### Official Databricks Repositories

| Repository | Owner | Last Updated | Licence | Relevance | Reusability |
|-----------|-------|-------------|---------|-----------|-------------|
| [databricks/databricks-agent-skills](https://github.com/databricks/databricks-agent-skills) | Official Databricks | Active (2024) | Apache 2.0 | High — Claude Code skills for Databricks workflows | **Evaluate skill patterns, decision trees, safety checks.** ~30 skills covering core workspace, jobs, pipelines, DABs. Skills are Markdown definitions with tool invocations. |
| [databricks/devhub](https://github.com/databricks/devhub) | Official Databricks | Active (2024) | Apache 2.0 | Medium — developer resources and agent-oriented examples | **Reference for recommended patterns.** Contains skill definitions and integration examples. |
| [databricks/tmm](https://github.com/databricks/tmm) | Official Databricks | Active (2024) | Various | Medium — workshops, demos, Lakeflow/SDP examples | **Source of realistic end-to-end examples.** Free Edition-compatible demos. |
| [databricks/delta-live-tables-notebooks](https://github.com/databricks/delta-live-tables-notebooks) | Official Databricks | Maintained | Apache 2.0 | Low — historical DLT examples, some patterns outdated | **Concepts only.** Verify every pattern against current Lakeflow documentation. |
| [databricks/app-templates](https://github.com/databricks/app-templates) | Official Databricks | Active (2024) | Apache 2.0 | Low — application templates, some ingestion examples | **Inspect relevant ingestion and medallion examples only.** |

### Databricks Labs

| Repository | Owner | Relevance | Assessment |
|-----------|-------|-----------|------------|
| [databrickslabs/mcp](https://github.com/databrickslabs/mcp) | Databricks Labs | High — MCP servers for agent access to Databricks | MCP servers providing tool access to workspace resources. Worth evaluating for Claude Code integration, but needs compatibility check for our use case. |
| [databrickslabs/dqx](https://github.com/databrickslabs/dqx) | Databricks Labs | Medium — data quality framework | Python-based DQ framework. Not a native Databricks feature — verify installation requirements, serverless compatibility, and maintenance status before adopting. |

### Community

| Repository | Owner | Relevance | Assessment |
|-----------|-------|-----------|------------|
| [dataarchitectstudio/databricks-dlt-medallion-demo](https://github.com/dataarchitectstudio/databricks-dlt-medallion-demo) | Community | Low — medallion demo | **Evaluate only.** Verify patterns against current documentation. Do not adopt blindly. Community-maintained, may be outdated. |

---

## 4. Relevant Tools and Frameworks

### Databricks SDK for Python (`databricks-sdk`)
- **Status:** Official, actively maintained
- **Installation:** `pip install databricks-sdk`
- **Key classes:** `WorkspaceClient`, `AccountClient`
- **Coverage:** Catalogs, schemas, tables, volumes, jobs, pipelines, warehouses, files, grants
- **Auth:** Unified authentication — env vars, config profile, OAuth, PAT
- **Verdict:** Primary API client for the agent

### Databricks CLI
- **Status:** Official, actively maintained
- **Key commands:** `databricks workspace`, `databricks jobs`, `databricks pipelines`, `databricks bundle`
- **Auth:** Same unified authentication as SDK
- **Verdict:** Use for DABs deployment and interactive operations; SDK preferred for programmatic use

### Jinja2 (Template Engine)
- **Purpose:** Generate parameterized notebook code, SQL DDL, pipeline definitions
- **Verdict:** Standard choice for code generation; lightweight, well-documented

### DQX (Databricks Labs)
- **Status:** Labs project, not a Databricks-supported feature
- **Compatibility:** Requires investigation for serverless/Free Edition
- **Verdict:** Evaluate separately; native Lakeflow expectations should be prioritized first

---

## 5. Recommended Architecture

### Approach: Skill-Based Agent with Shared Core

The agent is structured as independent, composable skills coordinated by an orchestrator:

1. **10 specialist capabilities** (ordered by implementation complexity):
   - Workspace Discovery & Readiness
   - SQL & Object Builder
   - Notebook Builder
   - Data Quality Builder
   - Medallion Pipeline Builder
   - SDP / Lakeflow Pipeline Builder
   - API Ingestion Builder
   - Lakeflow Jobs / Workflow Builder
   - Test & Evaluation Agent
   - Documentation & Reporting Agent

2. **Shared core layer:** Authentication, API client (with retry/pagination), audit logging, Free Edition guardrails, data models

3. **Configuration-driven:** YAML config for workspace, sources, and test profiles — no hard-coded values

4. **Evidence-based:** Every operation produces audit records; every capability has defined acceptance criteria

### Rationale
- Matches the brief's requirement for focused, testable capabilities
- Each skill works standalone or composed via the orchestrator
- Incremental delivery — build and validate one capability at a time
- Claude Code's native skill/sub-agent patterns are used where possible, avoiding custom orchestration infrastructure

---

## 6. Free Edition Compatibility Matrix

| Feature | Available | Limit | Agent Behavior |
|---------|:---------:|-------|----------------|
| Unity Catalog | Yes | Full | Full CRUD support |
| SQL Warehouse | Yes | 1x 2X-Small max | Auto-discover, guard against creating second |
| Serverless Notebooks | Yes | Serverless only | Full support |
| Jobs / Workflows | Yes | 5 concurrent tasks max | Validate task count before submission |
| Lakeflow Pipelines | Yes | 1 active per type | Track active count, warn before exceeding |
| Volumes | Yes | Managed and external | Full support |
| Files API | Yes | ≤5GB single upload | Full support with multipart for large files |
| External Locations | Limited | Restricted | Warn if unavailable, use volumes as fallback |
| Account Console | No | Not available | Skip account-level operations |
| Classic Compute | No | Serverless only | No cluster creation |
| Apps | Yes | 3 max | Track count |
| Git Integration | Yes | Repos supported | Full support |
| Outbound Network | Restricted | Limited egress | Test API sources from agent runtime, upload staged data |
| Model Serving | Limited | Basic | Out of scope for data engineering agent |

---

## 7. Known Unsupported or Unverified Capabilities

| Capability | Status | Notes |
|-----------|--------|-------|
| Classic compute clusters | **Not supported** in Free Edition | Agent uses serverless only |
| Account-level API | **Not supported** in Free Edition | No account console access |
| External locations (cloud storage) | **Not verified** | May be restricted in Free Edition |
| DQX framework on serverless | **Not verified** | Requires installation testing |
| Auto Loader on Free Edition | **Not verified** | Should work with volumes but needs testing |
| JDBC/ODBC connectors | **Not verified** | Edition and network restrictions may apply |
| Stored procedures (complex) | **Edition-limited** | SQL scripting capabilities vary by warehouse type |
| Outbound API calls from workspace compute | **Restricted** | Free Edition limits egress; test from agent runtime |

---

## 8. Open Questions Requiring User Decision

### Workspace & Access
1. What is the workspace URL and cloud provider (AWS, Azure, or GCP)?
2. Which authentication method is available? (PAT recommended for Free Edition)
3. Can the user create catalogs, schemas, volumes, notebooks, jobs, and pipelines?
4. Are there existing resources that must be treated as read-only?
5. What naming convention for the agent's test resources?

### Data & Sources
6. Is a Jira Cloud test project available with API credentials?
7. Should public datasets be used for testing (e.g., NYC Taxi, Olist)?
8. Any data that must never be uploaded to the Free Edition workspace?

### Scope & Conventions
9. Should SQL, Python, or both be supported from the start?
10. Should the first demo be file-based or API-based?
11. Should DQX be evaluated alongside native expectations?

### Approval & Autonomy
12. Confirm the exact test workspace and namespace for agent resources.
13. Confirm the agent may create and delete only its own test resources.
14. What is the maximum retry/iteration budget per capability?

---

## 9. Research Methodology

- **Primary sources:** Databricks official documentation (docs.databricks.com) matched to workspace cloud
- **Secondary sources:** Official Databricks GitHub repositories, Databricks Labs projects
- **Tertiary sources:** Community repositories and blog posts (evaluated, not adopted)
- **Verification:** Every API endpoint, parameter, and Free Edition limitation was checked against current documentation
- **Naming:** Current product names used (Lakeflow, not DLT); former names noted where relevant
- **Date sensitivity:** Databricks product names and Free Edition limits change — verify at implementation time
