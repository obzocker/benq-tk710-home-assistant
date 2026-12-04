# Integration pull request: select state

| | |
|---|---|
| Repository | [rrooggiieerr/homeassistant-benqprojector](https://github.com/rrooggiieerr/homeassistant-benqprojector) |
| Type | Pull request from `obzocker:fix-select-state` into `main` ([compare](https://github.com/rrooggiieerr/homeassistant-benqprojector/compare/main...obzocker:homeassistant-benqprojector:fix-select-state)) |
| Title | Report the selected option in the same form as the options |
| When | After the overhaul has landed, or when asked; rebase onto it first |

Copy everything below the line as the description.

---

Select options are slugs such as `4_3`, but `current_option` returned the raw value `4:3`.
Home Assistant shows a current option that isn't in `options` as unknown, so selects with values such as `4:3`, `16:9`, `2.35` or `dci-p3` never showed their state.

`current_option` now returns the slug, like `options`.
The value sent to the projector is unchanged.

## Notes

- `dci_p3` gets its label with #66, which renames the translation key from `dci-p3`. Until then it shows its slug instead of unknown, as does `hdr+` (`hdr_`), which has no label.
- Not changed here: if the remote changes the option back right after it was set in Home Assistant, the state can stay stale until the projector reports another change, because the library only forwards changed poll values.
