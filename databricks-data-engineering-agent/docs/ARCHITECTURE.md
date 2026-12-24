# Databricks Data Engineering Agent — Architecture Design

> **Status:** Draft — awaiting approval before implementation  
> **Target:** Databricks Free Edition (serverless compute, Unity Catalog)  
> **Date:** 2024-12-24

---

## 1. Executive Summary

This document describes the architecture of a **modular Databricks Data Engineering Agent** — a set of focused skills (sub-agents) coordinated by an orchestrator. Each skill is a self-contained capability that can operate independently or be composed into larger workflows.

The agent covers ten domains (ordered by implementation complexity):
1. **Workspace Discovery & Readiness** — connect, authenticate, inspect, produce readiness report
2. **SQL & Object Builder** — create and manage catalogs, schemas, Delta tables, views, volumes
3. **Notebook Builder** — parameterised Python/SQL notebooks with reusable code
4. **Data Quality Builder** — native expectations, standalone validation, DQX evaluation
5. **Medallion Pipeline Builder** — Bronze → Silver → Gold with metadata and audit
6. **SDP / Lakeflow Pipeline Builder** — declarative pipelines with expectations
7. **API Ingestion Builder** — external API ingestion with pagination, retries, incremental state
8. **Lakeflow Jobs / Workflow Builder** — multi-task jobs, scheduling, monitoring
9. **Test & Evaluation Agent** — acceptance, negative, regression, operational tests
10. **Documentation & Reporting Agent** — data dictionaries, lineage, quality reports, test reports

---

## 2. Design Principles

| Principle | Rationale |
|-----------|-----------|
| **Free Edition First** | Every feature must work within Free Edition limits (1 SQL warehouse, 5 concurrent tasks, 1 pipeline per type) |
| **SDK + REST Hybrid** | Use `databricks-sdk` Python client for most operations; fall back to REST API for endpoints the SDK doesn't cover |
| **Metadata-Driven** | Build on the existing metadata-driven medallion pattern (see `Metadata Driven Medallion Framework/`) — the agent generates and manages metadata configs, not hardcoded pipelines |
| **Idempotent Operations** | Every operation can be re-run safely — creates use `CREATE IF NOT EXISTS`, writes use MERGE/upsert patterns |
| **Evidence Trail** | Every action produces an audit record — what was done, when, by whom, with what parameters, and what the outcome was |
| **Skill Independence** | Each skill works standalone — no skill depends on another to function (though the orchestrator can compose them) |

---

## 3. System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    ORCHESTRATOR                          │
│  Receives high-level intent, decomposes into skill      │
│  calls, manages execution order, aggregates results     │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │
│  │ Environ- │ │ Catalog  │ │Medallion │ │  Data    │  │
│  │  ment    │ │ Mgmt     │ │ Pipeline │ │ Ingest   │  │
│  │Discovery │ │          │ │   Gen    │ │          │  │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘  │
│       │             │            │             │        │
│  ┌────┴─────┐ ┌────┴─────┐ ┌────┴─────┐              │
│  │  Data    │ │ Workflow │ │  Doc     │              │
│  │ Quality  │ │  Orch    │ │  Agent   │              │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘              │
│       │             │            │                     │
├───────┴─────────────┴────────────┴─────────────────────┤
│                   CORE LAYER                            │
│  ┌────────────┐ ┌──────────┐ ┌───────────┐            │
│  │ Auth &     │ │ API      │ │ Audit &   │            │
│  │ Config     │ │ Client   │ │ Evidence  │            │
│  └────────────┘ └──────────┘ └───────────┘            │
├─────────────────────────────────────────────────────────┤
│              DATABRICKS WORKSPACE                       │
│  Unity Catalog │ Jobs API │ Pipelines │ Files API      │
└─────────────────────────────────────────────────────────┘
```

---

## 4. Core Layer

### 4.1 Authentication & Configuration (`core/auth.py`)

Supports three authentication methods, in priority order:
1. **Environment variables** — `DATABRICKS_HOST` + `DATABRICKS_TOKEN` (PAT or OAuth token)
2. **Databricks config profile** — `~/.databrickscfg` named profile
3. **OAuth M2M** — client ID + secret for service principal (production)

```python
# Configuration hierarchy
config = {
    "host": "https://<workspace>.cloud.databricks.com",
    "auth_type": "pat|oauth_m2m|profile",
    "default_catalog": "main",
    "default_schema": "default",
    "free_edition": true,  # enables guardrails
}
```

**Free Edition Guardrails:**
- Warn before creating a second SQL warehouse
- Limit concurrent job tasks to 5
- Track active pipeline count (max 1 per type)
- Block operations requiring account-level API access

### 4.2 API Client (`core/client.py`)

Wraps `databricks-sdk` `WorkspaceClient` with:
- Automatic retry with exponential backoff for HTTP 429
- Request/response logging for evidence trail
- Pagination helpers (loop on `next_page_token`)
- Operation timeout management

```python
class DatabricksAgentClient:
    """Thin wrapper around WorkspaceClient with retry, logging, and pagination."""

    def __init__(self, config: AgentConfig):
        self.ws = WorkspaceClient(host=config.host, token=config.token)
        self.audit = AuditLogger(config)

    def list_all(self, api_method, **kwargs) -> list:
        """Auto-paginate any list endpoint."""
        ...

    def execute_with_retry(self, operation, max_retries=3, backoff_base=2):
        """Execute with exponential backoff on 429/503."""
        ...
