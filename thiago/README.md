# Project Thiago

See [the private Windows observer](OBSERVER.md) for silent Codex turn learning.

Thiago offers a research action or abstains. It cannot run commands, grant
permission, change a conclusion or act for anyone. A suggestion carries no
authority. The current instruction always wins.

## Try it without a profile

From the checkout root, use Python 3.11 or later. No installation or network
is required. These commands use only invented events and disposable stores.

~~~text
python -B -S -m thiago.bench
python -B -S -m unittest thiago.test_pilot oppenheimer.test_thiago oppenheimer.test_dependence
~~~

## Private use is optional

Only in a private local terminal, start `python -B -S -m thiago`.
The CLI accepts interactive input only. It starts disabled on first use.
Do not paste personal observations into a chat, a report or the shell.
Keep the terminal private and avoid recorded or shared sessions.

- `inspect` shows local consent, menus, forecasts and choices. Nothing is imported.
- `enable` opts in on this device. Use `forecast n1 c1` for the first offer.
  Pick a new observation number each time. Reuse a context number only
  when it means the same thing. Use n and c followed by 1–9 digits.
- Optionally specify a smaller menu, for example
  `forecast n2 c2 explore challenge consolidate`. The fourth action
  available in the full menu is `demonstrate`.
- After deciding, enter `choose n1 ACTION` with one offered action.
  Nothing is learned from silence. Ignore a suggestion freely.
  Use `forget n2` to remove an unanswered offer.
- `correct n1 ACTION` replaces a recorded choice. `forget n1` removes it.
  Either edit of a revealed choice clears derived forecasts and pending
  offers in that context. The next prediction rebuilds from remaining choices.
- `disable` stops forecasts and learning, cancels pending offers and retains
  past choices. Inspection and removal remain available. `erase ALL` removes
  every observation and disables the tool. `quit` leaves consent unchanged.

The local SQLite file lives under `~/AppData/Local/ThiagoPilot` on Windows
or `~/.local/state/ThiagoPilot` elsewhere. It is separate from Git and Pandora.
No remote backup or sync is provided. It is unencrypted. Use a private OS
account and keep the directory off shared or synced storage. Erasure deletes
database records, without guarantees for disk remnants, backups or scrollback.

## What a forecast means

A strict majority among the last eight explicit choices in the same context
can supply a hint after at least two observations. Every choice in that
window counts, even when today's menu omits its action. The best offered
runner-up is shown with its support. Equal runner-up counts use alphabetical
order. Zero support means an available alternative only. Counts are descriptive,
not calibrated probabilities. Changing menus can distort the comparison.
The forecast is committed before the CLI requests any further input.

[Measurements](synthetic.json) and [limits](../log/2026-12-18/0913-thiago-pilot.md)
cover invented streams only. No personal benefit has been established.
