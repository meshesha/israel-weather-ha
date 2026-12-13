"""Shared fixtures."""

from pathlib import Path

import pytest

FIXTURE = Path(__file__).parent / "fixtures" / "imslasthour_sample.xml"


@pytest.fixture
def sample_xml() -> bytes:
    return FIXTURE.read_bytes()


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Let Home Assistant load custom_components/ in every test."""
    yield
