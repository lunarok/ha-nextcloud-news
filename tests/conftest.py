"""Common fixtures for the Nextcloud News tests."""

from collections.abc import Generator
from unittest.mock import AsyncMock, patch

import pytest


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Let Home Assistant load the integration from custom_components."""


@pytest.fixture
def mock_setup_entry() -> Generator[AsyncMock]:
    """Do not set up the entry created by the config flow."""
    with patch("custom_components.nextcloud_news.async_setup_entry", return_value=True) as mock:
        yield mock
