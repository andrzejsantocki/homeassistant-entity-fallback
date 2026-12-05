"""Fixtures every test needs."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from homeassistant.components import tts
from homeassistant.core import HomeAssistant

# Home Assistant finds custom integrations as the `custom_components` package.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture(autouse=True)
def _custom(enable_custom_integrations):
    """Let Home Assistant load custom integrations."""


@pytest.fixture(autouse=True)
def _tts_cache_dir(hass: HomeAssistant, tmp_path, monkeypatch):
    """Keep the TTS file cache out of the shared test config dir."""
    monkeypatch.setattr(
        tts, "_init_tts_cache_dir", lambda hass, cache_dir: str(tmp_path)
    )
    return tmp_path
