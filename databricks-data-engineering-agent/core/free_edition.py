"""Free Edition guardrails — prevent operations that exceed Free Edition limits."""

import logging
from .models import AgentConfig, FREE_EDITION_LIMITS

logger = logging.getLogger(__name__)


class FreeEditionGuard:
    """Validates operations against Free Edition constraints."""

    def __init__(self, client):
        self.client = client
        self.limits = FREE_EDITION_LIMITS

    def check_warehouse_limit(self) -> dict:
        """Check if creating another SQL warehouse would exceed the limit."""
        warehouses = self.client.list_all(self.client.ws.warehouses.list())
        count = len(warehouses)
        limit = self.limits["max_sql_warehouses"]
        return {
            "current": count,
            "limit": limit,
            "can_create": count < limit,
            "message": f"SQL warehouses: {count}/{limit}" + (
                " — at limit, cannot create more" if count >= limit else ""
            ),
        }

    def check_concurrent_tasks(self, proposed_tasks: int = 1) -> dict:
        """Check if submitting more tasks would exceed the limit."""
        limit = self.limits["max_concurrent_tasks"]
        return {
            "proposed": proposed_tasks,
            "limit": limit,
            "can_submit": proposed_tasks <= limit,
            "message": f"Proposed tasks: {proposed_tasks}/{limit}" + (
                " — exceeds limit" if proposed_tasks > limit else ""
            ),
        }

    def check_pipeline_limit(self) -> dict:
        """Check if creating another pipeline would exceed the limit."""
        pipelines = self.client.list_all(self.client.ws.pipelines.list())
        active = [p for p in pipelines if getattr(p, "state", None) == "RUNNING"]
        count = len(active)
        limit = self.limits["max_active_pipelines_per_type"]
        return {
            "active": count,
            "limit": limit,
            "can_create": count < limit,
            "message": f"Active pipelines: {count}/{limit}" + (
                " — at limit" if count >= limit else ""
            ),
        }

    def run_all_checks(self) -> dict:
        """Run all Free Edition limit checks and return a summary."""
        results = {
            "warehouses": self.check_warehouse_limit(),
            "pipelines": self.check_pipeline_limit(),
        }
        all_ok = all(r.get("can_create", True) for r in results.values())
        results["all_within_limits"] = all_ok
        return results
