"""Config flow for IMS Israel Weather: pick a station from the live feed."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import CONF_STATION, DOMAIN
from .coordinator import async_fetch_stations

_LOGGER = logging.getLogger(__name__)

DEFAULT_STATION = "54"  # BET DAGAN


class ImsWeatherConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for IMS Israel Weather."""

    VERSION = 1

    def __init__(self) -> None:
        self._stations: dict[str, str] = {}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Let the user choose a station."""
        errors: dict[str, str] = {}

        if user_input is not None:
            station = user_input[CONF_STATION]
            await self.async_set_unique_id(station)
            self._abort_if_unique_id_configured()
            name = self._stations.get(station, station).title()
            return self.async_create_entry(
                title=name, data={CONF_STATION: station}
            )

        if not self._stations:
            try:
                stations = await async_fetch_stations(self.hass)
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Could not load the IMS station list")
                errors["base"] = "cannot_connect"
            else:
                self._stations = {num: st.name for num, st in stations.items()}

        if errors:
            return self.async_show_form(
                step_id="user", data_schema=vol.Schema({}), errors=errors
            )

        options = [
            SelectOptionDict(value=num, label=f"{name.title()} ({num})")
            for num, name in sorted(self._stations.items(), key=lambda kv: kv[1])
        ]
        default = DEFAULT_STATION if DEFAULT_STATION in self._stations else options[0]["value"]
        schema = vol.Schema(
            {
                vol.Required(CONF_STATION, default=default): SelectSelector(
                    SelectSelectorConfig(
                        options=options, mode=SelectSelectorMode.DROPDOWN
                    )
                )
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)
