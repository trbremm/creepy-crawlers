## 2026-12-12 20:37 — One compiler command line: python -m volumes dispatches to DrFrankenstein

Debt item `debt/tech/2026-12-12-two-volume-compiler-clis-python-m-volumes-and.md`; Codex's answer (12-12 20:23): keep `python -m volumes` public, bring the DrFrankenstein commands under it by dispatch, keep `python -m volumes.drf` as an alias.

**Change.**
- `volumes/__main__.py`: subcommands `build`, `verify`, `run`, `native`. `build --target auto` (default) writes the portable `volumes-artifact` when `volumes/artifact.py` accepts the descriptor, else the `drfrankenstein-volume`; if both reject it, the error names both reasons. `--target artifact|drf|godot` forces one; `--reference` implies `drf`. `verify` dispatches on the artifact's `format`; `run` and `native` require a DrFrankenstein artifact and say so otherwise.
- `volumes/drf.py`: the build and stream code moved into `build()` and `run()` so both entry points share it; its own CLI is unchanged.
- `volumes/QUICKSTART.md`, `volumes/README.md`: use `python -m volumes`; the latch needs `--target drf` to be streamed with `run`.
- `.github/workflows/volumes.yml`: the board loop now goes through `python -m volumes` (plus one `run`), and a second step checks that the alias builds a byte-identical relay artifact.
- `volumes/test_artifacts.py`: new `test_public_cli_dispatch`.

**Checks (this container, Python 3.13).**
- Every descriptor built before and after: the portable outputs for `examples/latch.json` and `boards/fly-frozen.json` are byte-identical to the old `python -m volumes`; `relay`, `fly`, `mixed` through the new command and `latch --target drf` are byte-identical to `python -m volumes.drf` (same SHA-256). All verify (field max errors 2.8e-17, 1.7e-16, 1.4e-16).
- `python -m volumes native` on relay: max error 1.1e-16, reset passed. `run` on relay gives the travelling pulse (0.577 at tick 1 on `first`, 0.552 at tick 2 on `second`).
- `python -S -m unittest volumes.test_artifacts volumes.test_tensor_ir volumes.test_mixed`: 21 tests OK; `volumes.test_shelves` OK; `check_engine.py` OK. Godot target still emits the controller.

Which descriptors take which format (both compilers tried on every descriptor in `volumes/examples` and `volumes/boards`): all 7 scalar examples build in both; `fly-frozen` only portable; `fly`, `relay`, `mixed` only DrFrankenstein. So auto never changes what a previously working `python -m volumes build` wrote.
