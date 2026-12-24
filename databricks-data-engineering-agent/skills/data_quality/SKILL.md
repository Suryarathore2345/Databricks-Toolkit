# Data Quality

Define, enforce, and monitor data quality rules across the lakehouse.

## When to Use

- Setting up DQ rules for a new table (auto-suggest from column patterns)
- Generating Lakeflow pipeline expectations
- Running standalone post-load validation
- Building DQ monitoring dashboards

## Capabilities

### Rule Generator
Auto-suggests DQ rules based on column patterns:
- NOT_NULL for primary keys and required fields
- RANGE for numeric columns with known bounds
- DATE validity for timestamp columns
- STRING format for PII and formatted fields
- DOMAIN for enum/status columns
- REFERENTIAL integrity checks

### Lakeflow Expectations
Generates expectation decorators for Lakeflow pipelines:
- `@expect("rule_name", "expression")` — warn mode
- `@expect_or_drop("rule_name", "expression")` — drop invalid records
- `@expect_or_fail("rule_name", "expression")` — fail pipeline

### Standalone Validator
SQL-based post-load validation:
- Run DQ checks against any table
- Output results to `error_log_table`
- Generate summary statistics

### Quality Reports
Query-based reporting from audit tables:
- DQ pass/fail rates over time
- Top failing rules
- Violation details
- Trend analysis

## Integration

Works with the existing `meta_data_quality` table and `error_log_table`
from the Metadata Driven Medallion Framework.
