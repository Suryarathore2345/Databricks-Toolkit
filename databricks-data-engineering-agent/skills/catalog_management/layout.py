"""Medallion layout generator — creates standard Bronze/Silver/Gold schema structures."""

import logging
from typing import Optional

from ...core.client import DatabricksAgentClient
from ...core.models import OperationStatus

logger = logging.getLogger(__name__)

MEDALLION_SCHEMAS = ["bronze", "silver", "gold"]
META_SCHEMA = "agent_meta"

META_TABLES_DDL = {
    "metadata_silver_config": """
        CREATE TABLE IF NOT EXISTS {catalog}.{meta_schema}.metadata_silver_config (
            id BIGINT GENERATED ALWAYS AS IDENTITY,
            source_system STRING,
            source_schema STRING,
            source_table STRING,
            target_schema STRING,
            target_table STRING,
            load_type STRING DEFAULT 'FULL',
            write_mode STRING DEFAULT 'UPSERT',
            scd_type STRING DEFAULT 'SCD1',
            primary_key STRING,
            pk_strategy STRING DEFAULT 'NATURAL',
            hash_columns STRING,
            hash_column_name STRING,
            watermark_column STRING,
            last_watermark_value TIMESTAMP,
            last_successful_run TIMESTAMP,
            filter_condition STRING,
            active_filter_column STRING,
            active_filter_value STRING,
            is_active BOOLEAN DEFAULT true,
            load_sequence INT DEFAULT 1,
            created_date TIMESTAMP DEFAULT current_timestamp(),
            modified_date TIMESTAMP DEFAULT current_timestamp()
        )
    """,
    "metadata_column_config": """
        CREATE TABLE IF NOT EXISTS {catalog}.{meta_schema}.metadata_column_config (
            id BIGINT GENERATED ALWAYS AS IDENTITY,
            catalog_name STRING,
            source_schema STRING,
            source_table STRING,
            target_schema STRING,
            target_table STRING,
            source_column STRING,
            target_column STRING,
            source_data_type STRING,
            target_data_type STRING,
            transformation STRING,
            nullable_flag BOOLEAN DEFAULT true,
            is_pii BOOLEAN DEFAULT false,
            column_sequence INT,
            is_active BOOLEAN DEFAULT true,
            created_date TIMESTAMP DEFAULT current_timestamp(),
            modified_date TIMESTAMP DEFAULT current_timestamp()
        )
    """,
    "meta_data_quality": """
        CREATE TABLE IF NOT EXISTS {catalog}.{meta_schema}.meta_data_quality (
            dq_id BIGINT GENERATED ALWAYS AS IDENTITY,
            source_table_name STRING,
            target_table_name STRING,
            source_column STRING,
            target_column STRING,
            rule_type STRING,
            rule_expression STRING,
            severity STRING DEFAULT 'MEDIUM',
            is_active BOOLEAN DEFAULT true,
            created_date TIMESTAMP DEFAULT current_timestamp(),
            modified_date TIMESTAMP DEFAULT current_timestamp()
        )
    """,
    "pipeline_audit_log": """
        CREATE TABLE IF NOT EXISTS {catalog}.{meta_schema}.pipeline_audit_log (
            audit_id BIGINT GENERATED ALWAYS AS IDENTITY,
            batch_id STRING,
            pipeline_id INT,
            source_table STRING,
            target_table STRING,
            source_layer STRING,
            target_layer STRING,
            start_time TIMESTAMP,
            end_time TIMESTAMP,
            records_read BIGINT,
            records_inserted BIGINT,
            records_updated BIGINT,
            records_rejected BIGINT,
            records_deleted BIGINT,
            dq_pass_count BIGINT,
            dq_fail_count BIGINT,
            load_type STRING,
            write_mode STRING,
            scd_type STRING,
            pk_strategy STRING,
            was_forced_full BOOLEAN,
            status STRING,
            error_message STRING,
            created_at TIMESTAMP DEFAULT current_timestamp()
        )
    """,
    "error_log_table": """
        CREATE TABLE IF NOT EXISTS {catalog}.{meta_schema}.error_log_table (
            error_id BIGINT GENERATED ALWAYS AS IDENTITY,
            batch_id STRING,
            table_name STRING,
            record_id STRING,
            check_type STRING,
            check_description STRING,
            severity STRING,
            raw_record STRING,
            created_at TIMESTAMP DEFAULT current_timestamp()
        )
    """,
}


class MedallionLayoutGenerator:
    """Generates standardized medallion layer schemas and metadata tables."""

    def __init__(self, client: DatabricksAgentClient):
        self.client = client
        self.skill_name = "catalog-management"

    def create_medallion_layout(
        self,
        catalog: str,
        project_name: Optional[str] = None,
        create_meta_tables: bool = True,
        warehouse_id: str = None,
    ) -> dict:
        """
        Create the full medallion schema layout:
        - bronze, silver, gold schemas
        - agent_meta schema with config and audit tables
        """
        audit = self.client.audit.start_operation(
            self.skill_name,
            "create_medallion_layout",
            {"catalog": catalog, "project_name": project_name},
        )

        results = {"schemas_created": [], "tables_created": [], "errors": []}

        try:
            for schema_name in MEDALLION_SCHEMAS + [META_SCHEMA]:
                try:
                    self.client.ws.schemas.create(
                        name=schema_name,
                        catalog_name=catalog,
                        comment=f"Medallion {schema_name} layer"
                        if schema_name != META_SCHEMA
                        else "Agent metadata and audit tables",
                    )
                    results["schemas_created"].append(f"{catalog}.{schema_name}")
                    logger.info("Created schema %s.%s", catalog, schema_name)
                except Exception as e:
                    if "SCHEMA_ALREADY_EXISTS" in str(e) or "already exists" in str(e).lower():
                        logger.info("Schema %s.%s already exists", catalog, schema_name)
                    else:
                        results["errors"].append(f"{catalog}.{schema_name}: {e}")

            if create_meta_tables and warehouse_id:
                for table_name, ddl_template in META_TABLES_DDL.items():
                    try:
                        ddl = ddl_template.format(catalog=catalog, meta_schema=META_SCHEMA)
                        self.client.execute_sql(ddl, warehouse_id=warehouse_id)
                        results["tables_created"].append(
                            f"{catalog}.{META_SCHEMA}.{table_name}"
                        )
                        logger.info("Created table %s.%s.%s", catalog, META_SCHEMA, table_name)
                    except Exception as e:
                        results["errors"].append(
                            f"{catalog}.{META_SCHEMA}.{table_name}: {e}"
                        )

            self.client.audit.complete_operation(
                audit, result=results, status=OperationStatus.SUCCESS,
            )
        except Exception as e:
            self.client.audit.complete_operation(
                audit, status=OperationStatus.FAILED, error_message=str(e),
            )
            raise

        return results