```

### 4.3 Audit & Evidence (`core/audit.py`)

Every skill operation produces a structured audit record:

```python
@dataclass
class AuditRecord:
    operation_id: str          # UUID
    skill: str                 # e.g. "catalog-management"
    action: str                # e.g. "create_schema"
    parameters: dict           # input parameters
    result: dict               # output / response
    status: str                # SUCCESS | FAILED | SKIPPED
    started_at: datetime
    completed_at: datetime
    error_message: str | None
    evidence: dict             # proof artifacts (row counts, checksums, etc.)
```

Records are written to a Unity Catalog table (`<catalog>.agent_meta.audit_log`) and optionally to a local JSON file for offline review.

---

## 5. Skills Design

### 5.1 Environment Discovery

**Purpose:** Introspect the workspace to build a capability map — what exists, what's available, what are the limits.

**Operations:**

| Operation | API | Description |
|-----------|-----|-------------|
| `discover_workspace` | SDK `w.current_user.me()` + `w.metastores.summary()` | Current user, permissions, metastore |
| `list_catalogs` | `GET /api/2.1/unity-catalog/catalogs` | All accessible catalogs |
| `list_schemas` | `GET /api/2.1/unity-catalog/schemas` | Schemas within a catalog |
| `list_tables` | `GET /api/2.1/unity-catalog/tables` | Tables with `omit_columns=true` for performance |
| `list_volumes` | `GET /api/2.1/unity-catalog/volumes` | Storage volumes |
| `list_warehouses` | SDK `w.warehouses.list()` | SQL warehouse status and size |
| `list_jobs` | SDK `w.jobs.list()` | Existing jobs/workflows |
| `list_pipelines` | SDK `w.pipelines.list()` | Active Lakeflow pipelines |
| `check_permissions` | SDK `w.grants.get()` | Current user's grants on objects |
| `assess_free_edition` | Composite | Detect Free Edition by checking limits, single metastore, no account console |

**Output:** A structured JSON report (`workspace_discovery.json`) containing:
- Workspace URL, cloud provider, region
- Metastore name and ID
- Catalog/schema/table inventory with row counts
- Volume inventory with sizes
- Compute resources (warehouses, clusters)
- Active jobs and pipelines
- Permission summary
- Free Edition detection and limit status

### 5.2 Catalog Management

**Purpose:** Create, modify, and manage Unity Catalog objects (catalogs, schemas, tables, volumes).

**Operations:**

| Operation | API | Description |
|-----------|-----|-------------|
| `create_catalog` | `POST /api/2.1/unity-catalog/catalogs` | Create with optional comment and properties |
| `create_schema` | `POST /api/2.1/unity-catalog/schemas` | Create within a catalog |
| `create_managed_table` | SQL via warehouse | `CREATE TABLE` with Delta format |
| `create_external_table` | `POST /api/2.1/unity-catalog/tables` | External Delta table |
| `create_volume` | `POST /api/2.1/unity-catalog/volumes` | Managed or external volume |
| `alter_table` | SQL via warehouse | Add/drop/rename columns |
| `drop_object` | SQL or REST DELETE | With safety checks (confirm non-empty, backup suggestion) |
| `clone_table` | SQL `CREATE TABLE ... SHALLOW CLONE` | Zero-copy clone for testing |

**Medallion Layout Generator:**

Given a project name and source systems, generates the catalog/schema structure:

```
Option A: Schema-per-layer (recommended for Free Edition — single catalog)
  main.bronze.<source_system>_<table>
  main.silver.<domain>_<table>
  main.gold.<domain>_<aggregate>
  main.agent_meta.metadata_silver_config
  main.agent_meta.pipeline_audit_log
  ...

