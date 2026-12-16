## 2026-12-12 22:18 — Toddler sway lives in two modes; a turned arrow does not beat two opposing pulls


Owner 12-12 22:17 (on the cancellation failure, log 22:04): "Balance probably moves up and down as waves of different harmonics." Coordinator's reading, tested here as two cheap checks before any school: (1) does the sway live in a few chain modes? (2) does carrying "pull back" and "brake" as one arrow (lean, −lean-rate·T) and turning it by φ = atan(Kd/Kp) avoid the adder's cancellation error?

**(1) Modes.** Logged the support-leg and trunk joint angles every 0.02 T in the full shift–lift–return episode, toddler gains s1, seeds 900000–900003, g = 0 and 1; SVD of the centred angles. Variance in modes 1, 2, 3:

| | g=0 toddler | g=1 adult |
| --- | --- | --- |
| sagittal (ankle, knee, hip, two spine, neck pitch) | .75, .18, .04 | .71, .20, .06 |
| lateral (ankle, hip, two spine, neck roll) | .88, .11, .01 | .81, .15, .04 |

Two modes carry 93–99% in both planes at both sizes, and their shapes match across growth. Lateral mode 1 is ankle roll against hip roll (the leg tilting under a level pelvis: the weight shift itself); lateral mode 2 and sagittal mode 1 are the spine and neck bending together with amplitude growing upward (.4, .5, .7: a string's first harmonic); sagittal mode 2 is the ankle lean with a small opposite hip (the ankle strategy). This is under the scaffold, which shapes it; it is not yet free sway. It suggests a lean board of two channels per plane, and that mode shapes carry through growth.

**(2) Turned arrow.** Held pairs with lean e ≤ .25 and a rate that nearly cancels (u = Kp·e − Kd·vT within ±.04; Kp 1, Kd 1.2), 300 per cell, shelf field adder seeds 1–3. RMS error on u: two opposing pulls into one adder vs one arrow turned by −φ (exact rotation) passed through the adder and read on x:

| seed | ½× | 1× | 3× |
| --- | --- | --- | --- |
| 1 | .018 vs .029 | .007 vs .013 | .002 vs .006 |
| 2 | .036 vs .025 | .011 vs .018 | .002 vs .005 |
| 3 | .011 vs .037 | .003 vs .013 | .005 vs .006 |

The turned arrow is worse in 8 of 9 cells. The adder's error is a few percent of the whole arrow in any direction, and the turned arrow is as long as the state, while the command is its small projection. Rotation does not shrink the state, so it does not remove the precision demand. What would: a signal that is small whenever no action is needed (the "where will I be" point, extrapolated lean), sensed or computed by a part whose precision is set by that small signal.

Parts-in-the-loop gain school (main line) still running.
