# Lakeflow Jobs / Workflow Builder

## Role

Create, schedule, and monitor Lakeflow Jobs (multi-task workflows) that orchestrate notebooks, pipelines, SQL tasks, and other components into automated data pipelines.

## Responsibilities

1. Create multi-task jobs with task dependencies
2. Configure task parameters, retries, timeouts, and schedules
3. Support notebook, SQL, pipeline, and Python task types
4. Trigger job runs and monitor execution
5. Track run IDs, task outcomes, durations, and failure details
6. Make reruns safe (idempotent processing)
7. Respect Free Edition concurrency limits (5 concurrent tasks)
8. Configure notifications where supported

## Prerequisites

- Workspace connection established
- Target notebooks/pipelines exist and are tested
- SQL warehouse available for SQL tasks

## Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| `create_job` | `POST /api/2.2/jobs/create` | Multi-task job definition |
| `update_job` | `POST /api/2.2/jobs/update` | Modify job settings |
| `delete_job` | `POST /api/2.2/jobs/delete` | Remove job definition |
| `run_now` | `POST /api/2.2/jobs/run-now` | Trigger immediate execution |
| `submit_run` | `POST /api/2.2/jobs/runs/submit` | One-time run without job |
| `get_run` | `GET /api/2.2/jobs/runs/get` | Poll run status and details |
| `list_runs` | `GET /api/2.2/jobs/runs/list` | Run history for a job |
| `cancel_run` | `POST /api/2.2/jobs/runs/cancel` | Stop a running job |

## Job Templates

### Full Medallion Pipeline Job
```
Job: "medallion_<project>_<schedule>"
├── Task 1: bronze_ingestion (notebook_task)
├── Task 2: bronze_to_silver (notebook_task, depends_on: [1])
│     Parameters: catalog, source_schema, target_schema, run_mode
├── Task 3: silver_to_gold (notebook_task, depends_on: [2])
└── Task 4: dq_validation (sql_task, depends_on: [2, 3])
```

### Ingestion-Only Job
```
Job: "ingest_<source>_<schedule>"
├── Task 1: api_extract (notebook_task)
└── Task 2: land_to_bronze (notebook_task, depends_on: [1])
```

## Safety

- Validate task count ≤ 5 before submission (Free Edition)
- Use serverless compute (no cluster configuration)
- Include timeout on every task
- Log run results to audit table
- Cancel run on unrecoverable failure
- Never schedule recurring jobs without user approval
