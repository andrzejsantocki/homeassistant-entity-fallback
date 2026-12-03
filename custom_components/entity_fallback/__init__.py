"""Entity Fallback: ordered failover between entities of the same domain.

Each config entry is one chain of one kind (see KINDS). It adds an entity of
that domain that wraps the chain's engines, plus a sensor naming the engine
that served the last request and a problem binary sensor that is on while the
primary is failing.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .chain import Chain
from .const import CONF_KIND

type EntityFallbackConfigEntry = ConfigEntry[Chain]

_DIAGNOSTICS = [Platform.BINARY_SENSOR, Platform.SENSOR]


def _platforms(entry: ConfigEntry) -> list[Platform]:
    return [Platform(entry.data[CONF_KIND]), *_DIAGNOSTICS]


async def async_setup_entry(
    hass: HomeAssistant, entry: EntityFallbackConfigEntry
) -> bool:
    """Set up one chain."""
    entry.runtime_data = chain = Chain(hass, entry)
    entry.async_on_unload(chain.async_close)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    await hass.config_entries.async_forward_entry_setups(entry, _platforms(entry))
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: EntityFallbackConfigEntry
) -> bool:
    """Unload one chain."""
    return await hass.config_entries.async_unload_platforms(entry, _platforms(entry))


async def _async_reload(hass: HomeAssistant, entry: EntityFallbackConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)
