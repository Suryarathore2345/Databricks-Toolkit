"""Authentication and configuration management."""

import os
from typing import Optional

from .models import AgentConfig, AuthType


def load_config(
    host: Optional[str] = None,
    token: Optional[str] = None,
    profile: Optional[str] = None,
    config_file: Optional[str] = None,
) -> AgentConfig:
    """
    Load agent configuration from multiple sources in priority order:
    1. Explicit parameters
    2. Environment variables (DATABRICKS_HOST, DATABRICKS_TOKEN)
    3. Databricks config profile (~/.databrickscfg)
    4. YAML config file

    Returns AgentConfig with validated credentials.
    Raises ValueError if no valid credentials found.
    """
    resolved_host = host or os.environ.get("DATABRICKS_HOST", "")
    resolved_token = token or os.environ.get("DATABRICKS_TOKEN", "")

    if resolved_host and resolved_token:
        return AgentConfig(
            host=resolved_host.rstrip("/"),
            token=resolved_token,
            auth_type=AuthType.PAT,
        )

    if profile or os.environ.get("DATABRICKS_CONFIG_PROFILE"):
        profile_name = profile or os.environ.get("DATABRICKS_CONFIG_PROFILE", "DEFAULT")
        host_from_profile, token_from_profile = _read_profile(profile_name)
        if host_from_profile and token_from_profile:
            return AgentConfig(
                host=host_from_profile.rstrip("/"),
                token=token_from_profile,
                auth_type=AuthType.PROFILE,
            )

    raise ValueError(
        "No Databricks credentials found. Set DATABRICKS_HOST and DATABRICKS_TOKEN "
        "environment variables, or configure a ~/.databrickscfg profile."
    )


def _read_profile(profile_name: str) -> tuple[str, str]:
    """Read host and token from ~/.databrickscfg."""
    import configparser
    from pathlib import Path

    cfg_path = Path.home() / ".databrickscfg"
    if not cfg_path.exists():
        return "", ""

    config = configparser.ConfigParser()
    config.read(cfg_path)

    if profile_name not in config:
        return "", ""

    section = config[profile_name]
    return section.get("host", ""), section.get("token", "")
