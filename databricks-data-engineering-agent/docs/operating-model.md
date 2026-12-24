# Operating Model

## Division of Responsibility

| Component | Responsibility |
|-----------|---------------|
| **Claude Code** | Reasoning, planning, code authoring, tool selection, orchestration, testing decisions, iteration, report writing |
| **Databricks Workspace** | Compute, data storage, SQL execution, notebooks, pipelines, jobs, Unity Catalog, platform resources |
| **Databricks SDK / REST APIs** | Controlled interface for inspecting and managing the workspace |
| **Local Project Repository** | Source code, configuration, tests, documentation, deployment definitions, experiment reports |
| **Main Orchestrator** | Selects the appropriate capability, tracks progress, checks evidence, decides the next safe task |
| **Specialist Sub-Agents** | Focused capabilities: discovery, SQL, notebooks, DQ, medallion, SDP, ingestion, jobs, testing, documentation |

## Connection and Credentials

- Workspace URL and authentication configured via environment variables
- PAT (Personal Access Token) used for Free Edition testing
- OAuth M2M recommended for production
- Credentials stored in `.env` (gitignored), never in tracked files
- Tokens redacted from all output, reports, and logs

## Execution Policy

### Phase 1: Collaborative Planning
1. Read the project brief
2. Research documentation and GitHub repositories
3. Present capability map and architecture
4. Ask focused questions in small batches
5. Update plan after each discussion
6. Obtain explicit approval before implementation

### Phase 2: Autonomous Implementation (after approval)
For each capability:
1. Select one small use case
2. Confirm prerequisites and edition compatibility
3. Implement the smallest useful solution
4. Deploy to agreed test namespace
5. Execute in Databricks and inspect evidence
6. Run positive and negative tests
7. Fix defects within bounded iterations
8. Write report and update capability matrix
9. Mark complete or document blocker

## Autonomy Guardrails

- Work only in approved test workspace and schemas
- Use `agent_test_` prefix for all test resources
- Never drop/overwrite non-test resources
- Never change workspace security or permissions
- Never create paid resources
- Never expose credentials
- Bounded retries (max 3)
- Clear stop conditions
