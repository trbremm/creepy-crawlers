## 2026-12-14 13:34 — Pandora Project IT checks runtime capabilities

Project IT asks what the current Pandora process can use. Chose a calculation
over listing more hardware because doctor already finds packages. Prediction
in SPAWN pandora-it-001 before testing. A discoverable package can fail and
changing Python startup can change capabilities on the same host.

Added pandora/it.py for shared discovery and bounded checks, catalog.py for
doctor reuse, language.py for passive chat, __main__.py for explicit probes,
registry.py for six levels and test_it.py for failure controls. See pandora/README.md.

Windows, Python 3.13.5, 64-bit, 8 reported logical CPUs. No seeds.
Repeated the pair after switching Torch to exact scalar output comparison.
Both pairs agreed.

- python -m pandora it --probe (also --json) returned 30 on 5/5 backends
  including NumPy, Python, Node and Torch CPU and CUDA.
- python -S -m pandora it --probe passed Python and Node, 3 missing dependencies.
- python -m pandora "Project IT" showed five untested. levels pandora.it
  mapped the computational port to pandora/it.py.
- python -B -S -m unittest pandora.test_it passed 4/4. A temporary numpy.py
  raised ImportError after discovery. Zero verified in this single-backend test.
- python -B -S -m unittest discover -s pandora -t . initially hit 6 errors
  from Git reporting missing GIT_CONFIG_VALUE_0. With GIT_CONFIG_COUNT=0
  scoped to the test shell all 29 passed.

Use verified only for this calculation. Next compare a representative board
against reference outputs before making performance or deployment decisions.
