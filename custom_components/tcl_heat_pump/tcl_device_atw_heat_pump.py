"""TCL ATW Heat Pump device handler."""

from dataclasses import dataclass
from typing import Any
from homeassistant.core import HomeAssistant
from .calculations import try_get_value
from .data_storage import get_stored_data, set_stored_data, setup_common_init_values


def _sanitize_ambient_temp(raw_val: Any) -> float | None:
    """Return None when ambient sensor reports invalid/disconnected values (e.g. -30C)."""
    if raw_val is None:
        return None
    try:
        val = float(raw_val)
    except (TypeError, ValueError):
        return None
    if val <= -25.0:
        return None
    return val


@dataclass
class TCL_ATW_HeatPump_DeviceData:
    def __init__(self, device_id: str, aws_thing_state: dict, delta: dict) -> None:
        self.device_id = device_id
        self.pwr_sw_1 = int(try_get_value(delta, aws_thing_state, "pwrSw1", 0))
        self.pwr_sw_2 = int(try_get_value(delta, aws_thing_state, "pwrSw2", 0))
        self.pwr_sw_3 = int(try_get_value(delta, aws_thing_state, "pwrSw3", 0))
        self.dhw_switch = int(try_get_value(delta, aws_thing_state, "lvHWtSw", 0))
        self.work_mode = int(try_get_value(delta, aws_thing_state, "workMode", 0))
        self.current_temperature = _sanitize_ambient_temp(try_get_value(delta, aws_thing_state, "currentTemp1", None))
        self.current_temp_2 = _sanitize_ambient_temp(try_get_value(delta, aws_thing_state, "currentTemp2", None))
        self.current_temp_3 = _sanitize_ambient_temp(try_get_value(delta, aws_thing_state, "currentTemp3", None))
        self.current_temp_domestic = float(try_get_value(delta, aws_thing_state, "currentTempDomestic", 0))
        self.target_temp_domestic = float(try_get_value(delta, aws_thing_state, "lvHWtT", 0))
        self.target_temp_heat_z1 = float(try_get_value(delta, aws_thing_state, "htWtTWd1", 0))
        self.target_temp_heat_z2 = float(try_get_value(delta, aws_thing_state, "htWtTWd2", 0))
        self.target_temp_heat_z3 = float(try_get_value(delta, aws_thing_state, "htWtTWd3", 0))
        self.target_temp_room_z1 = float(try_get_value(delta, aws_thing_state, "htEvTGd1", try_get_value(delta, aws_thing_state, "htEvTWd1", 20)))
        self.target_temp_room_z2 = float(try_get_value(delta, aws_thing_state, "htEvTGd2", try_get_value(delta, aws_thing_state, "htEvTWd2", 20)))
        self.target_temp_room_z3 = float(try_get_value(delta, aws_thing_state, "htEvTGd3", try_get_value(delta, aws_thing_state, "htEvTWd3", 20)))
        self.eco_status = int(try_get_value(delta, aws_thing_state, "ECOStatus", 0))
        self.eco_mode = int(try_get_value(delta, aws_thing_state, "ECOMode", 0))
        self.eco_timer = int(try_get_value(delta, aws_thing_state, "ECOTmSw", 0))
        self.ptc = int(try_get_value(delta, aws_thing_state, "PTC", 0))
        self.weather_control_sw_1 = int(try_get_value(delta, aws_thing_state, "wthCtlSw1", 0))
        self.weather_control_sw_2 = int(try_get_value(delta, aws_thing_state, "wthCtlSw2", 0))
        self.weather_control_sw_3 = int(try_get_value(delta, aws_thing_state, "wthCtlSw3", 0))
        self.heating_curve_1 = int(try_get_value(delta, aws_thing_state, "htWthCtl1", 0))
        self.heating_curve_2 = int(try_get_value(delta, aws_thing_state, "htWthCtl2", 0))
        self.heating_curve_3 = int(try_get_value(delta, aws_thing_state, "htWthCtl3", 0))
        self.cooling_curve_1 = int(try_get_value(delta, aws_thing_state, "clWthCtl1", 0))
        self.cooling_curve_2 = int(try_get_value(delta, aws_thing_state, "clWthCtl2", 0))
        self.cooling_curve_3 = int(try_get_value(delta, aws_thing_state, "clWthCtl3", 0))
        self.target_temp_curve_z1 = float(try_get_value(delta, aws_thing_state, "htWtTGd1", 0))
        self.target_temp_curve_z2 = float(try_get_value(delta, aws_thing_state, "htWtTGd2", 0))
        self.target_temp_curve_z3 = float(try_get_value(delta, aws_thing_state, "htWtTGd3", 0))
        self.temp_water_flow_z1 = float(try_get_value(delta, aws_thing_state, "htWtTRr1", 0))
        self.temp_water_flow_z2 = float(try_get_value(delta, aws_thing_state, "htWtTRr2", 0))
        self.temp_water_flow_z3 = float(try_get_value(delta, aws_thing_state, "htWtTRr3", 0))
        self.temp_water_return_z1 = self.temp_water_flow_z1
        self.target_temp_heat_fancoil_z1 = self.target_temp_heat_z1
        self.target_temp_heat_underfloor_z1 = self.target_temp_curve_z1
        self.target_temp_heat_radiator_z1 = self.temp_water_flow_z1
        self.temp_room_reference_z1 = float(try_get_value(delta, aws_thing_state, "htEvTRr1", 0))
        self.temp_room_reference_z2 = float(try_get_value(delta, aws_thing_state, "htEvTRr2", 0))
        self.temp_room_reference_z3 = float(try_get_value(delta, aws_thing_state, "htEvTRr3", 0))
        self.temp_room_return_z1 = self.temp_room_reference_z1
        self.mute_status = int(try_get_value(delta, aws_thing_state, "muteStatus", 0))
        self.mute_level = int(try_get_value(delta, aws_thing_state, "muteLevel", 0))
        self.mute_timer_1 = int(try_get_value(delta, aws_thing_state, "muteTmSw1", 0))
        self.mute_timer_1_start = int(try_get_value(delta, aws_thing_state, "muteTmSt1", 0))
        self.mute_timer_1_end = int(try_get_value(delta, aws_thing_state, "muteTmEd1", 0))
        self.mute_timer_2 = int(try_get_value(delta, aws_thing_state, "muteTmSw2", 0))
        self.mute_timer_2_start = int(try_get_value(delta, aws_thing_state, "muteTmSt2", 0))
        self.mute_timer_2_end = int(try_get_value(delta, aws_thing_state, "muteTmEd2", 0))

    device_id: str
    pwr_sw_1: int
    pwr_sw_2: int
    pwr_sw_3: int
    dhw_switch: int
    work_mode: int
    current_temperature: float | None
    current_temp_2: float | None
    current_temp_3: float | None
    current_temp_domestic: float
    target_temp_domestic: float
    target_temp_heat_z1: float
    target_temp_heat_z2: float
    target_temp_heat_z3: float
    target_temp_room_z1: float
    target_temp_room_z2: float
    target_temp_room_z3: float
    eco_status: int
    eco_mode: int
    eco_timer: int
    ptc: int
    weather_control_sw_1: int
    weather_control_sw_2: int
    weather_control_sw_3: int
    heating_curve_1: int
    heating_curve_2: int
    heating_curve_3: int
    cooling_curve_1: int
    cooling_curve_2: int
    cooling_curve_3: int
    target_temp_curve_z1: float
    target_temp_curve_z2: float
    target_temp_curve_z3: float
    temp_water_flow_z1: float
    temp_water_flow_z2: float
    temp_water_flow_z3: float
    temp_water_return_z1: float
    target_temp_heat_fancoil_z1: float
    target_temp_heat_underfloor_z1: float
    target_temp_heat_radiator_z1: float
    temp_room_reference_z1: float
    temp_room_reference_z2: float
    temp_room_reference_z3: float
    temp_room_return_z1: float
    mute_status: int
    mute_level: int
    mute_timer_1: int
    mute_timer_1_start: int
    mute_timer_1_end: int
    mute_timer_2: int
    mute_timer_2_start: int
    mute_timer_2_end: int


async def get_stored_atw_heat_pump_data(
    hass: HomeAssistant, device_id: str
) -> dict[str, any]:
    stored_data = await get_stored_data(hass, device_id)
    if stored_data is None:
        stored_data = {}
    stored_data, need_save = setup_common_init_values(stored_data)
    if need_save:
        await set_stored_data(hass, device_id, stored_data)
    return stored_data
