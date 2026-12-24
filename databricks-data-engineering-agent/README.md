# Databricks Data Engineering Agent

A modular, metadata-driven agent for Databricks data engineering — built for **Free Edition** compatibility with production-grade standards.

## What It Does

Seven focused skills coordinated by an orchestrator:

| Skill | Purpose |
|-------|---------|
| **Environment Discovery** | Introspect workspace: catalogs, schemas, tables, volumes, compute, permissions |
| **Catalog Management** | Unity Catalog CRUD — create medallion layouts, manage tables and volumes |
| **Medallion Pipelines** | Generate metadata-driven Bronze→Silver→Gold pipelines (builds on existing framework) |
| **Data Ingestion** | Upload files to volumes, generate API ingestion notebooks, configure Auto Loader |
| **Data Quality** | Auto-suggest DQ rules, generate Lakeflow expectations, validate and report |
| **Workflow Orchestration** | Create and schedule multi-task jobs via Jobs API |
| **Documentation Agent** | Auto-generate data dictionaries, lineage maps, quality reports |

## Architecture

```
Orchestrator → Skills → Core Layer → Databricks Workspace
                                      ├── Unity Catalog API
                                      ├── Jobs API
                                      ├── Pipelines API
                                      └── Files API
```

Each skill is independent and can be used standalone or composed.

## Quick Start

```bash
# Install
pip install -e databricks-data-engineering-agent/

# Configure
export DATABRICKS_HOST="https://your-workspace.cloud.databricks.com"
export DATABRICKS_TOKEN="dapi..."

# Discover your workspace
python -m databricks_agent discover

# Generate a medallion layout
python -m databricks_agent create-layout --project myproject --sources erp,crm

# Generate pipeline metadata configs
python -m databricks_agent generate-config --source-table bronze.erp_orders
```

## Integration with Existing Framework

This agent generates the metadata that drives the existing `Metadata Driven Medallion Framework/`:

- **`metadata_silver_config`** — auto-generated from source table introspection
- **`metadata_column_config`** — column mappings with auto-detected types
- **`meta_data_quality`** — DQ rules suggested from column patterns
- **Pipeline notebooks** — new instances of the Bronze→Silver pattern

## Free Edition Guardrails

The agent respects Databricks Free Edition limits:
- 1 SQL warehouse (2X-Small max)
- 5 concurrent job tasks
- 1 active pipeline per type
- Serverless compute only

## Documentation

- [Architecture Design](docs/ARCHITECTURE.md) — full system design and API reference
- [Getting Started](docs/GETTING_STARTED.md) — setup and first run guide
- [Skills Reference](docs/SKILLS_REFERENCE.md) — detailed skill documentation
- [Free Edition Guide](docs/FREE_EDITION_GUIDE.md) — working within limits

## Project Status

**Phase:** Design complete, awaiting approval for implementation.

See [ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full design, implementation phases, and research sources.
