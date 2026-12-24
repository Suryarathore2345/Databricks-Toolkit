"""Audit logging and evidence trail for all agent operations."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from .models import AgentConfig, AuditRecord, OperationStatus

logger = logging.getLogger(__name__)


class AuditLogger:
    """Records every agent operation for traceability."""

    def __init__(self, config: AgentConfig, log_dir: Optional[str] = None):
        self.config = config
        self.log_dir = Path(log_dir) if log_dir else Path.cwd() / "agent_audit_logs"
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self._records: list[AuditRecord] = []

    def start_operation(self, skill: str, action: str, parameters: dict) -> AuditRecord:
        """Create and return a new audit record for an operation."""
        record = AuditRecord(
            skill=skill,
            action=action,
            parameters=parameters,
            started_at=datetime.utcnow(),
        )
        return record

    def complete_operation(
        self,
        record: AuditRecord,
        result: dict = None,
        evidence: dict = None,
        status: OperationStatus = OperationStatus.SUCCESS,
        error_message: str = None,
    ) -> AuditRecord:
        """Mark an operation as complete and persist the record."""
        record.completed_at = datetime.utcnow()
        record.status = status
        record.result = result or {}
        record.evidence = evidence or {}
        record.error_message = error_message
        self._records.append(record)
        self._write_to_file(record)
        return record

    def _write_to_file(self, record: AuditRecord):
        """Append audit record to a JSON Lines file."""
        log_file = self.log_dir / f"audit_{datetime.utcnow().strftime('%Y%m%d')}.jsonl"
        entry = {
            "operation_id": record.operation_id,
            "skill": record.skill,
            "action": record.action,
            "parameters": _safe_serialize(record.parameters),
            "result": _safe_serialize(record.result),
            "status": record.status.value,
            "started_at": record.started_at.isoformat(),
            "completed_at": record.completed_at.isoformat() if record.completed_at else None,
            "error_message": record.error_message,
            "evidence": _safe_serialize(record.evidence),
        }
        with open(log_file, "a") as f:
            f.write(json.dumps(entry, default=str) + "\n")

    def get_records(self, skill: str = None, status: OperationStatus = None) -> list[AuditRecord]:
        """Filter audit records by skill and/or status."""
        records = self._records
        if skill:
            records = [r for r in records if r.skill == skill]
        if status:
            records = [r for r in records if r.status == status]
        return records


def _safe_serialize(obj) -> dict:
    """Convert an object to a JSON-safe dict."""
    if isinstance(obj, dict):
        return {k: str(v) if not isinstance(v, (dict, list, str, int, float, bool, type(None))) else v
                for k, v in obj.items()}
    return {}
