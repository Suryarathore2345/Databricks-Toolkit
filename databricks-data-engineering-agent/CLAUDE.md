# Databricks Data Engineering Agent

## Project Overview

This is a modular Databricks Data Engineering Agent — a collection of focused, testable capabilities (sub-agents/skills) coordinated by a main orchestrator. It performs the practical work of a data engineer inside a Databricks workspace.

**Target platform:** Databricks Free Edition (testing), production Databricks (goal)
**Primary interface:** Databricks SDK + REST APIs (not UI clicks)

## Architecture

- `agents/` — Markdown definitions for each sub-agent describing responsibilities, interfaces, and decision trees
- `skills/` — Implementation code for each capability, each with its own `SKILL.md`
- `core/` — Shared infrastructure: auth, API client, audit logging, models, Free Edition guardrails
- `src/` — Reusable library code: connectors, ingestion, transformations, quality
- `orchestrator/` — Intent routing and skill composition
- `databricks/` — Notebooks, pipeline definitions, and DABs resources for deployment to Databricks
- `config/` — YAML configuration templates (never committed with real credentials)
- `tests/` — Unit, integration, data quality, and acceptance tests
- `research/` — Research findings and documentation index
- `reports/` — Capability matrix, test run reports, and decision log
- `datasets/` — Dataset manifests (not the data files themselves)

## Development Rules

1. **Credentials:** Never hard-code workspace URLs, tokens, catalog names, or environment-specific paths. Use environment variables or config files in `.gitignore`.
2. **Idempotency:** Every operation must be safe to re-run. Use `CREATE IF NOT EXISTS`, MERGE/upsert patterns.
3. **Free Edition:** Validate all operations against Free Edition limits before execution (1 SQL warehouse, 5 concurrent tasks, 1 active pipeline per type).
4. **Evidence trail:** Every skill operation produces a structured audit record.
5. **Testing:** Each capability must have acceptance criteria defined before implementation. Capture evidence (run IDs, row counts, schemas).
6. **No swallowed exceptions:** Every error must be logged with the original cause preserved.
7. **Bounded retries:** Only retry transient failures (429, 503). Max 3 retries with exponential backoff. Never retry auth failures.

## Naming Conventions

- Skill directories: `kebab-case` (e.g., `sql-and-objects`)
- Python files: `snake_case` (e.g., `config_generator.py`)
- Classes: `PascalCase` (e.g., `MetadataConfigGenerator`)
- Databricks objects: `snake_case` with prefix (e.g., `agent_meta.pipeline_audit_log`)
- Test resources: Prefix with `agent_test_` for safe cleanup

## Key Dependencies

- `databricks-sdk` — Primary Databricks API client
- `pyyaml` — Configuration management
- `jinja2` — Template-based code generation
- `pytest` — Testing framework
