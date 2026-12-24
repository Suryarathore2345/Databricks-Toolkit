# Data Quality Builder

## Role

Define, enforce, and monitor data quality rules using native Lakeflow expectations and standalone validation queries. Evaluate DQX (Databricks Labs) separately.

## Responsibilities

1. Define DQ rules: completeness, validity, uniqueness, referential integrity, freshness, reconciliation
2. Generate Lakeflow expectations (`@expect`, `@expect_or_drop`, `@expect_or_fail`)
3. Generate standalone DQ validation SQL queries
4. Store rule definitions in a documented model
5. Run DQ checks and capture results
6. Produce quality summaries with counts, rates, failures, and diagnostics
7. Support warn, drop, quarantine, and fail behaviours

## Prerequisites

- Target tables exist with data
- SQL warehouse available for validation queries
- Lakeflow pipeline exists (for expectations)

## Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| `suggest_rules` | Pattern analysis | Auto-suggest rules based on column names and types |
| `generate_expectations` | Code generation | Create Lakeflow `@expect` decorators |
| `generate_validation_sql` | Template rendering | Standalone SQL validation queries |
| `run_validation` | SQL execution | Execute DQ checks against tables |
| `store_results` | SQL insert | Write results to DQ audit table |
| `generate_report` | Query + format | Quality summary with pass/fail rates |

## Rule Templates

| Rule Type | Expression Template | Use Case |
|-----------|-------------------|----------|
| `not_null` | `{column} IS NOT NULL` | Required fields |
| `unique` | `COUNT(*) = COUNT(DISTINCT {column})` | Primary keys |
| `range` | `{column} BETWEEN {min} AND {max}` | Numeric bounds |
| `positive` | `{column} > 0` | Positive numbers |
| `date_not_future` | `{column} <= current_date()` | Date sanity |
| `string_not_empty` | `LENGTH(TRIM({column})) > 0` | Non-blank strings |
| `email_format` | `{column} RLIKE '^[^@]+@[^@]+\\.[^@]+$'` | Email validation |
| `referential` | `{column} IN (SELECT {ref_col} FROM {ref_table})` | Foreign keys |
| `freshness` | `MAX({column}) >= current_timestamp() - INTERVAL {hours} HOURS` | Data staleness |
| `row_count` | `COUNT(*) >= {min_rows}` | Minimum volume |

## Safety

- DQ checks are read-only unless quarantine/drop is explicitly configured
- Never fail a pipeline on DQ without explicit user configuration
- Log all DQ results before taking action
