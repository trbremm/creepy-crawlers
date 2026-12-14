# Project DARWIN

Maintain [the bestiary](../docs/bestiary/index.html) in place. The [original request](../log/2026-12-08/0859-site-bestiary-page-one-schematic-per-working.md) calls for a schematic per successful integration. The page itself holds the list.

## Run a pass

1. Compare recent integration reports in [the log](../log/) and [parts shelf](../PARTS.md) with the contents. Follow the join from separately trained parts to a measured whole across several seeds. Keep partial results and hand-written decisions visible. Single parts belong in the catalog.
2. Check the actual version, baseline, seeds, repeated worlds and failure cases in the saved runs. Distinguish the scored board from today's toy. Cite a dated report and stable result files. Shared summaries may have been overwritten.
3. Keep stable fragment links. Update the contents, status, labelled schematic, six fields, footer date and journal together. Follow the [page rules](../docs/README.md) and try the linked experiment.
4. Run `python darwin/check.py` from the repository root with Python Playwright and local Chromium or Chrome. It serves files from docs inside the browser test. No server or network access is needed.

The check compares contents and cards in order, checks broad status, accessible schematic labels, fields and local page destinations, then follows the fly link and tests fruit placement and spin. It reads the six original flight files and checks the displayed means and crash counts. It cannot discover omitted creatures or verify the other cards' numbers.

## Next review

Start with the [scanning antenna board](../docs/antennae/index.html). Trace whether the current toy still uses the hand-written commitment rule described in PARTS.md. Check which configuration earned the wood-pile scores before giving the board its own schematic or extending the library bug's.
