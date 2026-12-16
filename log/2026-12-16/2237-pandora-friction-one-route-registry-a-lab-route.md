## 2026-12-16 22:37 — Pandora friction: one route registry, a Lab route kind, and designer replays that regrow

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L117 (you changed added line matches ~grow|molt|prune) At growth, carry what the small self learned only where it differs from the grown genome, then practise: in the live bug (½x → 1x leg) that gate reached the learned-at-1x ceiling i
  reflex L58 (you changed added line matches ~field_) Below 1x, fineness (state beyond ring harmonics 0-3) predicts which parts lose better than linearity. A sparse sample settling its own links offline to match its 1x self rescues 10
  reflex L208 (you changed pandora/__main__.py) A walking toddler bypassed its intended brain. **Do:** swap the hive choice, cut communication in the developed genome and disconnect the field. Check delivered motor forces and po
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner directive 22:22: "use pandora as much as you can, bypass only for
subexperiments or explore improvements back to it". The hive thread
(PR 427) reported three frictions while moving its fairer breeding into a
Pandora route. Lookup: L38 and L215 (machine-dependent hashes and floats)
bear on the third; nothing on the shelf covers route registration.

## Changes

- `pandora/routes.py` (new): one table of `grow --test` routes and their
  kind. `__main__.py` builds `--test` choices, the `--body` check, the module
  dispatch (`lobes` → `inertial_lobes` unless `--reference`) and `verify`
  from it; the two 70-name lists are gone. `anatomy.inventory()` adds each
  route module and its same-named `.mjs` to the experiment card of its kind
  unless another card already owns it, so a new route needs no anatomy line.
  Adding a route is now: write `pandora/<name>.py` (+ `.mjs`), add one name
  to `routes.py`, add its test.
- Route kind `Lab` for hive and designer experiments (design_school,
  designer, guilds, plastic_search, neighbours, crossing, recursive_cross):
  `--body Lab --test designer`. They still accept `--body Frankenbolt`, so
  every recorded command keeps working.
- `pandora/designer.py` verify compares floats within 1e-9 (relative)
  instead of exact JSON equality.

## Designer worlds do regrow

The debt item said Horizon motion worlds no longer regrow (world 9101,
r .73/.87). That comparison was against `neighbour-responses.npz`, a
different table. Against the designers' own records:

- development seed 8001: max difference 7.8e-16 (size column exact)
- exam world 9101: max difference 4.4e-16, correlation 1.0000000
- `python -m pandora verify frankenbolt-horizon/designers` failed only
  because 1e-16 differences break exact JSON equality. With the tolerance it
  replays the whole record (development, lineage, frozen, exams, motion,
  memory, results) in 4 min on one Linux core.

One machine, one replay; deterministic code, so no seeds involved.
Integer fields (ranks, lineage) still compare exactly and matched, so no
near-tie flipped a choice.

## Tests

Every `pandora/test_*.py` in its own process: 44 of 45 pass; somatic_buds
needs torch (CI's pandora-all installs it). `--body Lab --test shadow` is
refused with the list of valid pairs.

## Next

PR 427 adds `designer_fair` to the old lists; when it merges after this,
its route becomes one line in `routes.py` (kind Lab).
