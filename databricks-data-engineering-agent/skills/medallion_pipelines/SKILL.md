# Medallion Pipelines

Generate metadata-driven medallion pipelines. This is the primary integration point
with the existing `Metadata Driven Medallion Framework/` — it auto-generates the
metadata config rows that drive the pipeline notebooks.

## When to Use

- Onboarding a new source system into the lakehouse
- Generating metadata configs for Bronze→Silver pipeline
- Creating Lakeflow/DLT pipeline definitions
- Generating pipeline notebook code from templates

## Capabilities

### Config Generator
Auto-generates rows for:
- `metadata_silver_config` — table-level pipeline configuration
- `metadata_column_config` — column-level mapping and transformation rules
- `meta_data_quality` — suggested DQ rules based on column patterns

Uses heuristics to auto-detect:
- Primary keys (columns named `id`, `*_id`, or with IDENTITY constraint)
- Watermark columns (columns named `modified*`, `updated*`, type TIMESTAMP)
- PII columns (columns matching `*email*`, `*phone*`, `*ssn*`, `*aadhar*`)
- Active/delete filters (columns named `is_delete*`, `is_active`, `status`)
- Target data types (safe source→target type mapping)

### Notebook Generator
Generates pipeline notebooks following the existing Bronze→Silver pattern:
- Widget-parameterized
- Metadata-driven column mapping
- DQ checks with configurable severity
- SCD1/SCD2 merge patterns
- Audit logging

### Lakeflow Pipeline Generator
For declarative pipeline definitions:
- Streaming tables for incremental sources
- Materialized views for aggregations
- Expectations embedded in table definitions

## API Endpoints Used

- SQL via Statement Execution API (DESCRIBE TABLE, INSERT INTO metadata tables)
- `POST /api/2.0/pipelines` (Lakeflow pipeline creation)
