"""Agent orchestrator — decomposes high-level intents into skill calls."""

import logging
from typing import Optional

from ..core.client import DatabricksAgentClient
from ..core.models import AgentConfig, LoadType, WriteMode, SCDType
from ..core.free_edition import FreeEditionGuard
from ..skills.environment_discovery.discovery import EnvironmentDiscovery
from ..skills.catalog_management.layout import MedallionLayoutGenerator
from ..skills.medallion_pipelines.config_generator import MetadataConfigGenerator

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """
    Routes high-level commands to the appropriate skill(s).

    Example intents:
      "Set up a new medallion pipeline for the CRM data"
      → 1. environment_discovery.discover_workspace()
      → 2. catalog_management.create_medallion_layout("crm")
      → 3. medallion_pipelines.generate_silver_config(source_tables)
      → 4. documentation_agent.generate_data_dictionary()

      "Ingest this CSV file into the lakehouse"
      → 1. data_ingestion.upload_file(file_path, volume_path)
      → 2. catalog_management.create_managed_table(from_file)
      → 3. data_quality.suggest_rules(table)
    """

    def __init__(self, config: AgentConfig):
        self.config = config
        self.client = DatabricksAgentClient(config)
        self.guard = FreeEditionGuard(self.client) if config.free_edition else None

        self.discovery = EnvironmentDiscovery(self.client)
        self.layout = MedallionLayoutGenerator(self.client)
        self.config_gen = MetadataConfigGenerator(self.client)

    def setup_project(
        self,
        catalog: str,
        project_name: str,
        source_tables: list[str],
        warehouse_id: str = None,
    ) -> dict:
        """
        End-to-end project setup:
        1. Discover workspace capabilities
        2. Create medallion layout (schemas + meta tables)
        3. Generate metadata configs for each source table
        """
        results = {"discovery": None, "layout": None, "configs": []}

        logger.info("Step 1: Discovering workspace...")
        results["discovery"] = self.discovery.discover_workspace()

        if self.guard:
            checks = self.guard.run_all_checks()
            if not checks["all_within_limits"]:
                logger.warning("Free Edition limits detected: %s", checks)

        logger.info("Step 2: Creating medallion layout...")
        results["layout"] = self.layout.create_medallion_layout(
            catalog=catalog,
            project_name=project_name,
            create_meta_tables=True,
            warehouse_id=warehouse_id,
        )

        logger.info("Step 3: Generating metadata configs for %d tables...", len(source_tables))
        for table_ref in source_tables:
            parts = table_ref.split(".")
            if len(parts) == 3:
                src_catalog, src_schema, src_table = parts
            elif len(parts) == 2:
                src_catalog, src_schema, src_table = catalog, parts[0], parts[1]
            else:
                src_catalog, src_schema, src_table = catalog, "bronze", parts[0]

            config = self.config_gen.generate_config(
                source_catalog=src_catalog,
                source_schema=src_schema,
                source_table=src_table,
                warehouse_id=warehouse_id,
            )
            results["configs"].append(config)

        logger.info("Project setup complete: %d configs generated", len(results["configs"]))
        return results

    def generate_pipeline_config(
        self,
        source_catalog: str,
        source_schema: str,
        source_table: str,
        target_schema: str = "silver",
        load_type: str = "FULL",
        write_mode: str = "UPSERT",
        scd_type: str = "SCD1",
        warehouse_id: str = None,
    ) -> dict:
        """Generate metadata config for a single table."""
        return self.config_gen.generate_config(
            source_catalog=source_catalog,
            source_schema=source_schema,
            source_table=source_table,
            target_schema=target_schema,
            load_type=LoadType(load_type),
            write_mode=WriteMode(write_mode),
            scd_type=SCDType(scd_type),
            warehouse_id=warehouse_id,
        )
