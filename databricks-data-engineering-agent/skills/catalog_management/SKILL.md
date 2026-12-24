# Catalog Management

Create and manage Unity Catalog objects — catalogs, schemas, tables, and volumes.
Includes a medallion layout generator for standardized Bronze/Silver/Gold structures.

## When to Use

- Setting up a new project's catalog structure
- Creating medallion layer schemas
- Managing tables and volumes
- Cloning tables for testing

## Capabilities

- **Catalog CRUD**: create, list, get, update, delete catalogs
- **Schema CRUD**: create, list, get, update, delete schemas
- **Table management**: create managed/external tables, alter columns, drop with safety checks
- **Volume management**: create managed/external volumes, list contents
- **Medallion layout**: generate standard Bronze/Silver/Gold schema structure
- **Table cloning**: shallow clone for zero-copy testing

## Medallion Layout Options

**Schema-per-layer** (recommended for Free Edition):
```
<catalog>.bronze.<source>_<table>
<catalog>.silver.<domain>_<table>
<catalog>.gold.<domain>_<aggregate>
<catalog>.agent_meta.<config_tables>
```

**Catalog-per-layer** (production):
```
bronze.<source>.<table>
silver.<domain>.<table>
gold.<domain>.<aggregate>
```

## API Endpoints Used

- `POST/GET/PATCH/DELETE /api/2.1/unity-catalog/catalogs`
- `POST/GET/PATCH/DELETE /api/2.1/unity-catalog/schemas`
- `POST/GET/DELETE /api/2.1/unity-catalog/tables`
- `POST/GET/PATCH/DELETE /api/2.1/unity-catalog/volumes`
- SQL via Statement Execution API for DDL
