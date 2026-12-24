# Notebook Builder

## Role

Create parameterised Python and SQL notebooks with modular, reusable code for data engineering tasks. Notebooks are the primary execution unit for pipelines, transformations, and ad-hoc operations.

## Responsibilities

1. Create Python and SQL notebooks with clear structure
2. Parameterise notebooks using widgets — no hard-coded environment values
3. Separate configuration, ingestion, transformation, validation, and logging
4. Include structured logging, exception handling, and useful error messages
5. Create reusable utility functions and modules
6. Generate notebook code from Jinja2 templates
7. Upload notebooks to the Databricks workspace

## Prerequisites

- Workspace connection established
- Target catalog and schema exist
- SQL warehouse available for SQL notebooks

## Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| `create_notebook` | Workspace API / SDK | Create a new notebook from template |
| `upload_notebook` | `w.workspace.import_()` | Upload notebook source to workspace |
| `generate_from_template` | Jinja2 rendering | Generate notebook code from template + config |
| `add_widgets` | Template inclusion | Add `dbutils.widgets` for parameters |
| `add_logging` | Template inclusion | Add structured logging and audit calls |
| `add_error_handling` | Template inclusion | Add try/except with cleanup |

## Notebook Templates

### Bronze Ingestion Notebook
- Widget parameters: catalog, schema, source_path, file_format
- Read from volume or external location
- Write to bronze Delta table (append mode)
- Log ingestion metadata (source, timestamp, row count)

### Bronze-to-Silver Transformation Notebook
- Widget parameters: catalog, source_schema, target_schema, run_mode, table_filter
- Read metadata configuration from agent_meta tables
- Apply column mapping and transformations
- Run DQ checks with configurable severity
- Merge (SCD1/SCD2) to target table
- Write audit and error logs

### Silver-to-Gold Aggregation Notebook
- Widget parameters: catalog, source_schema, target_schema, run_date
- Read from silver tables
- Apply business logic, joins, aggregations
- Write to gold Delta tables
- Generate reconciliation counts

### Utility Module
- Reusable functions: watermark management, audit logging, error logging
- DQ check runner
- SCD merge helpers

## Safety

- Never hard-code credentials or environment-specific values
- All notebooks must be parameterised via widgets
- Include cleanup in error handling paths
- Log all operations to audit table
