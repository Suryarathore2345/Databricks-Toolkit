"""Metadata config generator — auto-generates pipeline configuration from source table introspection."""

import re
import logging
from typing import Optional

from ...core.client import DatabricksAgentClient
from ...core.models import (
    SilverConfig, ColumnConfig, DQRule,
    LoadType, WriteMode, SCDType, PKStrategy, Severity, OperationStatus,
)

logger = logging.getLogger(__name__)

PK_PATTERNS = re.compile(r"^(id|.*_id|pk|.*_pk|.*_key)$", re.IGNORECASE)
WATERMARK_PATTERNS = re.compile(
    r"^(modified.*|updated.*|last_changed.*|changed_at|modified_at|updated_at|"
    r"last_modified|last_update|change_date|update_date)$",
    re.IGNORECASE,
)
PII_PATTERNS = re.compile(
    r"(email|phone|mobile|ssn|social_security|aadhar|aadhaar|pan_number|"
    r"credit_card|bank_account|passport|driver_license|dob|date_of_birth)",
    re.IGNORECASE,
)
ACTIVE_FILTER_PATTERNS = re.compile(
    r"^(is_delete|isdelete|is_deleted|deleted|is_active|isactive|soft_delete|"
    r"is_removed|is_archived)$",
    re.IGNORECASE,
)
TIMESTAMP_TYPES = {"TIMESTAMP", "TIMESTAMP_NTZ", "TIMESTAMP_LTZ", "DATE", "DATETIME"}

SOURCE_TO_TARGET_TYPE = {
    "TINYINT": "INT",
    "SMALLINT": "INT",
    "INT": "INT",
    "INTEGER": "INT",
    "BIGINT": "BIGINT",
    "LONG": "BIGINT",
    "FLOAT": "FLOAT",
    "DOUBLE": "DOUBLE",
    "DECIMAL": "DECIMAL",
    "NUMERIC": "DECIMAL",
    "STRING": "STRING",
    "VARCHAR": "STRING",
    "CHAR": "STRING",
    "BINARY": "STRING",
    "BOOLEAN": "BOOLEAN",
    "BOOL": "BOOLEAN",
    "DATE": "DATE",
    "TIMESTAMP": "TIMESTAMP",
    "TIMESTAMP_NTZ": "TIMESTAMP",
    "TIMESTAMP_LTZ": "TIMESTAMP",
    "ARRAY": "STRING",
    "MAP": "STRING",
    "STRUCT": "STRING",
}


def to_snake_case(name: str) -> str:
    """Convert CamelCase or mixed-case to snake_case."""
    s1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    s2 = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1)
    return s2.lower().replace(" ", "_").replace("-", "_")


