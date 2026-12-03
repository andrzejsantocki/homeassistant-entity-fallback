"""Config flow for Entity Fallback."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv, entity_registry as er
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    ObjectSelector,
    TextSelector,
)

from .const import (
    CONF_COOLDOWN,
    CONF_ENGINES,
    CONF_KIND,
    CONF_LANGUAGE,
    CONF_OPTIONS,
    CONF_OVERRIDES,
    CONF_TIMEOUT,
    DEFAULT_COOLDOWN,
    DOMAIN,
    KINDS,
)

CONF_NAME = "name"

_OVERRIDES_SCHEMA = vol.Schema(
    {
        cv.entity_id: vol.Schema(
            {
                vol.Optional(CONF_LANGUAGE): cv.string,
                vol.Optional(CONF_OPTIONS): dict,
                vol.Optional(CONF_TIMEOUT): vol.All(
                    vol.Coerce(float), vol.Range(min=0.1)
                ),
            }
        )
    }
)


def _seconds(maximum: float) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(
            min=0.5,
            max=maximum,
            step=0.5,
            unit_of_measurement="s",
            mode=NumberSelectorMode.BOX,
        )
    )


def _schema(kind: str, current: dict[str, Any], with_name: bool) -> vol.Schema:
    """Return the form of a chain, filled with its current settings."""
    fields: dict[Any, Any] = {}
    if with_name:
        fields[
            vol.Required(CONF_NAME, default=f"{kind.upper()} fallback")
        ] = TextSelector()
    fields.update(
        {
            vol.Required(
                CONF_ENGINES, default=current.get(CONF_ENGINES, [])
            ): EntitySelector(EntitySelectorConfig(domain=kind, multiple=True)),
            vol.Required(
                CONF_TIMEOUT, default=current.get(CONF_TIMEOUT, KINDS[kind].timeout)
            ): _seconds(120),
            vol.Required(
                CONF_COOLDOWN, default=current.get(CONF_COOLDOWN, DEFAULT_COOLDOWN)
            ): _seconds(86400),
            vol.Optional(
                CONF_OVERRIDES,
                description={"suggested_value": current.get(CONF_OVERRIDES) or {}},
            ): ObjectSelector(),
        }
    )
    return vol.Schema(fields)


def _validate(
    hass: HomeAssistant, user_input: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, str]]:
    """Return the cleaned settings of a chain and any form errors."""
    errors: dict[str, str] = {}
    engines: list[str] = user_input.get(CONF_ENGINES) or []
    registry = er.async_get(hass)

    if not engines:
        errors[CONF_ENGINES] = "no_engines"
    elif len(set(engines)) != len(engines):
        errors[CONF_ENGINES] = "duplicate_engines"
    elif any(
        (entry := registry.async_get(entity_id)) and entry.platform == DOMAIN
        for entity_id in engines
    ):
        # A chain inside a chain could end up calling itself.
        errors[CONF_ENGINES] = "nested_fallback"

    overrides = user_input.get(CONF_OVERRIDES) or {}
    try:
        overrides = _OVERRIDES_SCHEMA(overrides)
    except vol.Invalid:
        errors[CONF_OVERRIDES] = "invalid_overrides"
    else:
        if set(overrides) - set(engines):
            errors[CONF_OVERRIDES] = "unknown_override"

    return (
        {
            CONF_ENGINES: engines,
            CONF_TIMEOUT: user_input[CONF_TIMEOUT],
            CONF_COOLDOWN: user_input[CONF_COOLDOWN],
            CONF_OVERRIDES: overrides,
        },
        errors,
    )


class EntityFallbackConfigFlow(ConfigFlow, domain=DOMAIN):
    """Create a failover chain."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask which kind of engine the chain is for."""
        return self.async_show_menu(step_id="user", menu_options=list(KINDS))

    async def _async_step_chain(
        self, kind: str, user_input: dict[str, Any] | None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            options, errors = _validate(self.hass, user_input)
            if not errors:
                return self.async_create_entry(
                    title=user_input[CONF_NAME],
                    data={CONF_KIND: kind},
                    options=options,
                )
        return self.async_show_form(
            step_id=kind,
            data_schema=self.add_suggested_values_to_schema(
                _schema(kind, {}, with_name=True), user_input or {}
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow."""
        return EntityFallbackOptionsFlow()


def _add_kind_step(kind: str) -> None:
    """Give the config flow the step that the menu opens for a kind."""

    async def step(
        self: EntityFallbackConfigFlow, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        return await self._async_step_chain(kind, user_input)

    step.__doc__ = f"Configure a {kind} chain."
    setattr(EntityFallbackConfigFlow, f"async_step_{kind}", step)


for _kind in KINDS:
    _add_kind_step(_kind)


class EntityFallbackOptionsFlow(OptionsFlow):
    """Change a failover chain."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Edit the chain."""
        errors: dict[str, str] = {}
        if user_input is not None:
            options, errors = _validate(self.hass, user_input)
            if not errors:
                return self.async_create_entry(data=options)
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                _schema(
                    self.config_entry.data[CONF_KIND],
                    dict(self.config_entry.options),
                    with_name=False,
                ),
                user_input or {},
            ),
            errors=errors,
        )
