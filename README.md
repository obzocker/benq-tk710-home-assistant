# BenQ TK710 in Home Assistant

Control a BenQ TK710 over RS-232 with an ESP32-C3 and a MAX3232 adapter.

- `benq-controller.yaml`: ESPHome firmware. TCP-to-RS-232 bridge on port 8000, plus a power-on button.
- `benq_tk710/`: Home Assistant component for the [BenQ Projector integration](https://github.com/rrooggiieerr/homeassistant-benqprojector) (tested with 0.1.4). Adds a TK710 profile and makes the sliders send their value directly.

## Wiring

| ESP32-C3 | MAX3232 |
|---|---|
| 3V3 | VCC |
| GND | GND |
| GPIO4 (TX) | TTL input |
| GPIO5 (RX) | TTL output |

## Installation

1. Add `wifi_ssid`, `wifi_password` and `benq_controller__api_encryption_key` to the ESPHome secrets and install `benq-controller.yaml`. The baud rate must match the projector menu (115200).
2. Add the ESP32 to Home Assistant with the ESPHome integration. Without that connection it reboots every 15 minutes.
3. Install the BenQ Projector integration and add the projector via **Network** with the ESP32's IP address and port 8000. The projector must be on.
4. Copy `benq_tk710` to `/config/custom_components/`.
5. Add `benq_tk710:` to `configuration.yaml` and restart Home Assistant.

The bridge accepts one connection at a time.
