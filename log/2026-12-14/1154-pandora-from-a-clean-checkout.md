## 2026-12-14 11:54 — Pandora from a clean checkout

Prediction in director card pandora-entry. A dynamic catalog should still
find the log and report absent workflow guides without local state. Compared
with a fixed list, it can also pick up experiments added between sessions.

Added pandora/ for the CLI, shared catalog, loopback chat and tests. Updated
README and ROADMAP and added .github/workflows/pandora.yml for CI.
Windows, Python 3.13.5, no seeds. Run
`python -B -S -m unittest -v pandora.test_pandora` and
`python -B -S -m pandora doctor --release`. Seven tests passed locally.
The log alias and path matched direct output byte for byte. The agent test
used a Python stdin echo returning 7. No external agent ran.

At inspection, 1,648 script paths and seven shortcuts locally. A temporary
clone of 518229e2 with only pandora/ added in a throwaway commit, cloned
again, found 686 script paths and zero guides for those shortcuts. Six
tests passed, the agent handoff skipped, release check correctly failed.
The clean server launched with -B -S and Chrome opened Tools then log.
Also exercised search, numbered replies and missing guides at 390 and
1200 pixels, and NEWS brief creation in the working tree. Playwright's
bundled browser was absent, so used the installed Chrome channel.

The check measures discovery and handoff, not whether every experiment runs.
Next, review the uncommitted tools and their inputs before distributing.
Recheck workflow coverage and an actual board from a release clone.

