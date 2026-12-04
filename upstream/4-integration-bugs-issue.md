# Integration issue: setup, service and number bugs

| | |
|---|---|
| Repository | [rrooggiieerr/homeassistant-benqprojector](https://github.com/rrooggiieerr/homeassistant-benqprojector) |
| Type | Issue |
| Title | Setup, service and number bugs |
| When | After the overhaul has landed, or when asked. Rebase the branch onto it first, recheck each bug, and update the commit links |
| Fixes | [`bug-fixes`](https://github.com/rrooggiieerr/homeassistant-benqprojector/compare/main...obzocker:homeassistant-benqprojector:bug-fixes) on the fork, four commits on `main` |

Copy everything below the line as the description.

---

Four bugs on `main`.
This replaces #77.
Fixes are on the [`bug-fixes`](https://github.com/rrooggiieerr/homeassistant-benqprojector/compare/main...obzocker:homeassistant-benqprojector:bug-fixes) branch of my fork, one commit per bug.
I tested them with a TK710 in Home Assistant, with `benqprojector==0.1.9` from PyPI and with the library's `dev` branch plus my fixes for it.

### 1. A polling interval of 0 breaks setup

The options form accepts 0, but `BenQProjector.connect()` asserts that the interval is positive.
After saving 0, the entry fails to set up with an `AssertionError`.

Fix in [829d19b](https://github.com/obzocker/homeassistant-benqprojector/commit/829d19b280bea8dc24c505c5e56bfd91e3463a59): a minimum of 1 in the form, and a saved 0 falls back to the default.

### 2. A failed setup leaves the connection open

When `connect()` fails, setup raises `ConfigEntryNotReady` without closing the connection.
A serial-to-network bridge that accepts a single client then refuses the retry while the old socket is open.
With 0.1.9, a timeout on the model query fails an assertion in `connect()`, which ends as a setup error instead of a retry.
The config flow's connection test also leaves the connection open when `connect()` raises.

Fix in [d0b67b1](https://github.com/obzocker/homeassistant-benqprojector/commit/d0b67b1b840c10ee2736214fc365e307307d2593): close the connection whenever setup doesn't complete, raise `ConfigEntryNotReady` for library errors, and always close the config flow's test connection.

### 3. `send` and `send_raw` reach the wrong projector

Each config entry registers both services again, with a handler bound to its own coordinator.
With more than one projector, the last one to load receives every call, whichever device is selected.
After that entry unloads, the services still target its disconnected projector, and `send` reconnects it.

Fix in [0dd2edd](https://github.com/obzocker/homeassistant-benqprojector/commit/0dd2edd2d8f3a16cef552fe36f52900fcb405ea7): register the services once in `async_setup`, and look up the projector of the selected device on each call.

### 4. Setting a number starts from the value Home Assistant shows

`async_set_native_value` steps from the entity's current value.
While that value is unknown, for example HDR brightness without an HDR picture, it compares `None` with a number and raises `TypeError`.
When the projector refuses a step, it stops and reports success, and the entity shows the value it counted instead of the projector's.

Fix in [dc4cfe3](https://github.com/obzocker/homeassistant-benqprojector/commit/dc4cfe3a55ae37972189f6a62fd71cadea574c22): read the value from the projector before stepping, send the whole number of steps to the requested value, and read it back.
A value that isn't finite or isn't a whole number of steps away raises `ServiceValidationError`.
A projector that isn't on, or a value that can't be read or isn't reached, raises `HomeAssistantError`.
When the value can't be read back, the entity shows the value the poll last reported, so it stays in step with the poll, which only reports values that changed.
Two settings of the same number run one after the other.
