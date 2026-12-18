# Project Thiago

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

## Experimental retention

In the same private terminal use `adaptive n3 c1` instead of `forecast n3 c1`
for one experimental forecast. Available actions and consent, inspection,
correction, deletion and disabling controls are unchanged. The original
forecast remains the default. Neither model can execute a suggestion.

This reader replays only choices made with exactly the same context and
set of options. Menu order does not matter. One contradiction grows a
candidate. A second consecutive match moves it into the active position.
The old address survives for eight further comparable choices, so a return
can restore it after one confirmation. This also makes false returns costly.
Unrelated visits do not age it. Four equally spaced exceptions at intervals
of 2–12 visits can predict the next exception. Two missed occurrences retire
that pattern. Changing the incumbent clears it.

The display shows active traces, the pending alternative, the dormant
address, remaining comparable visits, the detected interval and recent
counts over at most 40 observations. Support is descriptive. All state is
rebuilt from explicit choices in reveal order. Shrinking a trace only
reduces influence. Use `forget` or `erase ALL` for actual deletion.

To reproduce the synthetic pilots without opening a profile:

~~~text
python -B -S -m thiago.frontiers
python -B -S -m thiago.tool_probe
python -B -S -m unittest thiago.test_retention
~~~

[Candidate research questions](retention.json) are sorted by missed correct
answers against a simpler alternative. They come from supplied scenario
questions and can include appropriate abstentions. The [tool comparison](menus.json)
uses invented menus and a temporary Pandora database. No live routing
change follows from either report. [Interpretation](../log/2026-12-18/0920-retention.md).

## Practice with research dilemmas

In a private Windows session double-click **Teach Thiago.cmd** in the checkout
root, or run `python -B -S -m thiago.practice` with Python 3.11+ and Tk.
Practice starts disabled. Enable it yourself only if you want to save answers.
Choose what you would try first. No answer is required. Skipped cards return
on the next round. Closing mid-card preserves a pending hidden forecast.

The 16 cards cross four subjects with four situations. Before each choice
the pilot records a forecast from earlier answers in that situation. It needs
at least two answers and a strict majority. After choosing, inspect the guess
and alternative. Use **Ask by subject** or **Ask by situation** for a suggestion
without saving another example. The two views may disagree. They have no
authority. Wording and groups are supplied and the tool does not read free text.

Use **Review answers** to correct or forget one. Corrections invalidate older
forecasts for that situation. Subject hints are recomputed. Disable cancels
pending offers. Erase deletes the practice records and disables practice.
This separate unencrypted file, `practice-v1.sqlite3`, sits beside the manual
pilot file and follows the same local storage cautions. The two stores have
separate consent, disable and deletion controls. No observer integration.
See the [invented trials](../log/2026-12-18/1011-thiago-practice.md).
