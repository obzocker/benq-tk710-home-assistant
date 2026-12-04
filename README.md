# BenQ projectors in Home Assistant

A fork of the [BenQ Projector integration](https://github.com/rrooggiieerr/homeassistant-benqprojector) 0.1.4 and its [library](https://github.com/rrooggiieerr/benqprojector.py) 0.1.9 by Rogier van Staveren, with support for the BenQ TK710.
It uses the same domain, so it replaces the original and keeps its projectors and entities.

The TK710 is connected over RS-232 with an ESP32-C3 and a MAX3232 adapter.
The firmware for that bridge, [`benq-controller.yaml`](https://github.com/obzocker/benq-tk710-home-assistant/blob/main/benq-controller.yaml), is an ESPHome TCP-to-RS-232 bridge on port 8000 with a power-on button.

## Wiring

| ESP32-C3 | MAX3232 |
|---|---|
| 3V3 | VCC |
| GND | GND |
| GPIO4 (TX) | TTL input |
| GPIO5 (RX) | TTL output |

## Bridge

1. Add `wifi_ssid`, `wifi_password` and `benq_controller__api_encryption_key` to the ESPHome secrets and install `benq-controller.yaml` with ESPHome 2026.10 or later. The baud rate must match the projector menu (115200).
2. Add the ESP32 to Home Assistant with the ESPHome integration. Without that connection it reboots every 15 minutes.

The bridge accepts one connection at a time.
The TK710 needs its command prompt before every command; if the log says "No command prompt detected", reload the integration.
The power-on button writes to the projector directly, so pressing it while Home Assistant talks to the projector can disturb one update.

## Installation

<!-- ha-marketplace:exclude-start -->
[![Open this repository in the Home Assistant Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=obzocker&repository=benq-tk710-home-assistant&category=integration)

Or go to **Settings → Marketplace**, select **Add from link** and enter `obzocker/benq-tk710-home-assistant`. The Marketplace asks you to connect GitHub if you haven't yet.
Without the Marketplace, copy `custom_components/benqprojector` to `/config/custom_components/` and restart Home Assistant.
<!-- ha-marketplace:exclude-end -->

To switch from the original integration, follow the next section instead.
Otherwise add the BenQ Projector integration via **Network** with the ESP32's IP address and port 8000. The projector must be on.
The keystone and HDR brightness sliders are disabled by default; enable them under the projector's entities.

## Switching from the original integration

The Marketplace doesn't uninstall an integration that is still set up, and its **Delete and uninstall** also deletes the projector with its entities.
It also doesn't install this repository while the original is installed, because both use the same domain.
Swap the folders by hand instead, for example with the File editor or Samba app:

1. Make a backup.
2. If you used the earlier `benq_tk710` add-on, remove `benq_tk710:` from `configuration.yaml` and delete `/config/custom_components/benq_tk710`.
3. Move `/config/custom_components/benqprojector` out of `custom_components`, for example to `/config/benqprojector-original`, and restart Home Assistant. The Marketplace then no longer counts the original as installed, and the projector is unavailable until the next step. Home Assistant reports the integration as missing under **Repairs**; leave that repair alone, because **Remove previous configurations** deletes the projector.
4. Install this repository and restart Home Assistant. The projector and its entities are back, so don't add it again. If the Marketplace still refuses, copy `custom_components/benqprojector` from this repository by hand instead.

Entities the TK710 does not support stay as unavailable entities and can be deleted.
To go back, do the same the other way round: move this folder out, restart, then install the original and restart again. Leave the missing integration repair alone in between.

## License

[Apache 2.0](LICENSE), like the original.
The Python files carry a notice where they were changed; the manifest and the translations were changed too.
