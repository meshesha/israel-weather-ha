"""Base entity for IMS Israel Weather."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTRIBUTION, DOMAIN
from .coordinator import ImsCoordinator


class ImsEntity(CoordinatorEntity[ImsCoordinator]):
    """Common device info and attribution."""

    _attr_attribution = ATTRIBUTION
    _attr_has_entity_name = True

    def __init__(self, coordinator: ImsCoordinator) -> None:
        super().__init__(coordinator)
        station = coordinator.station
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, station)},
            name=f"IMS {coordinator.config_entry.title}",
            manufacturer="Israel Meteorological Service",
            model=f"Station {station}",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://ims.gov.il/en/CurrentDataXML",
        )
