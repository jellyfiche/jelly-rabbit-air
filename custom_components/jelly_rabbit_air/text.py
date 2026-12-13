"""Two settings that are text: the hourly schedule and the mood light colour values."""

from __future__ import annotations

from homeassistant.components.text import TextEntity, TextEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import RabbitAirConfigEntry
from .entity import RabbitAirEntity
from .values import format_colors, parse_colors, valid_schedule

SCHEDULE = TextEntityDescription(
    key="schedule",
    translation_key="schedule",
    entity_category=EntityCategory.CONFIG,
    native_min=24,
    native_max=24,
    pattern=r"[0-5A]{24}",
)
COLORS = TextEntityDescription(
    key="mood_light_colors",
    translation_key="mood_light_colors",
    entity_category=EntityCategory.CONFIG,
    entity_registry_enabled_default=False,  # nine raw numbers; what each one colours is not known yet
)


async def async_setup_entry(hass: HomeAssistant, entry: RabbitAirConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    entities: list[TextEntity] = []
    if coordinator.state.get("schedule") is not None:
        entities.append(Schedule(coordinator, SCHEDULE))
    if coordinator.state.get("color") is not None:
        entities.append(MoodLightColors(coordinator, COLORS))
    async_add_entities(entities)


class Schedule(RabbitAirEntity, TextEntity):
    """24 characters, one per hour in UTC: 0 off, 1-5 a speed, A auto. Used while Hourly schedule is on."""

    @property
    def native_value(self) -> str | None:
        return self.state_data.get("schedule")

    async def async_set_value(self, value: str) -> None:
        value = value.strip().upper()
        if not valid_schedule(value):
            raise ServiceValidationError(
                "The schedule is 24 characters, one per hour (UTC): 0 for off, 1 to 5 for a speed, A for auto."
            )
        await self.coordinator.send({"schedule": value})


class MoodLightColors(RabbitAirEntity, TextEntity):
    @property
    def native_value(self) -> str | None:
        return format_colors(self.state_data.get("color"))

    async def async_set_value(self, value: str) -> None:
        try:
            colors = parse_colors(value)
        except ValueError as err:
            raise ServiceValidationError(f"The mood light colours are nine whole numbers from 0 to 40: {err}.") from err
        await self.coordinator.send({"color": colors})
