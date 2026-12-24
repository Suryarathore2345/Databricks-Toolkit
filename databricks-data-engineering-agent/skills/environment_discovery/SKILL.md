# Environment Discovery

Introspect a Databricks workspace to build a complete capability map.

## When to Use

- First step when connecting to a new workspace
- Before running any other skill (to validate prerequisites)
- When diagnosing permission or configuration issues

## Capabilities

- **Workspace info**: URL, cloud provider, region, current user
- **Metastore**: metastore ID, name, owner
- **Catalogs**: list all accessible catalogs with descriptions
- **Schemas**: list schemas within each catalog
- **Tables**: inventory with row counts (using `omit_columns=true` for performance)
- **Volumes**: storage volumes with sizes
- **Compute**: SQL warehouses (count, size, status)
- **Jobs**: active jobs and recent runs
- **Pipelines**: active Lakeflow/DLT pipelines
- **Permissions**: current user's grants on key objects
- **Free Edition detection**: heuristic check for Free Edition limits

## Output

A structured `workspace_discovery.json` report saved to the agent metadata schema.

## API Endpoints Used

- `WorkspaceClient.current_user.me()`
- `GET /api/2.1/unity-catalog/metastore_summary`
- `GET /api/2.1/unity-catalog/catalogs`
- `GET /api/2.1/unity-catalog/schemas`
- `GET /api/2.1/unity-catalog/tables` (with `omit_columns=true`)
- `GET /api/2.1/unity-catalog/volumes`
- `WorkspaceClient.warehouses.list()`
- `WorkspaceClient.jobs.list()`
- `WorkspaceClient.pipelines.list()`
