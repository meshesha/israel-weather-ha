"""Data update coordinator for IMS Israel Weather."""

from __future__ import annotations

import asyncio
import logging
import xml.etree.ElementTree as ET

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_STATION, DOMAIN, LAST_HOUR_URL, UPDATE_INTERVAL
from .ims_xml import StationData, parse_last_hour

_LOGGER = logging.getLogger(__name__)

type ImsConfigEntry = ConfigEntry[ImsCoordinator]


async def async_fetch_stations(hass: HomeAssistant) -> dict[str, StationData]:
    """Download and parse the IMS last-hour feed."""
    session = async_get_clientsession(hass)
    async with asyncio.timeout(30):
        async with session.get(LAST_HOUR_URL) as resp:
            resp.raise_for_status()
            body = await resp.read()
    return await hass.async_add_executor_job(parse_last_hour, body)


class ImsCoordinator(DataUpdateCoordinator[StationData]):
    """Fetch the feed every 10 minutes and keep one station's data."""

    config_entry: ImsConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ImsConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.station: str = entry.data[CONF_STATION]

    async def _async_update_data(self) -> StationData:
        try:
            stations = await async_fetch_stations(self.hass)
        except (aiohttp.ClientError, TimeoutError) as err:
            raise UpdateFailed(f"Error fetching IMS data: {err}") from err
        except ET.ParseError as err:
            raise UpdateFailed(f"IMS returned invalid XML: {err}") from err

        if self.station not in stations:
            raise UpdateFailed(
                f"Station {self.station} is not in the current IMS feed"
            )
        return stations[self.station]
