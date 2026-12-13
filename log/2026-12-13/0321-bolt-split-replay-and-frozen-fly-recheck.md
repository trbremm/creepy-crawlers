## 2026-12-13 03:21 — BOLT split replay and frozen fly recheck


I ran the three [handoff commands](../../sphero/PLAN_pascal_growth.md#start-here) at eb139949 and after merging with c6f0b76c. The supplied split kept all 4,832 post-split decisions on 32 simulated routes. Duplicating the endpoint changed 282. Forced route and admission outputs reached their ports. All three policies passed the existing full-rate checks on the 32-room qualification set. Half-rate results are descriptive.

The extra lamp is worth keeping. At full rate the first policy and the scripted baseline both had median error 28.82 cm, yet the first policy made five distant corrections against three. Test admission alone on new rooms before making a retention claim. The split was prescribed and no learning took place.

I also checked the [earlier frozen fly blocker](../../debt/tech/2026-12-12-compiler-reads-fly-weights-from-the-toy-export.md). On Windows, python -m volumes.toys check initially reported five stale boards with CRLF checkout. With those five generated files checked out as LF, the rebuild reported all five unchanged. After rebuilding, the [quickstart commands](../../.github/workflows/volume-quickstart.yml) passed both latch cases and the fly replay (120 arrows over 24 ticks, one reset, maximum error zero). The earlier weight mismatch did not recur here. Its cause remains open.
