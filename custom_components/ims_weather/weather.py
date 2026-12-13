"""Weather entity for IMS Israel Weather (current conditions, no forecast)."""

from __future__ import annotations

from homeassistant.components.weather import WeatherEntity
from homeassistant.const import UnitOfPressure, UnitOfSpeed, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.sun import get_astral_location
import homeassistant.util.dt as dt_util

from .condition import estimate_condition
from .coordinator import ImsConfigEntry, ImsCoordinator
from .entity import ImsEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ImsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the IMS weather entity."""
    async_add_entities([ImsWeather(entry.runtime_data)])


class ImsWeather(ImsEntity, WeatherEntity):
    """Current weather at an IMS station."""

    _attr_name = None
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_native_pressure_unit = UnitOfPressure.HPA
    _attr_native_wind_speed_unit = UnitOfSpeed.METERS_PER_SECOND

    def __init__(self, coordinator: ImsCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.station}_weather"

    @property
    def native_temperature(self) -> float | None:
        return self.coordinator.data.get("TD")

    @property
    def humidity(self) -> float | None:
        return self.coordinator.data.get("RH")

    @property
    def native_pressure(self) -> float | None:
        return self.coordinator.data.get("BP")

    @property
    def native_wind_speed(self) -> float | None:
        return self.coordinator.data.get("WS")

    @property
    def native_wind_gust_speed(self) -> float | None:
        return self.coordinator.data.get("WSmax")

    @property
    def wind_bearing(self) -> float | None:
        return self.coordinator.data.get("WD")

    @property
    def condition(self) -> str | None:
        data = self.coordinator.data
        location, elevation = get_astral_location(self.hass)
        sun = location.solar_elevation(dt_util.utcnow(), elevation)
        return estimate_condition(data.get("Rain"), data.get("Grad"), sun)
