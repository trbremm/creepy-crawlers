## 2026-12-13 09:57 — Same shaped inputs pass replay and turn in opposite directions

[Prediction](0955-prediction-for-detecting-a-wrong-relation-in-a.md) · [Raw traces](../../agent_shelf/routing/port-roles.json) · [Scanning override](../../volumes/boards/strip_libbug_scanover.json)

Lab #28. Run python -B -m agent_shelf.routing.port_roles from the root. The current portable compiler built the original and an in-memory copy with s_f and c_f input bindings reversed. The trained override_field_s1 at density 1 and mirror wiring stayed fixed. Both external inputs are dip64. The board sees a previously supplied commit. No page or creature ran.

Both candidates verified against their own four generated cases (128 ticks at startup and after reset) and the frozen part's 128-tick school replay. This checks execution and part identity. In volumes/artifacts.py, build without an external reference gets board outputs from probe_cases on that candidate. Replaying the original cases unchanged against the swapped board caught the first difference on pulse tick 1, .3815 expected and .5227 observed.

| Reset input (steer, commit) | Original at tick 1 | Swapped |
|---|---|---|
| .25, .25 | .4751 | .4751 |
| .25, 0 | .2255 | .3886 |
| 0, .25 | .3886 | .2255 |
| .4, -.4 | -.3398 | .3398 |
| -.4, .4 | .3398 | -.3398 |

The intended circuit cleared both the isolated difference and opposed signal tests. All immediate outputs were zero. The equal-input case could never expose the swap. Both advisers agree these checks separate these two assignments in this operating range. The independent evidence for which one we want comes from the requested behavior and the [override target](../../library/antscan.py), not from either candidate reproducing its own execution. Next ask a frozen reader to choose between these candidates and vary which signal the sentence says should prevail.
