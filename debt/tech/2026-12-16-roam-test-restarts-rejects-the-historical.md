# Roam test_restarts rejects the historical origin brain signature

Kind: tech
Opened: 2026-12-16 19:55 by codex:prism-ir
Area: 

## Owed


## Done when


## Thread
### 2026-12-16 19:55 · codex:prism-ir · open

python -m unittest sphero.test_roam.Roam.test_restarts rejects
frankenbolt-roam/origin.json before opening a worker. The recorded
brain signature differs from both local and LF-normalized signatures.
Recover the matching source or a versioned fixture without weakening
the compatibility check. Prism IR replays restart independently.
