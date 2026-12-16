# Mendel cannot grow the T1 body on main: frankenbolt words missing from the registry and FieldRunner.kernel shadows Tissue.kernel

Kind: tech
Opened: 2026-12-16 21:27 by claude:82vgyl
Area: mendel/frankenbolt.py, genome/words.json, volumes/material.py, volumes/portable.py

## Owed

On main 50352ac6, `rings.grow(rings.write())` (the births genome) fails twice:
1. `mendel.frankenbolt.words()` reads dialect `frankenbolt` from `genome/words.json`, which has no such words, so `write()` raises "Invalid inherited words".
2. With that bypassed, `volumes.material.Tissue.__init__` calls `self.kernel()`, but `volumes.portable.FieldRunner.__init__` sets `self.kernel = part["kernel"]` (a string), so it raises "'str' object is not callable".
So `python -m pandora grow ... --test births` and `verify` cannot run on main. `mendel/heading.py` repeats the growth steps (bonds identical to `frankenbolt-roam/board.json`, births reproduced exactly) as a workaround.

## Done when

`python -c "from mendel import rings; rings.grow(rings.write())"` works on main and `python -m pandora verify frankenbolt-births` passes; registering the words goes through `genome/check.py --admit` (owner's registry rules).

## Thread
### 2026-12-16 21:27 · claude:82vgyl · open

### 2026-12-16 21:30 · claude:82vgyl · answer
Open PR 424 adds words to genome/words.json and changes volumes/material.py, and PR 426 reports the same break; once one of them merges, recheck Done when and close this.

### 2026-12-16 21:59 · claude:82vgyl · close
Fixed on main by 2a41a8fc (PR 430 integration): rings.grow(rings.write()) works again and equals mendel.heading.grow() bond for bond and body for body.
