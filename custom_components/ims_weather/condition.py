"""Estimate a weather condition from IMS station measurements.

The last-hour feed has no condition field, so this is a best guess:
rain from the rain gauge, cloudiness from how much sunlight reaches the
station compared with a clear sky. At night without rain there is no
honest way to tell, so no condition is returned.
"""

from __future__ import annotations

import math

# 10-minute rain amounts (mm).
POURING_MM = 1.0  # about 6 mm/h or more

# Below this sun elevation the radiation reading says little about clouds.
MIN_SUN_ELEVATION = 10.0


def clear_sky_irradiance(sun_elevation: float) -> float:
    """Haurwitz clear-sky global irradiance model, in W/m²."""
    cos_zenith = math.sin(math.radians(sun_elevation))
    if cos_zenith <= 0:
        return 0.0
    return 1098.0 * cos_zenith * math.exp(-0.057 / cos_zenith)


def estimate_condition(
    rain_10min: float | None,
    global_radiation: float | None,
    sun_elevation: float | None,
) -> str | None:
    """Return a Home Assistant weather condition string, or None."""
    if rain_10min is not None and rain_10min > 0:
        return "pouring" if rain_10min >= POURING_MM else "rainy"
    if (
        global_radiation is None
        or sun_elevation is None
        or sun_elevation < MIN_SUN_ELEVATION
    ):
        return None
    ratio = global_radiation / clear_sky_irradiance(sun_elevation)
    if ratio >= 0.75:
        return "sunny"
    if ratio >= 0.4:
        return "partlycloudy"
    return "cloudy"
