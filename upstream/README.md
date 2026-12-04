# Upstream drafts

Drafts for rrooggiieerr's [library](https://github.com/rrooggiieerr/benqprojector.py) and [integration](https://github.com/rrooggiieerr/homeassistant-benqprojector), opened by hand one at a time.
Each file names the repository, the branch and when to open it; everything below its line is the description.

"The overhaul" is the rework of both projects the maintainer announced in November 2026 ("I'm as we speak working on a big overhaul of the library and integration").
For the library it happens on `dev`, which already has 89 commits beyond the last release, 0.1.9; for the integration on `main`, beyond release 0.1.4.
It has landed once new releases of both come out; then the fork branches need rebasing onto them before the later drafts are opened.

| Draft | Repository | Fork branch | When |
|---|---|---|---|
| [Add BenQ TK710](1-library-tk710.md) | library, pull request into `dev` | [`tk710`](https://github.com/obzocker/benqprojector.py/tree/tk710) | Opened as [benqprojector.py#69](https://github.com/rrooggiieerr/benqprojector.py/pull/69) on 2026-12-04 |
| [Connection and polling](2-library-bridge-issue.md) | library, issue | [`bridge-fixes`](https://github.com/obzocker/benqprojector.py/tree/bridge-fixes) | After the overhaul, or when asked |
| [Select state](3-integration-select-state.md) | integration, pull request into `main` | [`fix-select-state`](https://github.com/obzocker/homeassistant-benqprojector/tree/fix-select-state) | After the overhaul, or when asked |
| [Setup, service and number bugs](4-integration-bugs-issue.md) | integration, issue | [`bug-fixes`](https://github.com/obzocker/homeassistant-benqprojector/tree/bug-fixes) | After the overhaul, or when asked |

Two integration branches have no draft:

- [`tk710`](https://github.com/obzocker/homeassistant-benqprojector/tree/tk710) takes the slider ranges from the model file, which needs a library release with the TK710 model file, lets minimums below zero such as HDR brightness's -2 apply, and adds the TK710 picture-mode labels.
- [`keep-network-device`](https://github.com/obzocker/homeassistant-benqprojector/tree/keep-network-device) opens network projectors with `BenQProjectorTelnet` again, so a device from release 0.1.4 keeps its identifier. Integration #66 solves this upstream by identifying the device by its config entry.
