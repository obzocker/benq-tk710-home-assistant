# Library issue: connection and polling

| | |
|---|---|
| Repository | [rrooggiieerr/benqprojector.py](https://github.com/rrooggiieerr/benqprojector.py) |
| Type | Issue |
| Title | Connection and polling problems, mostly through serial-to-network bridges |
| When | After the overhaul has landed, or when asked. Rebase the branch onto the new `dev` first, recheck each problem, and update the commit links |
| Fixes | [`bridge-fixes`](https://github.com/rrooggiieerr/benqprojector.py/compare/dev...obzocker:benqprojector.py:bridge-fixes) on the fork, five commits on `dev` |

Copy everything below the line as the description.

---

Five problems on `dev`, seen with a TK710 behind a serial-to-network bridge that accepts a single client (ESPHome `uart_tcp`).
This replaces #67.
Fixes are on the [`bridge-fixes`](https://github.com/rrooggiieerr/benqprojector.py/compare/dev...obzocker:benqprojector.py:bridge-fixes) branch of my fork, one commit per problem, each with a simulator test that fails without it.
`pytest -o addopts=` gives 187 passed and 4 xfailed; the option is needed because `dev` doesn't register the `simulated_projector` marker yet.
I run them in Home Assistant with the TK710.
They are separate from #61, which is about `_wait_for_prompt()` on `main`.

### 1. The connection can be opened twice

`_connect()` has no lock, and `_send_command` calls it before taking the connection lock.
When a poll and a command both find the connection closed, both open it.
The bridge accepts one client, so one of them fails, or the streams are replaced in the middle of a command.

Fix in [688f8a7](https://github.com/obzocker/benqprojector.py/commit/688f8a7ad72a01a2d374b8d08fcf1639cc62c99d): open the connection under its own lock.

### 2. A change keeps the old poll value cached

The poll loop only forwards values that differ from the last poll.
After a change through `send_command`, the cache still holds the value from before.
If the projector then reports that value again, the listener never gets it and keeps the value it set.
This happens after a `+`/`-` step or a select change the projector doesn't keep, or when the remote changes the setting back right after.
This one doesn't depend on the bridge.

Fix in [372a1f3](https://github.com/obzocker/benqprojector.py/commit/372a1f395a17fb480006b181cb3ca056f690a486): drop a command's cached poll value once the projector answers a change.

### 3. A reply to an earlier command is read as the answer to the next one

When a command is cut off, for example by `disconnect()` during a poll, the projector still answers.
The bridge passes that answer on to the next connection, about 40 ms after it opened, so it arrives after `_send_raw_command` reset the input.
From then on each command reads the reply to the one before it.
On a TK710, after a command was cut off 5 ms after it was sent, three of the next four queries returned `None`.

Fix in [b1d1afc](https://github.com/obzocker/benqprojector.py/commit/b1d1afcb49ee83e1ca55412622b913c9cd7ca61a):

- `connect()` discards input after opening the connection, and so does the first command after a reconnect, with the connection lock, until nothing arrives for the read timeout, for about a second at most. That takes at least one read timeout longer, 0.2 s on a network connection and 0.05 s on a serial port, plus the time left-over input takes to arrive.
- While reading the answer to a command, skip a line in the `*key=value#` form whose key is another command's, within the response timeout. Raw commands aren't checked. A command that only gets such lines now fails after the response timeout instead of at once, and holds the connection lock until then, so other commands give up waiting for it after a second.

### 4. Prompt detection reads only part of the answer

`_detect_prompt()` reads once.
A TK710 that already gave its prompt answers the empty line with `\r\n*Illegal format#\r\n`, and through the bridge the second line comes about 10 ms later.
That line is then read as the answer to the power query, so `connect()` fails every time the projector was at its prompt.

Fix in [957b928](https://github.com/obzocker/benqprojector.py/commit/957b928e19af9b22804ffd336da6b16a5b8c6d24): read the answer until nothing more arrives, for about a second and 100 bytes at most.
Prompt detection takes one read timeout longer, and `has_prompt` stays `False` when the projector was at its prompt, as before.

### 5. A running command opens the connection again after `disconnect()`

`disconnect()` stops the poll and closes the connection, but a command that is opening the connection at that moment opens it again, and it stays open.
On a single-client bridge, that keeps the next connection out, for example after Home Assistant reloads the integration.

Fix in [b95cc9c](https://github.com/obzocker/benqprojector.py/commit/b95cc9cdad91207edd60ed3b2baeccd9b844609e): `disconnect()` waits for a command that is opening or using the connection, and commands don't open it again until `connect()` is called.
Commands and raw commands after `disconnect()` now return `None` instead of reconnecting.
A command that waited for the connection lock while the connection was lost also returns `None`, where it raised an `AssertionError` before.

I can open a pull request with these if you want them.
