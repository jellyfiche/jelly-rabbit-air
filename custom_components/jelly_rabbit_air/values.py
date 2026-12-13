"""What the purifier's raw numbers mean. Pure Python, no Home Assistant, so it can be tested alone.

Field names are the ones the purifier sends. Values marked "A3" were seen on an A3 (firmware 2.4.4).
"""

from __future__ import annotations

from typing import Any

# model
MODELS = {1: "MinusA2", 2: "BioGS 2.0", 3: "A3"}

# mode
MODE_AUTO = 0
MODE_POLLEN = 1  # MinusA2 and BioGS; the A3 ignores it
MODE_MANUAL = 2
PRESETS = {MODE_AUTO: "auto", MODE_POLLEN: "pollen", MODE_MANUAL: "manual"}

# speed: 0 is "super silent", which the purifier picks itself and cannot be asked for
SPEEDS = [1, 2, 3, 4, 5]  # Silent, Low, Medium, High, Turbo

QUALITY = {0: "lowest", 1: "low", 2: "medium", 3: "high", 4: "highest"}
ODOR = {0: "warming_up", 1: "level_1", 2: "level_2", 3: "level_3", 4: "level_4"}
SENSITIVITY = {0: "high", 1: "medium", 2: "low"}
MOOD_LIGHT = {0: "off", 1: "on", 2: "auto"}
FILTER_TYPE = {
    0: "unknown",
    1: "toxin_absorber",
    2: "odor_remover",
    3: "germ_defense",
    4: "pet_allergy",
}
FAULT = {
    0: "none",
    1: "dust_sensor",
    2: "odor_sensor",
    3: "dust_and_odor_sensors",
    4: "fan",
    5: "filter_tag",
    8: "door_sensor",
}

TIMER_OFF = 0
TIMER_ON = 1
TIMER_SCHEDULE = 2
TIMER_MAX_MINUTES = 1440
FILTER_MAX_MINUTES = 525600
SCHEDULE_CHARS = "012345A"
COLOR_COUNT = 9
COLOR_MAX = 40


def lookup(table: dict[int, str], value: Any) -> str | None:
    """The word for a raw number, or None when the purifier did not send it or sent a new one."""
    if value is None:
        return None
    return table.get(value)


def reverse(table: dict[int, str], word: str) -> int:
    for number, name in table.items():
        if name == word:
            return number
    raise ValueError(f"unknown option: {word}")


def speed_to_percentage(state: dict[str, Any]) -> int | None:
    """Fan speed as a percentage: 0 when off, 1 for super silent, then 20 per step."""
    if state.get("power") is False:
        return 0
    speed = state.get("speed")
    if speed is None:
        return None
    if speed == 0:
        return 1
    if speed in SPEEDS:
        return SPEEDS.index(speed) * 20 + 20
    return None


def percentage_to_speed(percentage: int) -> int:
    """The nearest speed at or above a percentage (1-100)."""
    step = max(1, min(5, -(-int(percentage) // 20)))
    return SPEEDS[step - 1]


def pm(state: dict[str, Any], index: int) -> int | None:
    """One of the three particle readings: 0 PM1, 1 PM2.5, 2 PM10 (A3)."""
    values = state.get("pm_sensor")
    if not isinstance(values, list) or len(values) <= index:
        return None
    value = values[index]
    return value if isinstance(value, (int, float)) else None


def filter_life_percent(state: dict[str, Any]) -> float | None:
    """Filter life left, as a share of the purifier's own nominal filter life."""
    life, nominal = state.get("filter_life"), state.get("filter_timer")
    if not isinstance(life, (int, float)) or not isinstance(nominal, (int, float)) or nominal <= 0:
        return None
    return round(max(0.0, min(100.0, life / nominal * 100)), 1)


def filter_life_days(state: dict[str, Any]) -> float | None:
    life = state.get("filter_life")
    if not isinstance(life, (int, float)):
        return None
    return round(life / 1440, 1)


def valid_schedule(text: str) -> bool:
    """24 characters, one per hour (UTC): 0 off, 1-5 a speed, A auto."""
    return len(text) == 24 and all(ch in SCHEDULE_CHARS for ch in text)


def parse_colors(text: str) -> list[int]:
    """Nine whole numbers 0-40, separated by commas or spaces."""
    parts = [p for p in text.replace(",", " ").split() if p]
    if len(parts) != COLOR_COUNT:
        raise ValueError(f"needs {COLOR_COUNT} numbers, got {len(parts)}")
    values = [int(p) for p in parts]
    if any(v < 0 or v > COLOR_MAX for v in values):
        raise ValueError(f"each number must be 0 to {COLOR_MAX}")
    return values


def format_colors(values: Any) -> str | None:
    if not isinstance(values, list):
        return None
    return ", ".join(str(v) for v in values)


def firmware(state: dict[str, Any]) -> str | None:
    """Main firmware: the A3 sends it as text in "v"; older models as a list of numbers."""
    if isinstance(state.get("v"), str):
        return state["v"]
    parts = state.get("firmware")
    if isinstance(parts, list):
        return ".".join(str(p) for p in parts)
    return None