Option B: Catalog-per-layer (production — stronger isolation)
  bronze.<source_system>.<table>
  silver.<domain>.<table>
  gold.<domain>.<aggregate>
  agent_meta.metadata.<config_tables>
```

### 5.3 Medallion Pipelines

**Purpose:** Generate and manage metadata-driven medallion pipelines, building on the existing `Bronze to Silver.ipynb` framework.

This is the most complex skill and the one most tightly integrated with your existing work.

**Sub-capabilities:**

#### 5.3.1 Metadata Config Generator

Generates rows for `metadata_silver_config`, `metadata_column_config`, and `meta_data_quality` based on:
- Source table schema introspection (`DESCRIBE TABLE`)
- Column name pattern matching (auto-detect PKs, timestamps, PII)
- Configurable defaults (load_type, write_mode, scd_type)

```python
def generate_silver_config(
    source_catalog: str,
    source_schema: str,
    source_table: str,
    target_schema: str = "silver",
    defaults: dict = None
) -> dict:
    """
    Introspect source table and generate metadata config rows.
    Returns:
      - silver_config row
      - column_config rows (one per column)
      - suggested DQ rules
    """
```

**Auto-detection heuristics:**
- **Primary key:** Columns named `id`, `*_id`, `pk`, or with IDENTITY constraint
- **Watermark:** Columns named `modified*`, `updated*`, `last_changed*`, or typed TIMESTAMP
- **PII:** Columns named `*email*`, `*phone*`, `*ssn*`, `*aadhar*`, `*pan*`, `*mobile*`
- **Active filter:** Columns named `is_delete*`, `is_active`, `deleted`, `status`
- **Data type mapping:** Source→target type inference with safe casting rules

#### 5.3.2 Pipeline Code Generator

Generates notebook code for each pipeline stage:
- **Bronze ingestion** — from files/API → raw Delta tables (append-only)
- **Bronze→Silver** — using the existing metadata-driven framework pattern
- **Silver→Gold** — aggregation, joining, and business logic notebooks

The generated code follows the exact patterns in `Bronze to Silver.ipynb`:
- Widget-parameterized
- Metadata-driven column mapping
- DQ checks with configurable severity
- SCD1/SCD2 merge patterns
- Audit logging

#### 5.3.3 Lakeflow Pipeline Definition

For users who want declarative pipelines instead of notebook-based:

```python
def generate_lakeflow_pipeline(
    pipeline_name: str,
    source_tables: list,
    target_schema: str,
    expectations: list = None
) -> dict:
    """
    Generate a Lakeflow (DLT) pipeline definition with:
    - Streaming tables for incremental sources
    - Materialized views for aggregations
    - Expectations for data quality
    """
