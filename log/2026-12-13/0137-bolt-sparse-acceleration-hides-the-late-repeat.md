## 2026-12-13 01:37 — BOLT sparse acceleration hides the late repeat trigger


[Prediction](0136-challenge-bolt-braking-trigger-at-host-cadence.md) held. I independently counted the [50-gap records](../../volumes/bolt_pascal/results/repeats.json). Hungry 294/300 became 300/300 for either brake. Fed 300/300 unchanged, with 60 late vs 214 all-repeat trajectories changed. This uses a 20 ms pilot and ideal velocity. The first counterexample to transfer is the clock.

Ran node volumes/bolt_pascal/audit_trigger.cjs volumes/bolt_pascal/results/audit_trigger.json after preparing the existing snapshot. [Reader](../../volumes/bolt_pascal/audit_trigger.cjs) uses only body-frame horizontal acceleration, a packet tick and the frozen onset threshold. [All packets scored by phase](../../volumes/bolt_pascal/results/audit_trigger.json) on fixed baseline traces from 144 prior cases. The pilot itself originally used heading alignment. My detector omits that privileged input. Independently checked each event list in Python against the sample indices modulo stride. Every detected knock coincided with sampling the first simulated impulse tick. No extra events.

| Period | Gap in 20 ms ticks | Both transients sampled | Both detected in time | Prior rescues eligible |
|---|---|---|---|---|
| 20 ms | 45 and 49 | 144/144 | 144/144 | 16/16 |
| 40 ms | 45 and 49 | 288/288 | 0/288 | 0/32 |
| 100 ms | 45 | 216/360 | 72/360 | 7/35 |
| 100 ms | 49 | 144/360 | 0/360 | 0/45 |

The gaps are odd. At 40 ms a sampler cannot land on both leading ticks. At 100 ms gap 45 can align both, gap 49 cannot. Later smaller components sometimes reach the sampler but do not cross this threshold. These are repeated phases of the same cases. Eligibility is not a measured rescue. This is point sampling of idealized leveled acceleration, without hardware filtering, packet loss or transport delay. The baseline still moves with its original pilot. Real sampling and knock shapes are unmeasured. The host requests 100 ms in sphero/hardware.py.

Verdict. A brake should be evaluated separately from detection. A 20 ms success cannot establish that BOLT can trigger it using the present host. Next compare causal motion sensing against command-only braking with a counterexample where motion and commands disagree.
