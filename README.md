# BenQ projectors in Home Assistant

Rogier van Staveren's [BenQ Projector integration](https://github.com/rrooggiieerr/homeassistant-benqprojector) with his [library](https://github.com/rrooggiieerr/benqprojector.py), with support for the BenQ TK710.
It uses the same domain, so it replaces the original and keeps its projectors and entities: those set up with the original's release 0.1.4 or with this repository's earlier releases keep their device too.

## Where the code comes from

`custom_components/benqprojector` is built by [`scripts/build.sh`](scripts/build.sh) from the `home-assistant` branches of two forks, and [`SOURCES`](custom_components/benqprojector/SOURCES) names their commits:

| Fork | Base | Branches cherry-picked into `home-assistant` |
|---|---|---|
| [obzocker/homeassistant-benqprojector](https://github.com/obzocker/homeassistant-benqprojector) | upstream `main` | `bug-fixes`, `keep-network-device`, `fix-select-state`, `tk710` |
| [obzocker/benqprojector.py](https://github.com/obzocker/benqprojector.py) | upstream `dev` | `tk710`, `bridge-fixes` |

The build copies the library into the integration, because the Marketplace installs only that folder.
Changes are made on the fork branches first, then the build is run again.
[`upstream/`](upstream) holds drafts for proposing the branches upstream.
The version before this rebuild, 0.2.8, is kept on the [`archive/0.2.8`](https://github.com/obzocker/benq-tk710-home-assistant/tree/archive/0.2.8) branch.

## TK710 over RS-232

The TK710 is connected over RS-232 with an ESP32-C3 and a MAX3232 adapter.
The firmware for that bridge, [`benq-controller.yaml`](benq-controller.yaml), is an ESPHome TCP-to-RS-232 bridge on port 8000 with a power-on button.

| ESP32-C3 | MAX3232 |
|---|---|
| 3V3 | VCC |
| GND | GND |
| GPIO4 (TX) | TTL input |
| GPIO5 (RX) | TTL output |

1. Add `wifi_ssid`, `wifi_password` and `benq_controller__api_encryption_key` to the ESPHome secrets and install `benq-controller.yaml` with ESPHome 2026.10 or later. The baud rate must match the projector menu (115200).
2. Add the ESP32 to Home Assistant with the ESPHome integration. Without that connection it reboots every 15 minutes.

The bridge accepts one connection at a time.
The power-on button writes to the projector directly, so pressing it while Home Assistant talks to the projector can disturb one update.

## Installation

<!-- ha-marketplace:exclude-start -->
[![Open this repository in the Home Assistant Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=obzocker&repository=benq-tk710-home-assistant&category=integration)

Or go to **Settings → Marketplace**, select **Add from link** and enter `obzocker/benq-tk710-home-assistant`. The Marketplace asks you to connect GitHub if you haven't yet.
Without the Marketplace, copy `custom_components/benqprojector` to `/config/custom_components/` and restart Home Assistant.
<!-- ha-marketplace:exclude-end -->

To switch from the original integration, follow the next section instead.
Otherwise add the BenQ Projector integration and enter `socket://<IP address of the ESP32>:8000` as the serial port. The baud rate doesn't matter for a network connection; the ESP32 talks to the projector at the rate in `benq-controller.yaml`. The projector must be on.
The keystone and HDR brightness sliders are disabled by default; enable them under the projector's entities.

## Switching from the original integration

The Marketplace doesn't uninstall an integration that is still set up, and its **Delete and uninstall** also deletes the projector with its entities.
It also doesn't install this repository while the original is installed, because both use the same domain.
Swap the folders by hand instead, for example with the File editor or Samba app:

1. Make a backup.
2. Move `/config/custom_components/benqprojector` out of `custom_components`, for example to `/config/benqprojector-original`, and restart Home Assistant. The Marketplace then no longer counts the original as installed, and the projector is unavailable until the next step. Home Assistant reports the integration as missing under **Repairs**; leave that repair alone, because **Remove previous configurations** deletes the projector.
3. Install this repository and restart Home Assistant. The projector and its entities are back, so don't add it again. If the Marketplace still refuses, copy `custom_components/benqprojector` from this repository by hand instead.

Entities the TK710 does not support stay as unavailable entities and can be deleted.
To go back, do the same the other way round: move this folder out, restart, then install the original and restart again. Leave the missing integration repair alone in between.

## License

[Apache 2.0](LICENSE), like the original.
The changes to the original files are the commits on the fork branches and the build's import changes; changed Python files carry a notice.
