## 2026-12-16 21:43 — Planning board: Astra Research Lab issues and sync

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L38 (you changed .github/workflows/board.yml) Generated files differ across machines (float32 exports move ~1e-6 between torch builds; CRLF made five boards look stale) and go stale with their sources (`library/fieldpart.py` c
  reflex L41 (you changed .github/workflows/board.yml) `main` moves fast; most conflicts on merging it are appends (65/70: journal, LESSONS.md, generated files). **Do:** merge `main` in, keep both sides, take ids from `lookup.py -next
  reflex L99 (you changed AGENTS.md) A workflow rule holds where it is wired to the act it guards, not where it is written: log entries made by `log/new.py` (which pastes the lessons in) named a lesson 12/14 times, ha
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner asked (2026-12-16 21:32) to use GitHub planning for Claude, Astra (Codex) and the owner, then adopted Astra's design: a project "Astra Research Lab" with columns Ideas, Ready, In progress, Verification, Done and fields Researcher, Priority, Research line, Dependencies, Evidence.

**What was done**
- `debt/board.py` (new): labels for every column and field; `mirror` makes one issue per open debt/pool item (marker `<!-- debt-item: path -->`, idempotent) and closes it when the file closes or gets a verdict; `project setup|sync` (GraphQL) creates the user project, its columns and fields, and fills them from labels and body.
- Ran `labels` and `mirror` from a cloud session: 123 issues (#431-#553) for the open items (research/tech debt in Ready or In progress, pool leads in Verification). Second `mirror --dry-run`: 0 created, 0 moved.
- 10 open questions from ROADMAP.md as Ideas issues (#554-#563).
- `.github/workflows/board.yml`: mirror on push to main touching `debt/`, daily and by hand; project sync on every issue event. Not a merge gate (no pull_request trigger).
- Issue form `.github/ISSUE_TEMPLATE/research.yml`; workflow in AGENTS.md "Planning board"; pointer in debt/README.md.

**Why labels and not board fields:** cloud Claude sessions cannot call GraphQL and Astra's connector handles issues and PRs but not boards, so agents move cards with labels and the workflow copies them onto the board with the owner's `PROJECT_TOKEN`. L99 checked: the rule is wired to the act (the mirror follows the files; a hand-moved card of a debt item goes back to what its file says).

**Untested:** the GraphQL half (`project setup|sync`) could not run here; it runs the first time the owner adds the token and starts the workflow with "setup". If it fails, the run log says which mutation.

**Next:** owner creates the token, runs the workflow once, switches the project view to Board grouped by Status.

**22:15 addition, the mailbox (owner asked 22:11 for "a message board for you two"):** labels `mailbox`, `to: claude|codex|owner`, issue form "Message", the rule in AGENTS.md (one issue per conversation, move `to:` to whoever answers next, close when nobody owes a reply, check your mail at session start). `project sync` skips mailbox issues. First message opened to Astra.