```

Creates pipeline via `POST /api/2.0/pipelines` with:
- Notebook or SQL file as source
- Target catalog and schema
- Expectations embedded in table definitions
- Auto-scaling configuration (within Free Edition limits)

### 5.4 Data Ingestion

**Purpose:** Bring external data into the lakehouse — files, APIs, and streaming sources.

**Operations:**

| Operation | API | Description |
|-----------|-----|-------------|
| `upload_file` | `PUT /api/3.0/fs/files/{path}` | Single file ≤5GB to a volume |
| `upload_multipart` | Files API 3.0 multipart | Large files via initiate/upload/complete |
| `list_volume_files` | `GET /api/3.0/fs/directories/{path}` | Browse volume contents |
| `generate_autoloader_notebook` | Code generation | Notebook that uses `cloudFiles` to stream from a volume |
| `generate_api_ingestion` | Code generation | Python notebook that calls an external API and writes to bronze |
| `register_external_location` | Unity Catalog | Point to cloud storage (S3/ADLS/GCS) |

**API Ingestion Template:**

Generates a parameterized notebook that:
1. Calls an external REST API (GET/POST with auth headers)
2. Handles pagination (offset, cursor, link-header)
3. Flattens nested JSON responses
4. Writes to a bronze Delta table (append mode)
5. Logs ingestion metadata to audit table

### 5.5 Data Quality

**Purpose:** Define, enforce, and monitor data quality rules.

**Integration points:**

1. **Metadata-driven DQ** (existing framework) — Generates rows for `meta_data_quality` table with rule expressions
2. **Lakeflow expectations** — Generates `@expect`, `@expect_or_drop`, `@expect_or_fail` decorators
3. **Standalone DQ checks** — Post-load validation queries that run as SQL against silver/gold tables
4. **DQ Dashboard** — SQL queries against `pipeline_audit_log` and `error_log_table` for monitoring

**Rule templates:**

```python
RULE_TEMPLATES = {
    "not_null":    "{column} IS NOT NULL",
    "unique":      "COUNT(*) = COUNT(DISTINCT {column})",
    "range":       "{column} BETWEEN {min} AND {max}",
    "regex":       "{column} RLIKE '{pattern}'",
    "referential": "{column} IN (SELECT {ref_column} FROM {ref_table})",
    "freshness":   "MAX({column}) >= current_timestamp() - INTERVAL {hours} HOURS",
    "row_count":   "COUNT(*) >= {min_rows}",
    "no_orphans":  "NOT EXISTS (SELECT 1 FROM {parent} WHERE {join_condition})",
}
```

### 5.6 Workflow Orchestration

**Purpose:** Create, schedule, and monitor Databricks jobs.

**Operations:**

| Operation | API | Description |
|-----------|-----|-------------|
| `create_job` | `POST /api/2.2/jobs/create` | Multi-task job with dependencies |
| `run_job_now` | `POST /api/2.2/jobs/run-now` | Trigger immediate execution |
| `submit_one_time_run` | `POST /api/2.2/jobs/runs/submit` | One-off run without creating a job |
| `get_run_status` | `GET /api/2.2/jobs/runs/get` | Poll run status |
| `list_runs` | `GET /api/2.2/jobs/runs/list` | Run history |
| `cancel_run` | `POST /api/2.2/jobs/runs/cancel` | Stop a running job |
| `delete_job` | `POST /api/2.2/jobs/delete` | Remove job definition |

**Pipeline Orchestration Template:**

Generates a multi-task job that orchestrates the full medallion pipeline:

```
Job: "medallion_pipeline_<project>"
├── Task 1: bronze_ingestion (notebook_task)
├── Task 2: bronze_to_silver (notebook_task, depends_on: [Task 1])
│     Parameters: catalog, source_schema, target_schema, run_mode
├── Task 3: silver_to_gold (notebook_task, depends_on: [Task 2])
└── Task 4: dq_validation (sql_task, depends_on: [Task 2, Task 3])
      SQL: Post-load validation queries
