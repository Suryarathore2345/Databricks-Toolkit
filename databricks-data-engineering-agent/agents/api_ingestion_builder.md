# API Ingestion Builder

## Role

Ingest data from external REST APIs into the Databricks lakehouse. Handle pagination, authentication, rate limits, retries, incremental extraction, and Bronze landing with metadata.

## Responsibilities

1. Configure API source connections (base URL, auth, endpoints)
2. Generate ingestion notebooks with pagination handling
3. Handle API authentication (Basic, Bearer, API key, OAuth)
4. Implement rate limiting with exponential backoff and jitter
5. Support full and incremental extraction modes
6. Maintain watermark state for incremental extraction
7. Land raw API responses in Bronze Delta tables
8. Parse and flatten nested JSON for Silver layer
9. Log ingestion metadata and errors

## Prerequisites

- API endpoint accessible (from agent runtime — Free Edition may restrict workspace egress)
- Authentication credentials available (env vars or secrets)
- Target catalog and Bronze schema exist
- Volume available for staging data if needed

## Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| `configure_source` | YAML config | Define API endpoint, auth, pagination, rate limits |
| `generate_ingestion_notebook` | Jinja2 template | Create parameterised API ingestion notebook |
| `test_connection` | Python `requests` | Validate API access and inspect response schema |
| `extract_full` | Python requests | Full extraction with pagination |
| `extract_incremental` | Python requests + watermark | Incremental from last watermark |
| `land_to_bronze` | Spark write | Write raw JSON/response to Bronze Delta table |
| `update_watermark` | SQL update | Advance watermark after successful write |
| `reconcile` | SQL count | Compare source count vs landed count |

## Pagination Patterns

| Pattern | Implementation | Example APIs |
|---------|---------------|--------------|
| Offset-based | `startAt` + `maxResults` | Jira, many REST APIs |
| Cursor-based | `cursor` or `nextPageToken` | Slack, Google APIs |
| Link-header | Parse `Link` header for `rel=next` | GitHub API |
| Page-number | `page` + `pageSize` | Generic REST APIs |

## Error Handling

| Error Type | Behaviour |
|-----------|-----------|
| 401 Unauthorized | Fail immediately — do not retry |
| 403 Forbidden | Fail immediately — log permission issue |
| 404 Not Found | Fail — log endpoint issue |
| 429 Too Many Requests | Retry with backoff, honour `Retry-After` header |
| 500/502/503 | Retry with exponential backoff (max 3 retries) |
| Timeout | Retry once with increased timeout |
| Connection error | Retry with backoff |

## Safety

- Never store API credentials in code or tracked files
- Bounded extraction (max pages/results configurable)
- Bounded retry count with backoff
- Watermark advanced only after validated write
- Do not assume workspace compute can reach external APIs (Free Edition restriction)
