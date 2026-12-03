"""Adds a TK710 profile and direct slider values to the BenQ Projector integration.

Home Assistant updates remove files from the benqprojector package, so the
profile is copied back on every start if it is missing or outdated.
"""

import asyncio
import contextlib
import importlib.util
import json
import logging
from pathlib import Path

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv, entity_registry as er
from homeassistant.helpers.start import async_at_started
from homeassistant.loader import IntegrationNotFound, async_get_integration

DOMAIN = "benq_tk710"
CONFIG_SCHEMA = cv.empty_config_schema(DOMAIN)
_LOGGER = logging.getLogger(__name__)

# TK710 ranges where the integration's sliders use others
RANGES = {
    "sharp": (0, 15),
    "hkeystone": (-30, 30),
    "vkeystone": (-30, 30),
    "hdrbri": (-2, 2),
}
SLIDER_LOCK = asyncio.Lock()


def _install_profile() -> bool:
    spec = importlib.util.find_spec("benqprojector")
    if spec is None:
        _LOGGER.error("The BenQ Projector integration is not installed")
        return False
    target = Path(spec.origin).parent / "configs" / "tk710.json"
    profile = (Path(__file__).parent / "tk710.json").read_text()
    if target.exists():
        current = target.read_text()
        # Leave a profile shipped by the integration itself alone
        if current == profile or '"benq_tk710"' not in current:
            return False
    target.write_text(profile)
    return True


async def _async_set_value(self, value: float) -> None:
    key = self.entity_description.key
    wanted = str(int(value))
    current = None
    async with SLIDER_LOCK:
        # A busy connection can use up the timeout before the value is sent
        for _attempt in range(2):
            # Keystone is applied without a confirmation; waiting longer blocks other commands
            with contextlib.suppress(TimeoutError):
                async with asyncio.timeout(1 if "keystone" in key else None):
                    current = await self.coordinator.async_send_command(key, wanted)
            if current != wanted:
                current = await self.coordinator.async_send_command(key)
            if current == wanted:
                break
    if current is not None:
        self._attr_native_value = float(current)
        self.async_write_ha_state()
    if current != wanted:
        raise HomeAssistantError(
            f"The projector did not confirm {key} {wanted}. Is there an HDMI signal?"
        )


async def _async_patch_sliders(hass: HomeAssistant) -> None:
    try:
        integration = await async_get_integration(hass, "benqprojector")
        number = (await integration.async_get_platform("number")).BenQProjectorNumber
    except (IntegrationNotFound, ImportError, AttributeError) as ex:
        _LOGGER.warning("Sliders keep their original behaviour: %s", ex)
        return

    def limit(index: int, name: str) -> property:
        def get(self) -> float:
            if self.entity_description.key in RANGES:
                return RANGES[self.entity_description.key][index]
            return getattr(super(number, self), name)

        return property(get)

    number.native_min_value = limit(0, "native_min_value")
    number.native_max_value = limit(1, "native_max_value")
    number.async_set_native_value = _async_set_value


def _remove_unsupported(hass: HomeAssistant, entry_id: str, commands: list[str]) -> None:
    registry = er.async_get(hass)
    for entity in er.async_entries_for_config_entry(registry, entry_id):
        key = entity.unique_id.removeprefix(f"{entry_id}-")
        if key not in commands and key != "projector":
            registry.async_remove(entity.entity_id)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    await _async_patch_sliders(hass)
    if await hass.async_add_executor_job(_install_profile):
        _LOGGER.info("TK710 profile installed")
        text = await hass.async_add_executor_job(
            (Path(__file__).parent / "tk710.json").read_text
        )
        commands = json.loads(text)["commands"]

        async def reload_projector(hass: HomeAssistant) -> None:
            for entry in hass.config_entries.async_entries("benqprojector"):
                if entry.data.get("model") != "TK710":
                    continue
                if entry.state is ConfigEntryState.LOADED:
                    await hass.config_entries.async_reload(entry.entry_id)
                _remove_unsupported(hass, entry.entry_id, commands)

        async_at_started(hass, reload_projector)
    return True
