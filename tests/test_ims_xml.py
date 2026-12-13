"""Tests for the XML parser and the condition estimate."""

from datetime import datetime, timedelta, timezone

from custom_components.ims_weather.condition import estimate_condition
from custom_components.ims_weather.ims_xml import parse_last_hour


def test_latest_reading_and_rain_sum(sample_xml):
    stations = parse_last_hour(sample_xml)
    bet_dagan = stations["54"]
    assert bet_dagan.name == "BET DAGAN"
    # The latest reading is 01:10, even though 00:xx rows appear first.
    assert bet_dagan.observed == datetime(
        2026, 12, 8, 1, 10, tzinfo=timezone(timedelta(hours=2))
    )
    assert bet_dagan.get("TD") == 11.5
    assert bet_dagan.get("BP") == 1013.3
    assert bet_dagan.get("Rain") == 0.1
    assert bet_dagan.get("Grad") is None  # empty <Grad/>
    assert bet_dagan.rain_last_hour == 7.2


def test_empty_station(sample_xml):
    empty = parse_last_hour(sample_xml)["99"]
    assert empty.get("TD") is None
    assert empty.rain_last_hour is None


def test_condition():
    assert estimate_condition(0.2, None, None) == "rainy"
    assert estimate_condition(1.5, 800, 60) == "pouring"
    assert estimate_condition(0, 900, 60) == "sunny"
    assert estimate_condition(0, 500, 60) == "partlycloudy"
    assert estimate_condition(0, 150, 60) == "cloudy"
    assert estimate_condition(0, 0, -20) is None  # night, can't tell
