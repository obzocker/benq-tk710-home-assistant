# Upstream drafts

Drafts for rrooggiieerr's [library](https://github.com/rrooggiieerr/benqprojector.py) and [integration](https://github.com/rrooggiieerr/homeassistant-benqprojector), to be opened by hand.
Each file names the repository, the branch and when to open it; everything below its line is the description.

| Draft | Repository | Fork branch | When |
|---|---|---|---|
| [Add BenQ TK710](1-library-tk710.md) | library, pull request into `dev` | [`tk710`](https://github.com/obzocker/benqprojector.py/tree/tk710) | First, on its own |
| [Serial-to-network bridges](2-library-bridge-issue.md) | library, issue | [`bridge-fixes`](https://github.com/obzocker/benqprojector.py/tree/bridge-fixes) | After the overhaul, or when asked |
| [Select state](3-integration-select-state.md) | integration, pull request into `main` | [`fix-select-state`](https://github.com/obzocker/homeassistant-benqprojector/tree/fix-select-state) | After the overhaul, or when asked |
| [Setup and service bugs](4-integration-bugs-issue.md) | integration, issue | [`setup-and-service-fixes`](https://github.com/obzocker/homeassistant-benqprojector/tree/setup-and-service-fixes) | After the overhaul, or when asked |

Every opened item, comment, push and close sends the maintainer a mail, so open one at a time and change a branch only when asked.

The [`tk710`](https://github.com/obzocker/homeassistant-benqprojector/tree/tk710) branch of the integration, which takes the slider ranges from the model file, has no draft: it only has an effect once a library release contains the TK710 model file.
