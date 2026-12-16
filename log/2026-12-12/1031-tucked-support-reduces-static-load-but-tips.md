## 2026-12-12 10:31 — Tucked support reduces static load but tips onto the chest

Ran `python biped/toddler_kneel_probe.py --out biped/results/toddler_kneel_quiet_20261212.json`. The [prediction](1029-prediction-for-tucked-palm-and-knee-region.md) holds body and motor limits fixed. Across 2,000 candidate poses, 1,669 could align contact heights, 328 had only the four intended support regions in contact and 28 admitted a force-balanced static allocation.

The selected low-effort pose placed 43.5% of its weight on its palms across a 12.7 cm span and required 22.1% of the lower-spine pitch cap. The friction-bounded arm of the calculation left this pose's allocation unchanged. The hands-and-feet reference used 155% of that cap in its chosen pose. The two rear regions initially touched with thigh capsule 9 mm from the knee hinge and proximal shin capsule 21 mm from it. Both surfaces contribute to rear support, with terms changing as the body rocks.

None of the passive, neutral-servo or preloaded-servo arms held all six quiet starts to the full live criterion. Across the six mirrored starts the ordinary servo kept all four intended supports loaded for 97–100% of sampled time, but the chest and head took additional load after about one second. Preloading maintained four loaded regions for 96%, delayed the same extra contact to about two seconds and still missed the tilt and height bars. The quiet failure stems from a changing posture while the motors have static headroom. It cannot be diagnosed using contact bits alone.

The lowest-motor-demand pose need not be the best-supported geometry. Compare it to the static pose with the largest fore-aft distance from center of mass to either contact line, using the same body, loads and controller. [Raw traces](../../biped/results/toddler_kneel_quiet_20261212.json).

