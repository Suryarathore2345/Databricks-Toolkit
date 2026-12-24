# Medallion Pipeline Builder

## Role

Design and build Bronze → Silver → Gold medallion data flows. Generate metadata configurations, pipeline notebooks, and orchestration definitions for end-to-end data processing.

## Responsibilities

1. Design medallion schema layout (schema-per-layer for Free Edition)
2. Generate metadata configuration rows for source-to-target mappings
3. Create Bronze ingestion notebooks (file, API, or external sources)
4. Create Bronze-to-Silver transformation notebooks with column mapping, DQ, and merge
5. Create Silver-to-Gold aggregation notebooks
6. Configure audit logging and watermark tracking
7. Package the complete flow for orchestration

## Prerequisites

- Catalog and schemas exist (created by sql-and-objects)
- Source data available (files in volumes or API endpoints configured)
- SQL warehouse available for execution

## Sub-Capabilities

### Metadata Config Generator
- Introspect source table schema using `DESCRIBE TABLE`
- Auto-detect primary keys, watermarks, PII columns, active filters
- Generate `metadata_silver_config`, `metadata_column_config`, `meta_data_quality` rows
- Apply configurable defaults (load_type, write_mode, scd_type)

### Pipeline Code Generator
- Generate parameterised notebooks from Jinja2 templates
- Bronze: source ingestion with metadata columns (_ingested_at, _source_file, _batch_id)
- Silver: column mapping, type casting, DQ checks, dedup, merge (SCD1/SCD2)
- Gold: business aggregations, joins, derived metrics

### Metadata Tables
Agent creates and manages these operational tables:

| Table | Purpose |
|-------|---------|
| `agent_meta.source_config` | Source system connection and extraction settings |
| `agent_meta.object_config` | Target table definitions and merge strategy |
| `agent_meta.pipeline_config` | Pipeline definitions and scheduling |
| `agent_meta.watermark_state` | Incremental extraction state per source |
| `agent_meta.pipeline_audit` | Per-pipeline-run metrics and status |
| `agent_meta.task_audit` | Per-task-run metrics and status |
| `agent_meta.ingestion_audit` | Per-source ingestion metadata |
| `agent_meta.dq_result` | Data quality check outcomes |
| `agent_meta.rejected_record_summary` | DQ failure details per rule |

## Safety

- Idempotent operations: `CREATE TABLE IF NOT EXISTS`, MERGE/upsert patterns
- Watermark advancement only after validated write
- Safety guard against DELSERT on empty source
- Audit every pipeline run
