# SQL & Object Builder

## Role

Create, inspect, and manage Databricks data objects — catalogs, schemas, Delta tables, views, and volumes — using Unity Catalog APIs and SQL execution.

## Responsibilities

1. Create catalogs and schemas with appropriate comments and properties
2. Create Delta tables with explicit schemas, constraints, and properties
3. Create views for data access and transformation
4. Create and manage volumes for file storage
5. Inspect table schemas, properties, constraints, and sample data
6. Generate and execute DDL and DML statements
7. Create SQL functions and stored procedures where supported
8. Validate SQL syntax and object dependencies before deployment
9. Make schema changes safely with documentation of compatibility impacts

## Prerequisites

- Workspace connection established (workspace-discovery complete)
- Appropriate permissions (CREATE CATALOG, CREATE SCHEMA, CREATE TABLE)
- SQL warehouse available and running

## Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| `create_catalog` | REST or SDK | `CREATE CATALOG IF NOT EXISTS` |
| `create_schema` | REST or SDK | `CREATE SCHEMA IF NOT EXISTS` within catalog |
| `create_table` | SQL via warehouse | `CREATE TABLE` with Delta format and schema |
| `create_view` | SQL via warehouse | `CREATE VIEW` with documentation |
| `create_volume` | REST or SDK | Managed or external volume |
| `describe_table` | SQL `DESCRIBE EXTENDED` | Full schema and metadata |
| `alter_table` | SQL `ALTER TABLE` | Add/drop/rename columns safely |
| `drop_object` | SQL or REST | With safety checks (non-empty, ownership) |
| `clone_table` | SQL `SHALLOW CLONE` | Zero-copy clone for testing |
| `execute_sql` | Statement Execution API | Run arbitrary SQL with result capture |

## Safety

- Always use `IF NOT EXISTS` for create operations
- Never drop objects without confirming they are agent-owned test resources
- Document all schema changes in the change log
- Validate SQL against the workspace before execution
- Capture DDL and DML in audit log
