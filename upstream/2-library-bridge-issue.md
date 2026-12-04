# Library issue: serial-to-network bridges

| | |
|---|---|
| Repository | [rrooggiieerr/benqprojector.py](https://github.com/rrooggiieerr/benqprojector.py) |
| Type | Issue |
| Title | Serial-to-network bridges: double connections, stale replies and cached poll values |
| When | After the overhaul has landed, or when asked |
| Fixes | [`bridge-fixes`](https://github.com/rrooggiieerr/benqprojector.py/compare/dev...obzocker:benqprojector.py:bridge-fixes) on the fork, three commits on `dev` |

Copy everything below the line as the description.

---

Four problems on `dev` with a serial-to-network bridge that accepts a single client, such as ESPHome `uart_tcp`, seen with a TK710.
Fixes with simulator tests are on the [`bridge-fixes`](https://github.com/rrooggiieerr/benqprojector.py/compare/dev...obzocker:benqprojector.py:bridge-fixes) branch of my fork, three commits on top of `dev`.
The whole suite passes with them, and I use them with the TK710 in Home Assistant.

### 1. The connection can be opened twice

`_connect()` has no lock, and `_send_command` calls it before taking the connection lock.
When a poll and a command both find the connection closed, both open it.
The bridge accepts one client, so one of them fails, or the streams are replaced in the middle of a command.

Fix in [728053f](https://github.com/obzocker/benqprojector.py/commit/728053f0de8e2d08d0643ddb5490f280baef69de): open the connection under its own lock.

### 2. A change keeps the old poll value cached

The poll loop only forwards values that differ from the last poll.
After a change through `send_command`, the cache still holds the value from before.
If the projector then reports that value again, the listener never gets it and keeps the value it set.
This happens after a `+`/`-` step or a select change the projector doesn't keep, or when the remote changes the setting back right after.

Fix in [728053f](https://github.com/obzocker/benqprojector.py/commit/728053f0de8e2d08d0643ddb5490f280baef69de): drop a command's cached poll value once the projector answers a change.

### 3. A reply to an earlier command is read as the answer to the next one

When a command is cut off, for example by `disconnect()` during a poll, the projector still answers.
The bridge passes that answer on to the next connection, about 40 ms after it opened, so it arrives after `_send_command` reset the input.
From then on each command reads the reply to the one before it.
On a TK710, after a command was cut off 5 ms after it was sent, three of the next four queries returned `None`.

Fix in [dc64853](https://github.com/obzocker/benqprojector.py/commit/dc64853a010949175b626474547b10c557083203): after opening the connection, discard input until nothing arrives for the read timeout, and while reading an answer, skip a response or echo of another command.

### 4. Prompt detection reads only part of the answer

`_detect_prompt()` reads once.
A TK710 that already gave its prompt answers the empty line with `\r\n*Illegal format#\r\n`, and through the bridge the second line comes about 10 ms later.
That line is then read as the answer to the power query, so `connect()` fails every time the projector was at its prompt.

Fix in [3b28600](https://github.com/obzocker/benqprojector.py/commit/3b2860000fbc1902dce317840bc2c277f2ffad35): read the answer until nothing more arrives.

I can open a pull request against `dev` with these once the overhaul has settled.
