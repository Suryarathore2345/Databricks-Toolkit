"""Workspace discovery — introspect and map a Databricks workspace."""

import logging
from datetime import datetime
from typing import Optional

from ...core.client import DatabricksAgentClient
from ...core.models import WorkspaceInfo, OperationStatus

logger = logging.getLogger(__name__)


class EnvironmentDiscovery:
    """Discovers workspace capabilities, objects, and limits."""

    def __init__(self, client: DatabricksAgentClient):
        self.client = client
        self.skill_name = "environment-discovery"

    def discover_workspace(self) -> WorkspaceInfo:
        """Run full workspace discovery and return structured info."""
        audit = self.client.audit.start_operation(
            self.skill_name, "discover_workspace", {}
        )

        info = WorkspaceInfo(host=self.client.config.host)

        try:
            info.current_user = self._get_current_user()
            info.metastore_id, info.metastore_name = self._get_metastore()
            info.catalogs = self._list_catalogs()
            info.warehouses = self._list_warehouses()
            info.active_jobs = self._count_active_jobs()
            info.active_pipelines = self._count_active_pipelines()
            info.is_free_edition = self._detect_free_edition(info)

            self.client.audit.complete_operation(
                audit,
                result={"catalogs": len(info.catalogs), "warehouses": len(info.warehouses)},
                evidence={"discovered_at": datetime.utcnow().isoformat()},
                status=OperationStatus.SUCCESS,
            )
        except Exception as e:
            self.client.audit.complete_operation(
                audit, status=OperationStatus.FAILED, error_message=str(e)
            )
            raise

        return info

    def _get_current_user(self) -> Optional[str]:
        try:
            me = self.client.ws.current_user.me()
            return me.user_name
        except Exception as e:
            logger.warning("Could not get current user: %s", e)
            return None

    def _get_metastore(self) -> tuple[Optional[str], Optional[str]]:
        try:
            summary = self.client.ws.metastores.summary()
            return summary.metastore_id, summary.name
        except Exception as e:
            logger.warning("Could not get metastore summary: %s", e)
            return None, None

    def _list_catalogs(self) -> list[dict]:
        try:
            catalogs = self.client.list_all(self.client.ws.catalogs.list())
            return [{"name": c.name, "comment": getattr(c, "comment", None)} for c in catalogs]
        except Exception as e:
            logger.warning("Could not list catalogs: %s", e)
            return []

    def _list_warehouses(self) -> list[dict]:
        try:
            warehouses = self.client.list_all(self.client.ws.warehouses.list())
            return [
                {
                    "id": w.id,
                    "name": w.name,
                    "size": getattr(w, "cluster_size", None),
                    "state": str(getattr(w, "state", "UNKNOWN")),
                }
                for w in warehouses
            ]
        except Exception as e:
            logger.warning("Could not list warehouses: %s", e)
            return []

    def _count_active_jobs(self) -> int:
        try:
            jobs = self.client.list_all(self.client.ws.jobs.list())
            return len(jobs)
        except Exception:
            return 0

    def _count_active_pipelines(self) -> int:
        try:
            pipelines = self.client.list_all(self.client.ws.pipelines.list())
            return len([p for p in pipelines if getattr(p, "state", None) == "RUNNING"])
        except Exception:
            return 0

    def _detect_free_edition(self, info: WorkspaceInfo) -> bool:
        """Heuristic: Free Edition has ≤1 warehouse, no account console access."""
        if len(info.warehouses) <= 1:
            for wh in info.warehouses:
                if wh.get("size") in ("2X-Small", "2XSMALL", None):
                    return True
        return False
