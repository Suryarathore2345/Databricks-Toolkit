# Documentation Agent

Auto-generate documentation with evidence for every operation performed by the agent.

## When to Use

- After setting up a new project (generate data dictionary)
- After pipeline runs (generate quality reports)
- When reviewing data lineage
- When auditing changes

## Capabilities

### Data Dictionary
For each table: columns, types, descriptions, PII flags, DQ rules applied.
Generated as Markdown with optional SQL queries for live dashboards.

### Pipeline Documentation
For each pipeline: source→target mapping, transformation rules,
schedule, SLA, and historical run statistics.

### Lineage Map
Source→Bronze→Silver→Gold dependency graph generated as a Mermaid diagram.
Shows data flow, transformation points, and DQ checkpoints.

### Change Log
Timestamped record of every schema change, config change, and pipeline
modification, sourced from the `pipeline_audit_log` table.

### Quality Report
DQ pass/fail rates, trend charts (textual), violation details.
Sourced from `pipeline_audit_log` and `error_log_table`.

## Output Formats

- Markdown files (committed to repo)
- SQL queries for live AI/BI dashboards
- Mermaid diagrams for lineage visualization
- JSON for programmatic consumption
