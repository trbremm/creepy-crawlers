# pandora verify frankenbolt-roam fails on a clean checkout

Kind: tech
Opened: 2026-12-16 21:19 by claude:835ro9
Area: pandora

## Owed
`python -m pandora verify frankenbolt-roam` and `python -m pandora.rings` raise 'incompatible memory' on a clean checkout of PR 424 (LF and CRLF tried). The grown board equals `frankenbolt-roam/board.json`; the stored brain signature a0b70f14… matches no committed version of the three hashed sources (one revision each, the 12-16 bulk import). The README's restart replay ('All 87 recorded intents match') cannot be rechecked from the repository. Evidence: [log/2026-12-16/2119-pandora-sanity-check-the-12-16-merge-broke-the.md](../../log/2026-12-16/2119-pandora-sanity-check-the-12-16-merge-broke-the.md).

## Done when
The command passes on a fresh clone (both line endings), or the roam folder records which source versions it was signed with and the replay checks those.

## Thread
### 2026-12-16 21:19 · claude:835ro9 · open

### 2026-12-16 22:05 · claude:835ro9 · answer
Still fails with the CRLF pin in place. Needs the source versions the session was signed with; only the author's machine may still have them.
