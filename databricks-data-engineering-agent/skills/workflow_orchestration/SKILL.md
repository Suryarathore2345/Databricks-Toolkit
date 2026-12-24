# Workflow Orchestration

Create, schedule, and monitor Databricks jobs via the Jobs API.

## When to Use

- Creating multi-task pipeline jobs
- Scheduling recurring data loads
- Monitoring job runs and failures
- Generating orchestration for medallion pipelines

## Capabilities

### Job Management
- Create multi-task jobs with task dependencies
- Update job parameters and schedules
- Delete jobs with confirmation
- List jobs with status

### Run Management
- Trigger immediate job runs
- Submit one-time runs (no job definition)
- Poll run status until completion
- Cancel running jobs
- View run history

### Pipeline Orchestration Templates
Generate multi-task jobs for medallion pipelines:
```
Task 1: bronze_ingestion
  └── Task 2: bronze_to_silver
        ├── Task 3: silver_to_gold
        └── Task 4: dq_validation
```

## Free Edition Constraints

- Maximum 5 concurrent tasks per account
- Agent validates task count before submission
- Uses serverless compute (no cluster configuration needed)

## API Endpoints Used

- `POST /api/2.2/jobs/create`
- `POST /api/2.2/jobs/run-now`
- `POST /api/2.2/jobs/runs/submit`
- `GET /api/2.2/jobs/runs/get`
- `GET /api/2.2/jobs/runs/list`
- `POST /api/2.2/jobs/runs/cancel`
- `POST /api/2.2/jobs/delete`
