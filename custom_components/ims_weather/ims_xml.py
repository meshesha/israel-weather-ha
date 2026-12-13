"""Parse the IMS "last hour" XML feed.

Pure Python, no Home Assistant imports, so it can be unit tested on its own.

Feed layout::

    <RealTimeData>
      <HebrewVariablesNames>...</HebrewVariablesNames>
      <Observation>
        <stn_name>BET DAGAN</stn_name><stn_num>54</stn_num>
        <time_obs>2026-12-08T01:10:00</time_obs>
        <TD>11.5</TD><RH>87</RH><Rain>0.1</Rain><BP/> ...
      </Observation>
      ...
    </RealTimeData>

Each station has up to six 10-minute readings covering the last hour.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
import xml.etree.ElementTree as ET

# IMS station times are Israel winter time all year round.
IMS_TZ = timezone(timedelta(hours=2))

# Numeric fields in an <Observation>.
NUMERIC_FIELDS = (
    "TD",  # temperature, °C
    "TDmax",  # max temperature in the 10 minutes, °C
    "TDmin",  # min temperature in the 10 minutes, °C
    "TG",  # ground temperature, °C
    "RH",  # relative humidity, %
    "BP",  # station pressure, hPa
    "Rain",  # rain in the 10 minutes, mm
    "WS",  # wind speed, m/s
    "WSmax",  # gust, m/s
    "WS1mm",  # max 1-minute wind speed, m/s
    "Ws10mm",  # max 10-minute wind speed, m/s
    "WD",  # wind direction, degrees
    "WDmax",  # direction of the gust, degrees
    "STDwd",  # std deviation of wind direction, degrees
    "Grad",  # global radiation, W/m²
    "DiffR",  # diffuse radiation, W/m²
    "NIP",  # direct radiation, W/m²
)


@dataclass
class StationData:
    """Latest reading of one station, plus the rain over the last hour."""

    number: str
    name: str
    observed: datetime | None
    values: dict[str, float | None] = field(default_factory=dict)
    rain_last_hour: float | None = None

    def get(self, key: str) -> float | None:
        """Return a value from the latest reading."""
        return self.values.get(key)


def _number(text: str | None) -> float | None:
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _time(text: str | None) -> datetime | None:
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text.strip())
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=IMS_TZ)
    return parsed


def parse_last_hour(xml: bytes | str) -> dict[str, StationData]:
    """Parse the feed and return the latest reading per station number."""
    root = ET.fromstring(xml)
    readings: dict[str, list[tuple[datetime | None, dict[str, float | None], str]]] = {}

    for obs in root.iter("Observation"):
        number = (obs.findtext("stn_num") or "").strip()
        if not number:
            continue
        name = (obs.findtext("stn_name") or number).strip()
        values = {key: _number(obs.findtext(key)) for key in NUMERIC_FIELDS}
        readings.setdefault(number, []).append(
            (_time(obs.findtext("time_obs")), values, name)
        )

    stations: dict[str, StationData] = {}
    min_time = datetime.min.replace(tzinfo=IMS_TZ)
    for number, rows in readings.items():
        rows.sort(key=lambda row: row[0] or min_time)
        observed, values, name = rows[-1]
        rain = [row[1]["Rain"] for row in rows if row[1]["Rain"] is not None]
        stations[number] = StationData(
            number=number,
            name=name,
            observed=observed,
            values=values,
            rain_last_hour=round(sum(rain), 1) if rain else None,
        )
    return stations