class MetadataConfigGenerator:
    """Auto-generates metadata config rows from source table introspection."""

    def __init__(self, client: DatabricksAgentClient):
        self.client = client
        self.skill_name = "medallion-pipelines"

    def generate_config(
        self,
        source_catalog: str,
        source_schema: str,
        source_table: str,
        target_schema: str = "silver",
        target_table: Optional[str] = None,
        source_system: Optional[str] = None,
        load_type: LoadType = LoadType.FULL,
        write_mode: WriteMode = WriteMode.UPSERT,
        scd_type: SCDType = SCDType.SCD1,
        warehouse_id: str = None,
    ) -> dict:
        """
        Introspect a source table and generate all metadata config rows.

        Returns:
            {
                "silver_config": SilverConfig,
                "column_configs": [ColumnConfig, ...],
                "dq_rules": [DQRule, ...],
                "detected": {
                    "primary_key": str,
                    "watermark_column": str,
                    "pii_columns": [str],
                    "active_filter": {"column": str, "value": str},
                }
            }
        """
        audit = self.client.audit.start_operation(
            self.skill_name,
            "generate_config",
            {
                "source": f"{source_catalog}.{source_schema}.{source_table}",
                "target_schema": target_schema,
            },
        )

        try:
            columns = self._describe_table(source_catalog, source_schema, source_table, warehouse_id)
            if not columns:
                raise ValueError(f"No columns found for {source_catalog}.{source_schema}.{source_table}")

            resolved_target = target_table or to_snake_case(source_table)
            resolved_system = source_system or source_schema

            detected = self._detect_patterns(columns)
            pk = detected["primary_key"]
            pk_strategy = PKStrategy.NATURAL if pk else PKStrategy.HASH

            silver_config = SilverConfig(
                source_system=resolved_system,
                source_schema=source_schema,
                source_table=source_table,
                target_schema=target_schema,
                target_table=resolved_target,
                load_type=load_type,
                write_mode=write_mode,
                scd_type=scd_type,
                primary_key=pk or to_snake_case(columns[0]["name"]),
                pk_strategy=pk_strategy,
                hash_columns=",".join(c["name"] for c in columns[:3]) if not pk else None,
                hash_column_name="surrogate_key" if not pk else None,
                watermark_column=detected["watermark_column"],
                active_filter_column=detected.get("active_filter", {}).get("column"),
                active_filter_value=detected.get("active_filter", {}).get("value"),
            )

            column_configs = []
            for i, col in enumerate(columns):
                base_type = col["type"].upper().split("(")[0].strip()
                target_type = SOURCE_TO_TARGET_TYPE.get(base_type, "STRING")
                if "DECIMAL" in col["type"].upper() and "(" in col["type"]:
                    target_type = col["type"].upper()

                transformation = None
                target_col = to_snake_case(col["name"])
                if base_type in ("STRING", "VARCHAR", "CHAR"):
                    transformation = "TRIM"
                if PII_PATTERNS.search(col["name"]):
                    transformation = transformation or "TRIM"

                column_configs.append(ColumnConfig(
                    source_schema=source_schema,
                    source_table=source_table,
                    target_schema=target_schema,
                    target_table=resolved_target,
                    source_column=col["name"],
                    target_column=target_col,
                    source_data_type=col["type"],
                    target_data_type=target_type,
                    transformation=transformation,
                    nullable_flag=col.get("nullable", True),
                    is_pii=bool(PII_PATTERNS.search(col["name"])),
                    column_sequence=i + 1,
                ))

            dq_rules = self._suggest_dq_rules(columns, source_table, resolved_target)

            result = {
                "silver_config": silver_config,
                "column_configs": column_configs,
                "dq_rules": dq_rules,
                "detected": detected,
            }

            self.client.audit.complete_operation(
                audit,
                result={
                    "columns": len(column_configs),
                    "dq_rules": len(dq_rules),
                    "pk": pk,
                    "watermark": detected["watermark_column"],
                },
                evidence={"source_columns": len(columns)},
                status=OperationStatus.SUCCESS,
            )
            return result

        except Exception as e:
            self.client.audit.complete_operation(
                audit, status=OperationStatus.FAILED, error_message=str(e)
            )
            raise

    def _describe_table(self, catalog, schema, table, warehouse_id) -> list[dict]:
        """Get column metadata via DESCRIBE TABLE."""
        sql = f"DESCRIBE TABLE {catalog}.{schema}.{table}"
        rows = self.client.execute_sql(sql, warehouse_id=warehouse_id)
        columns = []
        for row in rows:
            name = row.get("col_name", "")
            if name and not name.startswith("#") and name not in ("", " "):
                columns.append({
                    "name": name,
                    "type": row.get("data_type", "STRING"),
                    "comment": row.get("comment", ""),
                    "nullable": True,
                })
        return columns

    def _detect_patterns(self, columns: list[dict]) -> dict:
        """Auto-detect PK, watermark, PII, and active filter columns."""
        detected = {
            "primary_key": None,
            "watermark_column": None,
            "pii_columns": [],
            "active_filter": {},
        }

        for col in columns:
            name = col["name"]
            col_type = col["type"].upper().split("(")[0].strip()

            if PK_PATTERNS.match(name) and not detected["primary_key"]:
                detected["primary_key"] = name

            if (WATERMARK_PATTERNS.match(name) or col_type in TIMESTAMP_TYPES) and not detected["watermark_column"]:
                if WATERMARK_PATTERNS.match(name):
                    detected["watermark_column"] = name

            if PII_PATTERNS.search(name):
                detected["pii_columns"].append(name)

            if ACTIVE_FILTER_PATTERNS.match(name) and not detected.get("active_filter"):
                value = "false" if "delete" in name.lower() else "true"
                detected["active_filter"] = {"column": name, "value": value}

        if not detected["watermark_column"]:
            for col in columns:
                if col["type"].upper().split("(")[0].strip() in TIMESTAMP_TYPES:
                    detected["watermark_column"] = col["name"]
                    break

        return detected

    def _suggest_dq_rules(self, columns: list[dict], source_table: str, target_table: str) -> list[DQRule]:
        """Suggest DQ rules based on column patterns."""
        rules = []

        for col in columns:
            name = col["name"]
            col_type = col["type"].upper().split("(")[0].strip()
            target_col = to_snake_case(name)

            if PK_PATTERNS.match(name):
                rules.append(DQRule(
                    source_table_name=source_table,
                    target_table_name=target_table,
                    source_column=name,
                    target_column=target_col,
                    rule_type="NOT_NULL",
                    rule_expression=f"{target_col} IS NOT NULL",
                    severity=Severity.HIGH,
                ))

            if PII_PATTERNS.search(name) and col_type in ("STRING", "VARCHAR"):
                rules.append(DQRule(
                    source_table_name=source_table,
                    target_table_name=target_table,
                    source_column=name,
                    target_column=target_col,
                    rule_type="STRING",
                    rule_expression=f"LENGTH(TRIM({target_col})) > 0 OR {target_col} IS NULL",
                    severity=Severity.MEDIUM,
                ))

            if col_type in TIMESTAMP_TYPES:
                rules.append(DQRule(
                    source_table_name=source_table,
                    target_table_name=target_table,
                    source_column=name,
                    target_column=target_col,
                    rule_type="DATE",
                    rule_expression=f"{target_col} <= current_timestamp()",
                    severity=Severity.MEDIUM,
                ))

        return rules
