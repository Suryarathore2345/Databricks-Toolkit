# Data Ingestion

Bring external data into the lakehouse — files, REST APIs, and streaming sources.

## When to Use

- Uploading CSV/JSON/Parquet files to Unity Catalog volumes
- Setting up REST API ingestion into bronze tables
- Configuring Auto Loader for continuous file ingestion

## Capabilities

### File Upload
- Single file upload via Files API (PUT, up to 5GB)
- Multipart upload for large files (initiate/upload/complete)
- Volume directory management (create, list, delete)

### API Ingestion
- Generate Python notebooks that call external REST APIs
- Handle pagination (offset, cursor, link-header patterns)
- Flatten nested JSON responses
- Write to bronze Delta tables in append mode
- Authentication support (API key, Bearer token, Basic auth)

### Auto Loader Configuration
- Generate notebook code for `cloudFiles` streaming
- Configure schema inference and evolution
- Set checkpoint location and trigger intervals

## API Endpoints Used

- `PUT /api/3.0/fs/files/{path}` (upload)
- `POST /api/3.0/fs/files/{path}?action=initiate-multipart-upload` (large files)
- `GET /api/3.0/fs/directories/{path}` (list)
- `PUT /api/3.0/fs/directories/{path}` (create directory)
