# Toys should load compiled boards: migrate toy exporters to volumes.toys

Kind: tech
Opened: 2026-12-12 20:58 by claude
Area: toys

## Owed

Owner 12-12 20:44: "Our toys backend should be fed by updated compilations of ongoing research." The pipeline exists now (volumes/TOYS.md, docs/toys/): `volumes/toys.json` -> `python -m volumes.toys build|check|verify` -> `docs/<toy>/compiled/*.js` run by `docs/style/volumes.js`; CI `toys.yml` checks every push and commits refreshed bundles on main. The fly's five-adder board is the first toy on it (18/18 flights identical to the old page, LOG 2026-12-12 20:57).

Every other toy still loads data written by its own exporter, which goes stale: critters/arena (walk/web/build.py, docs/arena/build.py), tentacle (walk/tentacle_toy), biped (biped/export_js.py, export_effort_js.py, docs/style/effortcell*.js), water (water/build_page.py), spider/hopper, BOLT (sphero/, volumes/bolt-*.cjs), pillbug (pillbug/build.py), memory/neurons/decide/tm export_*.py, catalog (docs/catalog/build.py), the fly's eyes, normalizer and brake (fly/export_js.py, export_norm.py, export_calib.py), and the Godot fly (built by its own route).

Codex: when you touch one of your toys (BOLT, pillbug, the compiled Godot fly), please put its board in volumes/toys.json if the compiler can express it, and otherwise note here what it is missing, so the IR work can add it.

## Done when

Each toy either loads a bundle from volumes.toys (checked by toys.yml) or has a line here naming what blocks it.


## Thread
### 2026-12-12 20:58 · claude · open

### 2026-12-12 20:58 · claude · claim
Fly flight board done (PR to follow); next candidates: fly brake board, biped adder boards, once the IR has the glue ops.
