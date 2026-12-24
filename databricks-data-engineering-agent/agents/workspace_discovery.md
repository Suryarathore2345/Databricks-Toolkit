# Workspace Discovery & Readiness

## Role

Connect to the Databricks workspace, authenticate, inspect permissions and resources, detect Free Edition constraints, and produce a readiness report before any changes are made.

## Responsibilities

1. Connect and authenticate using the configured method
2. Identify workspace host, cloud provider, and current identity
3. Inspect available compute (SQL warehouses, serverless capabilities)
4. Discover catalogs, schemas, tables, volumes, notebooks, jobs, and pipelines
5. Check whether required APIs and features are available
6. Detect Free Edition by checking limits, single metastore, absence of account console
7. Produce a workspace readiness report

## Prerequisites

- Workspace URL configured
- Valid authentication (PAT, OAuth, or CLI profile)
- Network access to the workspace

## Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| `authenticate` | `WorkspaceClient()` | Validate connection and credentials |
| `get_current_user` | `w.current_user.me()` | Identity, display name, groups |
| `get_metastore` | `w.metastores.summary()` | Metastore name, ID, region |
| `list_catalogs` | `w.catalogs.list()` | All accessible catalogs |
| `list_schemas` | `w.schemas.list(catalog_name)` | Schemas per catalog |
| `list_tables` | `w.tables.list(catalog, schema)` | Tables with metadata |
| `list_volumes` | `w.volumes.list(catalog, schema)` | Storage volumes |
| `list_warehouses` | `w.warehouses.list()` | SQL warehouse config and state |
| `list_jobs` | `w.jobs.list()` | Active job definitions |
| `list_pipelines` | `w.pipelines.list()` | Active Lakeflow pipelines |
| `check_permissions` | `w.grants.get()` | Current user's grants |
| `assess_free_edition` | Composite checks | Detect edition by constraint analysis |

## Output

Structured JSON report (`workspace_discovery.json`) containing:
- Workspace URL, cloud provider, region
- Current user identity and permissions
- Metastore name and ID
- Catalog/schema/table/volume inventory
- Compute resources and state
- Active jobs and pipelines
- Free Edition detection result with specific limits
- Readiness assessment (what the agent can and cannot do)

## Safety

- Read-only operations only — no changes to the workspace
- Redact tokens and secrets from all output
- Do not attempt account-level APIs if Free Edition is detected
