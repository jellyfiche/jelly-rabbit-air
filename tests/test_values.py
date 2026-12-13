"""The meaning of the purifier's raw numbers, checked against a state saved from a real A3."""

import importlib.util
import pathlib

import pytest

_path = pathlib.Path(__file__).parent.parent / "custom_components" / "jelly_rabbit_air" / "values.py"
_spec = importlib.util.spec_from_file_location("values", _path)
v = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v)

A3_STATE = {
    "all_light_off": 1, "buzzer": False, "color": [31, 0, 20, 0, 22, 40, 22, 30, 3], "error": 0,
    "filter_cleaning": False, "filter_ctl": True, "filter_life": 525585, "filter_replacement": False,
    "filter_timer": 525600, "filter_type": 2, "firmware": [1, 0, 0, 5], "gas": 1, "idle": 1,
    "ionizer": True, "light_sensor": True, "lock": False, "lsens_ctl": True, "mode": 0, "model": 3,
    "moodlight": 0, "open": False, "pm_sensor": [1, 2, 3], "power": True, "quality": 4, "rssi": -70,
    "schedule": "00000004050000A000000000", "sensitivity": 0, "speed": 1, "timer": 0, "timer_mode": 0,
    "v": "2.4.4",
}


def test_speed_percentage():
    assert v.speed_to_percentage(A3_STATE) == 20
    assert v.speed_to_percentage({**A3_STATE, "speed": 5}) == 100
    assert v.speed_to_percentage({**A3_STATE, "speed": 0}) == 1  # super silent
    assert v.speed_to_percentage({**A3_STATE, "power": False, "speed": 0}) == 0
    assert v.speed_to_percentage({"power": True}) is None


@pytest.mark.parametrize(("pct", "speed"), [(1, 1), (20, 1), (21, 2), (40, 2), (60, 3), (80, 4), (81, 5), (100, 5)])
def test_percentage_to_speed(pct, speed):
    assert v.percentage_to_speed(pct) == speed


def test_round_trip_every_speed():
    for speed in v.SPEEDS:
        pct = v.speed_to_percentage({"power": True, "speed": speed})
        assert v.percentage_to_speed(pct) == speed


def test_pm():
    assert [v.pm(A3_STATE, i) for i in range(3)] == [1, 2, 3]
    assert v.pm({}, 0) is None
    assert v.pm({"pm_sensor": [5]}, 1) is None


def test_filter_life():
    assert v.filter_life_percent(A3_STATE) == 100.0
    assert v.filter_life_percent({"filter_life": 262800, "filter_timer": 525600}) == 50.0
    assert v.filter_life_percent({"filter_life": 10, "filter_timer": 0}) is None
    assert v.filter_life_percent({}) is None
    assert v.filter_life_days({"filter_life": 1440 * 30}) == 30.0


def test_words():
    assert v.lookup(v.QUALITY, 4) == "highest"
    assert v.lookup(v.ODOR, 0) == "warming_up"
    assert v.lookup(v.FAULT, 8) == "door_sensor"
    assert v.lookup(v.FAULT, 99) is None  # a number this code has no word for
    assert v.lookup(v.FILTER_TYPE, None) is None
    assert v.reverse(v.SENSITIVITY, "low") == 2
    with pytest.raises(ValueError):
        v.reverse(v.SENSITIVITY, "extreme")


def test_schedule():
    assert v.valid_schedule(A3_STATE["schedule"])
    assert not v.valid_schedule("0" * 23)
    assert not v.valid_schedule("0" * 23 + "6")
    assert not v.valid_schedule("0" * 23 + "a")


def test_colors():
    assert v.parse_colors("31, 0, 20, 0, 22, 40, 22, 30, 3") == A3_STATE["color"]
    assert v.format_colors(A3_STATE["color"]) == "31, 0, 20, 0, 22, 40, 22, 30, 3"
    assert v.parse_colors(v.format_colors(A3_STATE["color"])) == A3_STATE["color"]
    with pytest.raises(ValueError):
        v.parse_colors("1 2 3")
    with pytest.raises(ValueError):
        v.parse_colors("41 0 0 0 0 0 0 0 0")
    assert v.format_colors(None) is None


def test_firmware():
    assert v.firmware(A3_STATE) == "2.4.4"
    assert v.firmware({"firmware": [1, 0, 0, 5]}) == "1.0.0.5"
    assert v.firmware({}) is None
