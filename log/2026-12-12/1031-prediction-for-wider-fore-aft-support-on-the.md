## 2026-12-12 10:31 — Prediction for wider fore-aft support on the tucked toddler

The low-effort tucked pose stayed in contact while tipping until the chest and head joined the floor. Ask whether its 12.7 cm palm-to-rear support span left too little margin for the center of mass to move. From the same static grid, choose the vertical-load-feasible pose maximizing the smaller of the two fore-aft COM-to-contact-line distances. Keep the 100% torque ceiling and the first probe's exact passive, joint PD and preloaded arms. No live outcome selects the new pose.

Predict the larger margin will lengthen the time until first extra contact and that preloading will beat the first 0/6 quiet support result. If it does not, use the additional trace to ask whether a shared local shoulder correction can control the falling pitch mode. The support bar, trials and reference-only status are unchanged. Run `python biped/toddler_kneel_probe.py --pose-policy margin --out biped/results/toddler_kneel_margin_20261212.json`.

