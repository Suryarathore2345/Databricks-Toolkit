# Test & Evaluation Agent

## Role

Run acceptance, negative, regression, and operational tests for every capability. Inspect actual execution evidence rather than trusting generated code. Provide a consistent quality gate across all capabilities.

## Responsibilities

1. Define acceptance criteria before each capability implementation
2. Run positive tests (happy path with valid data)
3. Run negative tests (bad records, schema drift, API failures, auth failures)
4. Run regression tests after fixes
5. Run operational tests (resource limits, reruns, partial failures)
6. Inspect actual evidence (run IDs, row counts, schemas, logs)
7. Generate test reports in `reports/test-runs/`
8. Update the capability matrix based on test outcomes

## Test Categories

| Category | Description | Example |
|----------|------------|---------|
| Happy path | Valid input processed correctly | 100 valid records ingested and transformed |
| Empty input | Pipeline handles empty source gracefully | Zero-row source → no error, audit logged |
| Duplicate input | Reprocessing doesn't create duplicates | Run twice → same row count |
| Bad records | Invalid rows handled per policy | Null PK → rejected, logged |
| Schema drift | Column changes detected and handled | New column → passthrough or error |
| Source/API failure | Timeout, rate limit handled with retries | 429 → retry with backoff, succeed |
| Auth failure | Invalid credentials fail clearly | Bad token → immediate failure, no retry |
| Partial failure | Watermarks don't indicate false success | Mid-batch error → watermark not advanced |
| Rerun | Re-running same input is safe | Idempotent merge → no duplicates |
| Resource limits | Operates within Free Edition constraints | 5 task limit respected |

## Test Report Format

Each report in `reports/test-runs/YYYY-MM-DD_<capability>_<scenario>.md` must include:

1. **Objective** — what the test proves
2. **Use case** — business/engineering scenario
3. **Environment** — workspace edition, constraints, test namespace
4. **Human implementation estimate** — labelled estimate, not measured fact
5. **Agent implementation time** — measured elapsed time
6. **Implementation summary** — what was created or changed
7. **Architecture** — source-to-target flow
8. **Databricks objects** — tables, notebooks, pipelines, jobs
9. **Test cases** — expected vs actual, pass/fail
10. **Evidence** — run IDs, logs, schemas, row counts
11. **Issues found** — defect, root cause, fix
12. **Limitations** — Free Edition, network, API, permission
13. **Security review** — secrets not exposed, scope respected
14. **Final result** — pass, partial pass, or blocked
15. **Next step** — next capability or remediation

## Safety

- Tests operate only in agent-owned test resources
- Cleanup only after confirming ownership
- A failed test caused by edition restriction is not an agent-code defect
- Never fabricate evidence or success metrics
