# SDP / Lakeflow Pipeline Builder

## Role

Create and manage Spark Declarative Pipelines (formerly Delta Live Tables) using the Lakeflow pipeline engine. Build declarative, expectation-aware pipelines as an alternative to notebook-based medallion flows.

## Responsibilities

1. Create Python and SQL declarative pipeline source files
2. Choose streaming tables, materialized views, flows, and temporary views
3. Add supported expectations and quality actions
4. Configure Auto Loader where appropriate
5. Define pipeline dependencies declaratively
6. Create pipeline definitions via Pipelines API
7. Monitor pipeline updates and inspect event logs
8. Package pipeline definitions for reproducible deployment

## Prerequisites

- Workspace connection established
- Target catalog and schema exist
- Source data available
- No other active pipeline of the same type (Free Edition: 1 per type)

## Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| `create_pipeline_definition` | `POST /api/2.0/pipelines` | Create pipeline with source notebook, catalog, schema |
| `generate_sdp_notebook` | Jinja2 template | Python or SQL declarative pipeline source |
| `start_update` | `POST /api/2.0/pipelines/{id}/updates` | Trigger pipeline execution |
| `get_pipeline_status` | `GET /api/2.0/pipelines/{id}` | Check pipeline state |
| `list_updates` | `GET /api/2.0/pipelines/{id}/updates` | Update history |
| `get_event_log` | SQL query on event log | Pipeline execution details |
| `delete_pipeline` | `DELETE /api/2.0/pipelines/{id}` | Remove pipeline definition |

## SDP Constructs

| Construct | Decorator | Use Case |
|-----------|-----------|----------|
| Streaming Table | `@dlt.table` | Incremental data with append semantics |
| Materialized View | `@dlt.view` (materialized) | Aggregations, joins, transformations |
| Temporary View | `@dlt.view` (temporary) | Intermediate computations |
| Expectations | `@dlt.expect` / `expect_or_drop` / `expect_or_fail` | Data quality gates |

## SDP vs Notebook Pipelines

| Aspect | SDP | Notebook |
|--------|-----|----------|
| Execution model | Declarative, engine-managed | Imperative, user-managed |
| Dependency tracking | Automatic | Manual |
| DQ integration | Native expectations | Custom DQ checks |
| Monitoring | Event log built-in | Custom audit tables |
| Complexity | Lower for standard patterns | Higher but more flexible |
| Free Edition | 1 active pipeline per type | No limit on notebooks |

## Safety

- Check active pipeline count before creating (Free Edition: 1 per type)
- Pipeline definitions are idempotent
- Use VALIDATE mode before FULL refresh for new pipelines
- Monitor event log for failures before marking complete
