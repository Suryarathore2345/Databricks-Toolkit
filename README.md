# Databricks-Toolkit

A comprehensive toolkit for Databricks data engineering — from metadata-driven medallion pipelines to a modular AI agent.

## Projects

### 1. [Metadata Driven Medallion Framework](Metadata%20Driven%20Medallion%20Framwework/)

Production-grade, metadata-driven Bronze→Silver pipeline with:
- **SCD1/SCD2** merge patterns
- **FULL/INCREMENTAL** load types with watermark tracking
- **NATURAL/HASH** primary key strategies
- **Config-controlled** column mapping and transformations
- **Data quality** checks with configurable severity (HIGH/MEDIUM/LOW)
- **Audit logging** with full run metrics
- **Error logging** with serialized failing records

### 2. [Databricks Data Engineering Agent](databricks-data-engineering-agent/)

A modular agent with seven focused skills:

| Skill | Description |
|-------|-------------|
| Environment Discovery | Workspace introspection and capability mapping |
| Catalog Management | Unity Catalog CRUD and medallion layout generation |
| Medallion Pipelines | Auto-generate metadata configs that drive the pipeline framework |
| Data Ingestion | File upload, API ingestion, Auto Loader configuration |
| Data Quality | Rule suggestion, Lakeflow expectations, validation and reporting |
| Workflow Orchestration | Jobs API — scheduling, dependencies, monitoring |
| Documentation Agent | Data dictionaries, lineage maps, quality reports |

**Status:** Design complete — see [ARCHITECTURE.md](databricks-data-engineering-agent/docs/ARCHITECTURE.md)

**Target:** Databricks Free Edition with production-grade standards

## How They Connect

The agent **generates the metadata** that drives the pipeline framework:
- `metadata_silver_config` rows from source table introspection
- `metadata_column_config` rows with auto-detected types and transformations
- `meta_data_quality` rules suggested from column patterns
- New pipeline notebook instances following the same Bronze→Silver pattern

```
Agent (generates config) → Metadata Tables → Pipeline Framework (executes)
```
