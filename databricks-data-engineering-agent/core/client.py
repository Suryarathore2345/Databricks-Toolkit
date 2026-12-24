"""Databricks API client wrapper with retry, pagination, and audit logging."""

import time
import logging
from typing import Callable, TypeVar

from databricks.sdk import WorkspaceClient

from .models import AgentConfig, AuditRecord, OperationStatus
from .audit import AuditLogger

logger = logging.getLogger(__name__)
T = TypeVar("T")


class DatabricksAgentClient:
    """Thin wrapper around WorkspaceClient with retry, logging, and pagination."""

    def __init__(self, config: AgentConfig):
        self.config = config
        self.ws = WorkspaceClient(host=config.host, token=config.token)
        self.audit = AuditLogger(config)

    def list_all(self, iterable) -> list:
        """Collect all items from an SDK paginated iterator."""
        results = []
        for item in iterable:
            results.append(item)
        return results

    def execute_with_retry(
        self,
        operation: Callable[..., T],
        *args,
        max_retries: int = 3,
        backoff_base: float = 2.0,
        **kwargs,
    ) -> T:
        """Execute an operation with exponential backoff on retryable errors."""
        last_exception = None
        for attempt in range(max_retries + 1):
            try:
                return operation(*args, **kwargs)
            except Exception as e:
                last_exception = e
                error_str = str(e)
                if "429" in error_str or "503" in error_str:
                    if attempt < max_retries:
                        wait = backoff_base ** attempt
                        logger.warning(
                            "Retryable error (attempt %d/%d), waiting %.1fs: %s",
                            attempt + 1, max_retries, wait, error_str,
                        )
                        time.sleep(wait)
                        continue
                raise
        raise last_exception

    def execute_sql(self, sql: str, warehouse_id: str = None) -> list[dict]:
        """Execute a SQL statement via the Statement Execution API."""
        if warehouse_id is None:
            warehouses = self.list_all(self.ws.warehouses.list())
            if not warehouses:
                raise RuntimeError("No SQL warehouse available. Create one first.")
            warehouse_id = warehouses[0].id

        response = self.ws.statement_execution.execute_statement(
            warehouse_id=warehouse_id,
            statement=sql,
            wait_timeout="30s",
        )
        if response.status and response.status.state.value == "SUCCEEDED":
            if response.result and response.result.data_array:
                columns = [col.name for col in response.manifest.schema.columns]
                return [dict(zip(columns, row)) for row in response.result.data_array]
            return []
        raise RuntimeError(f"SQL execution failed: {response.status}")
