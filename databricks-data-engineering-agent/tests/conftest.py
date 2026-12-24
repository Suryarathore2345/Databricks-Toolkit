"""Shared test fixtures for the Databricks Data Engineering Agent."""

import pytest
from unittest.mock import MagicMock

from core.models import AgentConfig, AuthType
from core.client import DatabricksAgentClient


@pytest.fixture
def agent_config():
    """Test configuration — no real Databricks connection."""
    return AgentConfig(
        host="https://test-workspace.cloud.databricks.com",
        token="dapi_test_token_000000000000",
        auth_type=AuthType.PAT,
        default_catalog="test_catalog",
        free_edition=True,
    )


@pytest.fixture
def mock_workspace_client():
    """Mocked WorkspaceClient for unit tests."""
    mock = MagicMock()
    mock.current_user.me.return_value = MagicMock(user_name="test@example.com")
    mock.metastores.summary.return_value = MagicMock(
        metastore_id="ms-123", name="test_metastore"
    )
    mock.catalogs.list.return_value = iter([
        MagicMock(name="main", comment="Default catalog"),
    ])
    mock.warehouses.list.return_value = iter([
        MagicMock(id="wh-123", name="Starter Warehouse", cluster_size="2X-Small", state="RUNNING"),
    ])
    mock.jobs.list.return_value = iter([])
    mock.pipelines.list.return_value = iter([])
    return mock


@pytest.fixture
def mock_client(agent_config, mock_workspace_client):
    """DatabricksAgentClient with mocked SDK."""
    client = DatabricksAgentClient.__new__(DatabricksAgentClient)
    client.config = agent_config
    client.ws = mock_workspace_client
    from core.audit import AuditLogger
    client.audit = AuditLogger(agent_config, log_dir="/tmp/test_audit")
    return client
