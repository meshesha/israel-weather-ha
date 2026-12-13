"""Config flow and setup tests."""

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.ims_weather.const import CONF_STATION, DOMAIN, LAST_HOUR_URL


async def test_flow_and_setup(hass: HomeAssistant, aioclient_mock, sample_xml):
    aioclient_mock.get(
        LAST_HOUR_URL, content=sample_xml, headers={"Content-Type": "text/xml"}
    )

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_STATION: "54"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Bet Dagan"
    await hass.async_block_till_done()

    temp = hass.states.get("sensor.ims_bet_dagan_temperature")
    assert temp is not None and temp.state == "11.5"
    assert hass.states.get("sensor.ims_bet_dagan_rain_last_hour").state == "7.2"
    weather = hass.states.get("weather.ims_bet_dagan")
    assert weather is not None
    assert weather.state == "rainy"
    assert weather.attributes["temperature"] == 11.5


async def test_flow_cannot_connect(hass: HomeAssistant, aioclient_mock):
    aioclient_mock.get(LAST_HOUR_URL, status=500)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["errors"] == {"base": "cannot_connect"}


async def test_duplicate_station_aborts(hass: HomeAssistant, aioclient_mock, sample_xml):
    aioclient_mock.get(LAST_HOUR_URL, content=sample_xml)
    for expected in (FlowResultType.CREATE_ENTRY, FlowResultType.ABORT):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_STATION: "54"}
        )
        assert result["type"] is expected
        await hass.async_block_till_done()
