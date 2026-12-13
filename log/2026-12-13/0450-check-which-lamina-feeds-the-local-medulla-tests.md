## 2026-12-13 04:50 — Check which lamina feeds the local medulla tests


The [rung 5d log](0358-vision-ladder-rung-5d-a-medulla-schooled-on-the.md) flags the built-in tests. With LAMW=glam_bp_s1 I expect the original seed 1 figure and wide-field results to match the saved values for glam_s2. After wiring the declared lamina through both tests, the shelf comparison should be unchanged and the local scores should match an explicit checkpoint swap. This checks frozen parts on fixed scenes. The separate opposition experiment used its own pairing and should stay unchanged.

## Results

The local tests loaded glam_s2 even when training used glam_bp. On 919526bc with LAMW=glam_bp_s1, localmed.probe and stillmed.sign_scores on gmed_local_bpsign_s1 reproduced the old figure scores exactly and the old sign and correlation values to within 0.000001. Forcing eye.load to substitute glam_bp_s1 for glam_s2 in the same process gave the corrected scores. The patched command on 190d2e65 matched that forced pair exactly, including the unchanged shelf control when tested without substitution.

Run these commands from the repository root with the indicated environment variables. Repeat the middle line for (SEED, lamina suffix) = (1,1), (5,2), (6,3).

```
python -B vision/check_localmed_pair.py
JOB=test LAMW=glam_bp_s1 SEED=1 LSUF=_bpsign python -B vision/localmed.py
LAM=glam_bp_s1 MED=gmed_local_bpsign_s1 OSUF=_check python -B vision/oppose.py
```

The test-only command now writes a separate file ending in _test.json. I ran it for seed 1 and used localmed.evaluate for all three pairs. I replaced only the local evaluation blocks in the original result files and named both checkpoints in each arm. The training histories and shelf scores remain intact.

| Medulla and lamina seeds | Moving figure, 1× | Wide-field sign, 1× |
| --- | --- | --- |
| [1 and 1](../../vision/results/gmed_local_bpsign_s1.json) | .333 → .285 | .861 → .916 |
| [5 and 2](../../vision/results/gmed_local_bpsign_s5.json) | .328 → .295 | .735 → .887 |
| [6 and 3](../../vision/results/gmed_local_bpsign_s6.json) | .357 → .268 | .820 → .934 |

Each arrow compares the mismatched eye with the trained pair. With 12 columns, the hand locator picks the largest deviation from mean motion (96 scenes × 120 scored ticks, within one column). Wide-field sign uses the mean motion on 64 mixed scenes × 160 ticks before masking. At 1× the correct pairing helped wide-field direction in all three seeds while hurting this locator. That pattern varies with density. These are fixed scenes, with no live steering.

The separate opposition test now passes the two names directly instead of changing the shared loader. Every seed 1 opposition score matched the [original](../../vision/results/oppose_probe_bpsign_s1.json). The local direction failure stands.
