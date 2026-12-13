"""Constants for the IMS Israel Weather integration."""

from datetime import timedelta

DOMAIN = "ims_weather"

LAST_HOUR_URL = (
    "https://ims.gov.il/sites/default/files/ims_data/xml_files/imslasthour.xml"
)

# IMS publishes a new reading every 10 minutes; never poll faster than that.
UPDATE_INTERVAL = timedelta(minutes=10)

CONF_STATION = "station"

ATTRIBUTION = "Data provided by the Israel Meteorological Service (IMS)"
