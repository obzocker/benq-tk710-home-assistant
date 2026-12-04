# Library pull request: Add BenQ TK710

| | |
|---|---|
| Repository | [rrooggiieerr/benqprojector.py](https://github.com/rrooggiieerr/benqprojector.py) |
| Type | Pull request from `obzocker:tk710` into `dev` ([compare](https://github.com/rrooggiieerr/benqprojector.py/compare/dev...obzocker:benqprojector.py:tk710)) |
| Title | Add BenQ TK710 |
| When | First, on its own |

Copy everything below the line as the description.

---

Adds the BenQ TK710. No library code changes.
I run it in Home Assistant from my fork.

## Changes

- `benqprojector/configs/tk710.json`: model file for the TK710, with a new `value_ranges` key: `sharp` 0 to 15, `hkeystone` and `vkeystone` -30 to 30.
- `tests/test_tk710.py`: tests built from bytes captured on a TK710, listed in the module docstring.
- `quirks.md`: with the lamp on, the TK710 doesn't echo a command sent after the prompt that answered a separate empty line; it answers an absolute keystone value with an empty line only; and it refuses picture settings for about 4.5 s after a source switch.
- `README.md`: TK710 added to the known projectors.
- Test setup:
  - `pyproject.toml` registers the `simulated_projector` marker, which existing tests already use. Without it, `--strict-markers` stops collection on `dev`.
  - The simulator treats `hkeystone` as a number, like `vkeystone`.

The library doesn't read `value_ranges`. The integration can use it for the slider ranges with `get_config("value_ranges")`, which 0.1.9 already has.
If you'd rather not add a new key, I'll drop it.

## Testing

TK710 behind an ESPHome serial-to-network bridge at 115200 baud.

- Simulator: 180 passed, 4 xfailed.
- `pytest tests/test_tk710.py --hardware socket://<bridge>:8000`: in standby the standby test passes; with the lamp on the connection and keystone step tests pass. `test_examine` fails on the projector, also with a picture on the input, see the notes.
- Ranges: `*sharp=15#` is accepted and `*sharp=16#` gets `*Block item#`. `*vkeystone=-30#` is applied and `*vkeystone=-31#` gets `*Block item#`.

## Notes

- The keystone test steps and steps back instead of using `restore_settings`, because the TK710 doesn't answer an absolute keystone value, so a restore can't be confirmed.
- The simulator answers absolute keystone values and accepts any sharpness, so these two quirks have no test.
- `test_examine` fails on the TK710 at the picture modes: the examiner switches through the sources and back, and pauses about 4 s before the picture modes, but the TK710 answers `*appmod=?#` with `*Block item#` for about 4.5 s after the source switch. It passes against the simulator.
- `test_examine` doesn't cover the TK710's own picture modes (`rpg`, `fps`, `hdrrpg`, `hdrfps`, `hdruser1`), because the examiner only tries the modes in `all.json`.
