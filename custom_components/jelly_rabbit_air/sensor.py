"""Readings: air quality, particles, odor, filter, fault, and a few diagnostics."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.const import (
    PERCENTAGE,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    EntityCategory,
    UnitOfTime,
)

try:  # the newer name; the old constant goes away in Home Assistant 2027.8
    from homeassistant.const import UnitOfDensity

    MICROGRAMS_PER_CUBIC_METER = UnitOfDensity.MICROGRAMS_PER_CUBIC_METER
except ImportError:  # Home Assistant before the rename
    from homeassistant.const import (
        CONCENTRATION_MICROGRAMS_PER_CUBIC_METER as MICROGRAMS_PER_CUBIC_METER,
    )
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import RabbitAirConfigEntry
from .entity import RabbitAirEntity
from .values import FAULT, FILTER_TYPE, ODOR, QUALITY, filter_life_days, filter_life_percent, lookup, pm


@dataclass(frozen=True, kw_only=True)
class RabbitAirSensor(SensorEntityDescription):
    value: Callable[[dict[str, Any], dict[str, Any]], Any]  # (state, info) -> value
    needs: str | None = None  # the state field that must be present for the entity to exist
    needs_info: str | None = None


def _signal(state: dict[str, Any], info: dict[str, Any]) -> Any:
    if state.get("rssi") is not None:
        return state["rssi"]
    return (info.get("rssi") or {}).get("cur")


SENSORS: tuple[RabbitAirSensor, ...] = (
    RabbitAirSensor(
        key="air_quality",
        translation_key="air_quality",
        device_class=SensorDeviceClass.ENUM,
        options=list(QUALITY.values()),
        value=lambda s, i: lookup(QUALITY, s.get("quality")),
        needs="quality",
    ),
    RabbitAirSensor(
        key="pm1",
        device_class=SensorDeviceClass.PM1,
        native_unit_of_measurement=MICROGRAMS_PER_CUBIC_METER,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda s, i: pm(s, 0),
        needs="pm_sensor",
    ),
    RabbitAirSensor(
        key="pm25",
        device_class=SensorDeviceClass.PM25,
        native_unit_of_measurement=MICROGRAMS_PER_CUBIC_METER,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda s, i: pm(s, 1),
        needs="pm_sensor",
    ),
    RabbitAirSensor(
        key="pm10",
        device_class=SensorDeviceClass.PM10,
        native_unit_of_measurement=MICROGRAMS_PER_CUBIC_METER,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda s, i: pm(s, 2),
        needs="pm_sensor",
    ),
    RabbitAirSensor(
        key="odor_level",
        translation_key="odor_level",
        device_class=SensorDeviceClass.ENUM,
        options=list(ODOR.values()),
        value=lambda s, i: lookup(ODOR, s.get("gas")),
        needs="gas",
    ),
    RabbitAirSensor(
        key="filter_life",
        translation_key="filter_life",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value=lambda s, i: filter_life_percent(s),
        needs="filter_life",
    ),
    RabbitAirSensor(
        key="filter_days_left",
        translation_key="filter_days_left",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.DAYS,
        suggested_display_precision=0,
        entity_registry_enabled_default=False,  # the same fact as Filter life, in days
        value=lambda s, i: filter_life_days(s),
        needs="filter_life",
    ),
    RabbitAirSensor(
        key="filter_type",
        translation_key="filter_type",
        device_class=SensorDeviceClass.ENUM,
        options=list(FILTER_TYPE.values()),
        entity_category=EntityCategory.DIAGNOSTIC,
        value=lambda s, i: lookup(FILTER_TYPE, s.get("filter_type")),
        needs="filter_type",
    ),
    RabbitAirSensor(
        key="fault",
        translation_key="fault",
        device_class=SensorDeviceClass.ENUM,
        options=list(FAULT.values()),
        entity_category=EntityCategory.DIAGNOSTIC,
        value=lambda s, i: lookup(FAULT, s.get("error")),
        needs="error",
    ),
    RabbitAirSensor(
        key="wifi_signal",
        translation_key="wifi_signal",
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        native_unit_of_measurement=SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value=_signal,
    ),
    RabbitAirSensor(
        key="fan_run_time",
        translation_key="fan_run_time",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.HOURS,
        suggested_display_precision=0,
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value=lambda s, i: i.get("mup"),
        needs_info="mup",
    ),
)


async def async_setup_entry(hass: HomeAssistant, entry: RabbitAirConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    state, info = coordinator.state, coordinator.info
    async_add_entities(
        RabbitAirSensorEntity(coordinator, d)
        for d in SENSORS
        if (d.needs is None or state.get(d.needs) is not None)
        and (d.needs_info is None or info.get(d.needs_info) is not None)
    )


class RabbitAirSensorEntity(RabbitAirEntity, SensorEntity):
    entity_description: RabbitAirSensor

    @property
    def native_value(self) -> Any:
        return self.entity_description.value(self.coordinator.state, self.coordinator.info)
