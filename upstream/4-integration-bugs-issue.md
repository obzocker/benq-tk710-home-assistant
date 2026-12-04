# Integration issue: setup and service bugs

| | |
|---|---|
| Repository | [rrooggiieerr/homeassistant-benqprojector](https://github.com/rrooggiieerr/homeassistant-benqprojector) |
| Type | Issue |
| Title | Zero polling interval, connection left open after a failed setup, services reaching the wrong projector, new device for network projectors |
| When | After the overhaul has landed, or when asked |
| Fixes | [`setup-and-service-fixes`](https://github.com/rrooggiieerr/homeassistant-benqprojector/compare/main...obzocker:homeassistant-benqprojector:setup-and-service-fixes) on the fork, four commits on `main` |

Copy everything below the line as the description.

---

Four bugs on `main` in `__init__.py` and `config_flow.py`.
The first three show most with a serial-to-network bridge that accepts a single client, such as ESPHome `uart_tcp`.
Fixes are on the [`setup-and-service-fixes`](https://github.com/rrooggiieerr/homeassistant-benqprojector/compare/main...obzocker:homeassistant-benqprojector:setup-and-service-fixes) branch of my fork, one commit each.
They work with `benqprojector==0.1.9` and with the library's `dev` branch; I tested both with a TK710.

### 1. A polling interval of 0 breaks setup

The options form accepts 0, but `BenQProjector.connect()` asserts that the interval is positive.
After saving 0, the entry fails to set up with an `AssertionError`.

Fix in [6910364](https://github.com/obzocker/homeassistant-benqprojector/commit/691036443e890de2c5c9080f1301603925907c3c): a minimum of 1 in the form, and a saved 0 falls back to the default.

### 2. A failed setup leaves the connection open

When `connect()` fails, setup raises `ConfigEntryNotReady` without closing the connection.
A single-client bridge then refuses the retry while the old socket is open.
An exception from `connect()`, such as a timeout on the model query, ends as a setup error instead of a retry.
The config flow's connection test also leaves the connection open when `connect()` raises.

Fix in [37a2d81](https://github.com/obzocker/homeassistant-benqprojector/commit/37a2d81cc92a99929e2471169e7dcda002c6a9f3): close the connection whenever setup doesn't complete, raise `ConfigEntryNotReady` for library errors, and always close the config flow's test connection.

### 3. `send` and `send_raw` reach the wrong projector

Each config entry registers both services again, with a handler bound to its own coordinator.
The last projector to load receives every call, whichever device is selected.
After that entry unloads, the services still target its disconnected projector, and `send` reconnects it.

Fix in [1231e5c](https://github.com/obzocker/homeassistant-benqprojector/commit/1231e5cea213a39f4dc32a368fd24f792bef70cf): register the services once in `async_setup`, and look up the projector of the selected device on each call.

### 4. Network projectors get a new device

Since dec6cef, setup opens a network entry with `BenQProjectorSerial("socket://host:port", ...)` instead of `BenQProjectorTelnet(host, port)`.
For a projector that doesn't report its MAC address, the device identifier changes from `host:port` to `socket://host:port`.
After an upgrade from 0.1.4, the entities move to a new device without the name and area of the old one.

Fix in [9b6eb94](https://github.com/obzocker/homeassistant-benqprojector/commit/9b6eb945e82aa537ce649344c46a635892739d92): open network entries with `BenQProjectorTelnet` again.
#66 fixes this as well, by identifying the device by its config entry and moving the existing device over.
