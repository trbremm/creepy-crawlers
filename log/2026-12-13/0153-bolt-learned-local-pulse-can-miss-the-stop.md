## 2026-12-13 01:53 — BOLT learned Local pulse can miss the stop window

Challenge. Can the existing frozen Local acceptance reflex match the speed threshold without sacrificing first action timing? Does its pending or completion state contribute?

Verdict. It matched all 69 successful retreats out of 72, yet missed the first brake in 24 cases. On this short port it behaved exactly like one pulse above a magnitude boundary. There is no evidence that acceptance or slow relief added value here.

Verified git blob identities at 99e4e9e9 for docs/memory/local-reflex.mjs and local-reflex-data.json. The accepted records for 11,29,47 have identical serialized part tables. All three unmodified makeSchooledReflex instances ran together. Their charges and actions agreed at every live call, so the same wheels and body serve all three. These are not three independent replications.

Native fixture checks included clear, blocked, compact, two, spaced and silence. A signed 3.5-unit pulse fired eight updates later (160 ms at 20 ms, 800 ms at 100 ms). Strength 7 took two updates, already outside the two-slot brake. Strength 8 fired immediately. At delay nine, +8 and no acceptance gave acts +1 at updates 0 and 6 and -1 at 15. With acceptance only the first remained. A second pulse at 45 fired at 46 with acceptance and relief at 9. Rearming is not always instantaneous.

In moving Knock Twice, one stimulus opposing signed startup-axis progress used 1 unit per millimetre of synthetic locator travel in 100 ms. No precharge or clipping in the adapter. First nonzero wheel request gives simulated command-port acknowledgement on the next update. Relief independently requires reduced measured absolute progress after a request and takes its opposite sign. The command socket accepted 48, including 7 without measured slowing. Another 17 slowed without any request. Neither is proof the command caused the slowing. In-window removal of both feedback lines changed zero actions. No second actions occurred. Half and double scale replay gave 0 and 66 immediate actions vs 48. The conversion is consequential and uncalibrated.

Fresh hungry worlds, gaps 43,47,49, four near-axis bearings, both floors, all three BOLT seeds. Matched and correlated. Unmodified pilot 58/72. Local and speed reflex each rescued 11 without losing any or pushing along x motion in the brake interval. Local used mean squared-command sum 33333 vs 37500 but traveled 12.02 vs 11.30 mm in the 200 ms window. Mean retreat 47.57 vs 49.82 mm. Seed 2 nominal world 95030 tick 148, +4 mm progress, speed reflex [-50,-50] vs Local zero. Both returned, ending at -101.35 and -97.84 mm respectively.

The learned port runs at 100 ms only during the two stop slots. The 20 ms pilot still provides its privileged trigger and steering. This setup terminates the Local episode when steering takes over. It cannot establish safe persistent rearming or hardware receipt. No physical data.

Run in volumes/bolt_pascal with snapshot prepared. Use node local_port.mjs bench NEW_BENCH.json, node local_live.mjs NEW_LIVE.json and node check_local.mjs NEW_CHECK.json. The checker reads preserved results/local_live.json, checks the single-threshold equivalence on every fixture and independently reruns representative matched wheel schedules. Bench and summary are in results/local_bench.json and results/local_check.json.

Next decision. Retain the variable speed reflex for immediate stopping. Test the accepted part only where retry is useful, with a persistent request and explicit dropped commands. Compare a one-bit acknowledgement latch and a single pulse, include accepted-but-unmoving and delayed-slowing cases, and require the first genuine second request to survive. Keep the independent host trigger gap visible.
