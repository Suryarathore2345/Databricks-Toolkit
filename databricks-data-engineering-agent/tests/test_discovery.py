"""Tests for the Environment Discovery skill."""

from skills.environment_discovery.discovery import EnvironmentDiscovery


def test_discover_workspace(mock_client):
    """Discovery returns structured workspace info."""
    discovery = EnvironmentDiscovery(mock_client)
    info = discovery.discover_workspace()

    assert info.host == "https://test-workspace.cloud.databricks.com"
    assert info.current_user == "test@example.com"
    assert info.metastore_id == "ms-123"
    assert len(info.catalogs) == 1
    assert info.catalogs[0]["name"] == "main"
    assert len(info.warehouses) == 1
    assert info.is_free_edition is True


def test_detect_free_edition(mock_client):
    """Free Edition detection based on warehouse count and size."""
    discovery = EnvironmentDiscovery(mock_client)
    info = discovery.discover_workspace()
    assert info.is_free_edition is True
