# IMS Israel Weather for Home Assistant

Live weather from the [Israel Meteorological Service](https://ims.gov.il) (IMS) automatic stations, in Home Assistant.

The integration reads the official IMS
[last-hour feed](https://ims.gov.il/sites/default/files/ims_data/xml_files/imslasthour.xml),
which covers every station in the country and updates every 10 minutes. It polls once every 10 minutes.

## What you get

Pick any IMS station (Bet Dagan is the default). For each station you get:

| Entity | Source field | Unit |
|---|---|---|
| Weather entity (current conditions) | see below | |
| Temperature | `TD` | °C |
| Humidity | `RH` | % |
| Pressure | `BP` | hPa |
| Wind speed | `WS` | m/s |
| Wind gust | `WSmax` | m/s |
| Wind direction | `WD` | ° |
| Rain (10 min) | `Rain` | mm |
| Rain (last hour) | sum of the hour's `Rain` readings | mm |
| Solar radiation | `Grad` | W/m² |
| Ground temperature (disabled by default) | `TG` | °C |
| Observation time | `time_obs` | timestamp |

Not every station measures everything. A sensor whose field is empty shows "unknown".
Home Assistant can show wind in km/h: open the entity's settings and change the unit.

### Weather condition

The IMS feed has no "sunny/cloudy" field, so the weather entity estimates it:

- **Rainy / pouring** when the rain gauge measured rain in the last 10 minutes (pouring is 1 mm or more).
- **Sunny / partly cloudy / cloudy** in daytime, from how much sunlight reaches the station compared with a clear sky.
- At night without rain, the condition is left empty, because the station can't tell.

The weather entity has no forecast.

## Installation

### Home Assistant Marketplace (2026.11 and newer)

HACS no longer runs on Home Assistant 2026.11+. Use the built-in Marketplace instead:

1. Go to **Settings → Marketplace** (admin only). Connect GitHub when asked.
2. In the upper-right corner select **Add from link**.
3. Enter `meshesha/israel-weather-ha` and select **Add**. If asked for a type, choose **Integration**.
4. Select the repository, then **Install**, and restart Home Assistant when prompted.

Updates appear under **Settings → Updates**.

### HACS (Home Assistant 2026.10 and older)

1. In HACS, open the menu ⋮ → **Custom repositories**.
2. Add `https://github.com/meshesha/israel-weather-ha` with type **Integration**.
3. Install **IMS Israel Weather** and restart Home Assistant.

### Manual

Copy `custom_components/ims_weather` into your Home Assistant `config/custom_components/` folder and restart.

## Setup

**Settings → Devices & services → Add integration → IMS Israel Weather**, then pick a station.
Add the integration again to follow more stations.

## Notes

- IMS station times are Israel winter time (UTC+2) all year. The integration handles this.
- Data © Israel Meteorological Service. This project is not affiliated with IMS.

## Development

```bash
pip install -r requirements_test.txt
pytest
```