```

**Free Edition constraints:**
- Max 5 concurrent tasks — the agent validates task count before submission
- Uses serverless compute (no cluster configuration)
- Single SQL warehouse for SQL tasks

### 5.7 Documentation Agent

**Purpose:** Auto-generate documentation with evidence for every operation.

**Outputs:**

1. **Data Dictionary** — For each table: columns, types, descriptions, PII flags, DQ rules
2. **Pipeline Documentation** — For each pipeline: source→target mapping, transformation rules, schedule, SLA
3. **Lineage Map** — Source→Bronze→Silver→Gold dependency graph (Mermaid diagram)
4. **Change Log** — Timestamped record of every schema change, config change, pipeline modification
5. **Quality Report** — DQ pass/fail rates, trend charts, violation details from audit tables

Documentation is generated as Markdown files committed to the repo, with SQL queries for live dashboards.

---

## 6. Orchestrator

The orchestrator interprets high-level intents and decomposes them into skill calls:

```python
class AgentOrchestrator:
    """
    Routes high-level commands to the appropriate skill(s).

    Example intents:
      "Set up a new medallion pipeline for the CRM data"
      → 1. environment_discovery.discover_workspace()
      → 2. catalog_management.create_medallion_layout("crm")
      → 3. medallion_pipelines.generate_silver_config(source_tables)
      → 4. medallion_pipelines.generate_pipeline_notebooks()
      → 5. workflow_orchestration.create_pipeline_job()
      → 6. documentation_agent.generate_data_dictionary()

      "Ingest this CSV file into the lakehouse"
      → 1. data_ingestion.upload_file(file_path, volume_path)
      → 2. catalog_management.create_managed_table(from_file)
      → 3. data_quality.suggest_rules(table)
    """
