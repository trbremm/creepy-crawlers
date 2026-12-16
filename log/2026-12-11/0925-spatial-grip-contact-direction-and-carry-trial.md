## 2026-12-11 09:25 — Spatial grip contact direction and carry trial

Ran `node walk/tentacle_toy/multi/grip_probe.mjs` with the live feeding world's code, a single arm, a round stationary prey and no perturbations. Each condition had the same 24 deterministic initial touches, crossing eight angles with three segment sites. Verified first contact and catch at the designated segment on tick zero. The test hook used the true initial bearing in the contact segment's frame, with either its planar component or both components, and replaced only the distal hinge commands while holding. The live learned hook used its ordinary skin. All three kept the ordinary carry target and sucker logic.

The first mouth let almost every case deliver before 0.5 s of continuous contact. Moved the mouth farther along the same initial arm heading and reran both distances. The farther position is a stress case and its reachability while carrying was not independently established.

| Hook | Near deliveries | Far continuous contact at least 0.5 s | Far deliveries | Far slips | Far timeouts |
|---|---:|---:|---:|---:|---:|
| Learned | 24/24 | 24/24 | 0/24 | 0 | 24 |
| Hand, projected bearing | 24/24 | 16/24 | 5/24 | 10 | 9 |
| Hand, full bearing | 22/24 | 15/24 | 0/24 | 11 | 13 |

Prediction missed for this hook. The full initial direction did not improve delivery. The learned hook kept contact for the entire 301-tick window in every far case. Five deliveries under the projected hook establish that the farther mouth was reachable in some of these cases. Next isolate reach and carry with the same grasp and compare mouth-distance trajectories under the split-axis controller and a coupled 3-D controller.

[Initial near-mouth run](../../walk/results/tentacle_grip_20261211T082325761Z.json) · [Both distances](../../walk/results/tentacle_grip_20261211T082458361Z.json)
