"""Shared data models for the Databricks Data Engineering Agent."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
import uuid


class AuthType(Enum):
    PAT = "pat"
    OAUTH_M2M = "oauth_m2m"
    PROFILE = "profile"


class LoadType(Enum):
    FULL = "FULL"
    INCREMENTAL = "INCREMENTAL"


class WriteMode(Enum):
    UPSERT = "UPSERT"
    OVERWRITE = "OVERWRITE"
    DELSERT = "DELSERT"


class SCDType(Enum):
    SCD1 = "SCD1"
    SCD2 = "SCD2"
    NA = "NA"


class PKStrategy(Enum):
    NATURAL = "NATURAL"
    HASH = "HASH"


class Severity(Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class OperationStatus(Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"


@dataclass
class AgentConfig:
    host: str
    token: str
    auth_type: AuthType = AuthType.PAT
    default_catalog: str = "main"
    default_schema: str = "default"
    free_edition: bool = True
    meta_schema: str = "agent_meta"


@dataclass
class AuditRecord:
    skill: str
    action: str
    parameters: dict
    result: dict = field(default_factory=dict)
    status: OperationStatus = OperationStatus.SUCCESS
    started_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    evidence: dict = field(default_factory=dict)
    operation_id: str = field(default_factory=lambda: str(uuid.uuid4()))


@dataclass
class SilverConfig:
    source_system: str
    source_schema: str
    source_table: str
    target_schema: str
    target_table: str
    load_type: LoadType = LoadType.FULL
    write_mode: WriteMode = WriteMode.UPSERT
    scd_type: SCDType = SCDType.SCD1
    primary_key: str = ""
    pk_strategy: PKStrategy = PKStrategy.NATURAL
    hash_columns: Optional[str] = None
    hash_column_name: Optional[str] = None
    watermark_column: Optional[str] = None
    filter_condition: Optional[str] = None
    active_filter_column: Optional[str] = None
    active_filter_value: Optional[str] = None
    is_active: bool = True
    load_sequence: int = 1


@dataclass
class ColumnConfig:
    source_schema: str
    source_table: str
    target_schema: str
    target_table: str
    source_column: str
    target_column: str
    source_data_type: str
    target_data_type: str
    transformation: Optional[str] = None
    nullable_flag: bool = True
    is_pii: bool = False
    column_sequence: int = 0
    is_active: bool = True


@dataclass
class DQRule:
    source_table_name: str
    target_table_name: str
    source_column: str
    target_column: str
    rule_type: str
    rule_expression: str
    severity: Severity = Severity.MEDIUM
    is_active: bool = True


@dataclass
class WorkspaceInfo:
    host: str
    workspace_id: Optional[str] = None
    cloud_provider: Optional[str] = None
    metastore_id: Optional[str] = None
    metastore_name: Optional[str] = None
    current_user: Optional[str] = None
    is_free_edition: bool = False
    catalogs: list = field(default_factory=list)
    warehouses: list = field(default_factory=list)
    active_jobs: int = 0
    active_pipelines: int = 0


FREE_EDITION_LIMITS = {
    "max_sql_warehouses": 1,
    "max_warehouse_size": "2X-Small",
    "max_concurrent_tasks": 5,
    "max_active_pipelines_per_type": 1,
    "max_apps": 3,
    "max_lakebase_projects": 1,
}