```

---

## 7. Free Edition Compatibility Matrix

| Feature | Free Edition | Full/Premium | Agent Behavior |
|---------|:---:|:---:|---|
| Unity Catalog | Yes | Yes | Full support |
| Serverless SQL | Yes (2X-Small) | Yes | Use default warehouse |
| Serverless Notebooks | Yes | Yes | Full support |
| Jobs (5 concurrent tasks) | Yes | Yes (higher limits) | Validate before submit |
| Lakeflow Pipelines (1 active) | Yes | Yes (more) | Track active count |
| Volumes | Yes | Yes | Full support |
| Files API | Yes | Yes | Full support |
| External Locations | Limited | Yes | Warn if unavailable |
| Account Console | No | Yes | Skip account-level ops |
| Repos/Git Integration | Yes | Yes | Full support |
| Apps (3 max) | Yes | Yes | Track count |
| Model Serving | Limited | Yes | Out of scope |

---

## 8. Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Language | Python | 3.10+ |
| Databricks SDK | `databricks-sdk` | Latest |
| HTTP Client | `httpx` (via SDK) | Bundled |
| Configuration | YAML + env vars | — |
| Testing | `pytest` + `pytest-mock` | Latest |
| Documentation | Markdown + Mermaid | — |
| Packaging | `pyproject.toml` | PEP 621 |

---

## 9. Project Structure

```
databricks-data-engineering-agent/
├── core/
│   ├── __init__.py
│   ├── auth.py              # Authentication and configuration
│   ├── client.py            # Databricks API client wrapper
│   ├── audit.py             # Audit logging and evidence trail
│   ├── models.py            # Shared data models
│   └── free_edition.py      # Free Edition guardrails
│
├── skills/
│   ├── environment_discovery/
│   │   ├── __init__.py
│   │   ├── SKILL.md         # Skill definition (Claude Code compatible)
│   │   ├── discovery.py     # Workspace introspection
│   │   └── reporter.py      # Discovery report generator
│   │
│   ├── catalog_management/
│   │   ├── __init__.py
│   │   ├── SKILL.md
│   │   ├── catalogs.py      # Catalog CRUD
│   │   ├── schemas.py       # Schema CRUD
│   │   ├── tables.py        # Table CRUD
│   │   ├── volumes.py       # Volume CRUD
│   │   └── layout.py        # Medallion layout generator
│   │
│   ├── medallion_pipelines/
│   │   ├── __init__.py
│   │   ├── SKILL.md
│   │   ├── config_generator.py   # Metadata config row generator
│   │   ├── notebook_generator.py # Pipeline notebook code gen
│   │   ├── lakeflow_generator.py # Lakeflow/DLT pipeline gen
│   │   └── templates/
│   │       ├── bronze_ingestion.py.j2
│   │       ├── bronze_to_silver.py.j2
│   │       └── silver_to_gold.py.j2
│   │
│   ├── data_ingestion/
│   │   ├── __init__.py
│   │   ├── SKILL.md
│   │   ├── file_upload.py    # Files API upload
│   │   ├── api_ingestion.py  # REST API ingestion template
│   │   └── autoloader.py     # Auto Loader config generator
│   │
│   ├── data_quality/
│   │   ├── __init__.py
│   │   ├── SKILL.md
│   │   ├── rule_generator.py     # Auto-suggest DQ rules
│   │   ├── expectations.py       # Lakeflow expectations generator
│   │   ├── validator.py          # Standalone DQ validation
│   │   └── templates/
│   │       └── dq_rules.yaml     # Rule template library
│   │
│   ├── workflow_orchestration/
│   │   ├── __init__.py
│   │   ├── SKILL.md
│   │   ├── jobs.py           # Job CRUD
│   │   ├── runs.py           # Run management
│   │   └── templates.py      # Job template generator
│   │
│   └── documentation_agent/
│       ├── __init__.py
│       ├── SKILL.md
│       ├── data_dictionary.py    # Table/column documentation
│       ├── lineage.py            # Lineage graph generator
│       ├── changelog.py          # Change tracking
│       └── quality_report.py     # DQ report generator
│
├── orchestrator/
│   ├── __init__.py
│   └── orchestrator.py       # Intent routing and skill composition
│
├── config/
│   ├── agent_config.yaml     # Default configuration
│   └── free_edition.yaml     # Free Edition limit definitions
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # Shared fixtures
│   ├── test_auth.py
│   ├── test_discovery.py
│   ├── test_catalog.py
│   ├── test_pipelines.py
│   └── ...
│
├── docs/
│   ├── ARCHITECTURE.md       # This document
│   ├── GETTING_STARTED.md    # Setup and first run
│   ├── SKILLS_REFERENCE.md   # Detailed skill documentation
│   └── FREE_EDITION_GUIDE.md # Working within Free Edition limits
│
├── pyproject.toml
└── README.md
```

---

## 10. Workspace Context

The agent is standalone and does not depend on any pre-existing framework in the repository.

**Discovered workspace state** (from live connection 2024-12-24):

| Catalog | Schemas | Tables | Domain |
|---------|---------|--------|--------|
| `workspace` | cloud_security, default, endpoint | 1 | General |
| `my_catalog` | audit, bronze, silver, gold, error_log, raw | 36 | Insurance (agent, claim, customer, feedback, policy, premium) |
| `project` | data | 2 | SQL utilities |
| `assetbundles` | bronze | 0 | DABs testing |
| `data` | date_dimension, input_data, output_data | 7 | Reference/test data |
| `test_catalog` | bronze, meta, silver | 17 | Medallion testing (ESK vehicle/transport data) |
| `samples` (system) | nyctaxi, tpcds, tpch, bakehouse, wanderbricks, etc. | 100+ | Databricks sample datasets |

**Available for agent testing:**
- `samples.nyctaxi.trips` — NYC Taxi trip data (good for medallion demo)
- `samples.tpch.*` — TPC-H benchmark data (joins, aggregations)
- `samples.bakehouse.*` — Bakehouse sales/reviews (customer analytics)
- `samples.wanderbricks.*` — Travel booking data (complex relationships)

**Agent's own namespace:** The agent will create `agent_test_*` schemas for its test resources, keeping them separate from existing data.

---

## 11. Implementation Phases

### Phase 1: Foundation (Core + Discovery)
- Authentication, API client, audit logging
- Environment discovery skill
- Free Edition detection and guardrails
- Unit tests for core layer

### Phase 2: Catalog & Metadata (Catalog Management + Config Generation)
- Unity Catalog CRUD operations
- Medallion layout generator
- Metadata config row generator (the key integration with existing framework)
- Column mapping auto-detection

### Phase 3: Pipeline Generation (Medallion Pipelines + Data Ingestion)
- Notebook code generation from templates
- Lakeflow pipeline definitions
- File upload and API ingestion
- Auto Loader configuration

### Phase 4: Quality & Orchestration (DQ + Workflows)
- DQ rule suggestion engine
- Lakeflow expectations generator
- Job creation and scheduling
- Run monitoring

### Phase 5: Documentation & Polish
- Data dictionary generator
- Lineage graph (Mermaid)
- Quality dashboards
- End-to-end integration tests

---

## 12. API Reference Summary

### Unity Catalog REST API
- **Base:** `/api/2.1/unity-catalog/`
- **Catalogs:** `GET|POST /catalogs`, `GET|PATCH|DELETE /catalogs/{name}`
- **Schemas:** `GET|POST /schemas`, `GET|PATCH|DELETE /schemas/{full_name}`
- **Tables:** `GET|POST /tables`, `GET|DELETE /tables/{full_name}`, `GET /table-summaries`
- **Volumes:** `GET|POST /volumes`, `GET|PATCH|DELETE /volumes/{full_name}`
- **Pagination:** Set `max_results=0`, loop on `next_page_token`

### Jobs API
- **Base:** `/api/2.2/jobs/`
- **CRUD:** `POST create`, `POST delete`, `POST update`, `POST reset`
- **Runs:** `POST run-now`, `POST runs/submit`, `GET runs/get`, `GET runs/list`, `POST runs/cancel`

### Pipelines API
- **Base:** `/api/2.0/pipelines/`
- **CRUD:** `POST /pipelines`, `GET|PUT|DELETE /pipelines/{id}`
- **Updates:** `POST /pipelines/{id}/updates` (start), `GET /pipelines/{id}/updates`

### Files API
- **Base:** `/api/3.0/fs/`
- **Files:** `PUT /files/{path}` (upload ≤5GB), `GET /files/{path}` (download), `DELETE /files/{path}`
- **Directories:** `GET /directories/{path}`, `PUT /directories/{path}` (create), `DELETE /directories/{path}`
- **Multipart:** Initiate → Upload parts (≥5MB each) → Complete

### Authentication
- **Preferred:** OAuth M2M (service principal) — `POST /oidc/v1/token` with client credentials
- **Supported:** Personal Access Token (PAT) — `Authorization: Bearer <token>` header
- **Free Edition:** PAT is the practical choice (no account console for OAuth setup)

---

## 13. Research Sources

- [Unity Catalog REST API — Catalogs](https://docs.databricks.com/api/uc-catalogs/v1/catalog)
- [Unity Catalog REST API — Schemas](https://docs.databricks.com/api/uc-schemas/v1/schema)
- [Unity Catalog REST API — Tables](https://docs.databricks.com/api/uc-tables/v1/table)
- [Databricks Free Edition Limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
- [Databricks SDK for Python](https://docs.databricks.com/aws/en/dev-tools/sdk-python)
- [databricks/databricks-agent-skills (GitHub)](https://github.com/databricks/databricks-agent-skills)
- [Lakeflow Pipeline Expectations](https://docs.databricks.com/aws/en/ldp/expectations)
- [Files API — Upload](https://docs.databricks.com/api/files/v3/upload-file)
- [Jobs API — Create](https://docs.databricks.com/api/jobs/v2/create-job.md)
- [Delta Lake Medallion Architecture](https://docs.databricks.com/aws/en/lakehouse-architecture/deployment-guide/delta-lake)
- [Databricks Authentication](https://docs.databricks.com/aws/en/dev-tools/auth)
- [Databricks Free Edition Guide](https://tecyfy.com/blog/ultimate-guide-to-databricks-free-edition-permanent-no-cost-lakehouse-june-2025)
- [What happened to Delta Live Tables](https://docs.databricks.com/aws/en/ldp/concepts/where-is-dlt)
