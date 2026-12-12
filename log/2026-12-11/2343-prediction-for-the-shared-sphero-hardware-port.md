## 2026-12-11 23:43 — Prediction for the shared Sphero hardware port

The first uncertain link is whether a timed motion sample can reach the same controller port as the twin and return a bounded roll. The mapping should preserve stop, direction after an oriented frame change, and independent controller state on reset. It merges different attitudes and impacts that produce the same planar sample, so it cannot identify who caused a bump.

On fixed replay, predict that the existing twin controller has identical outputs before and after the JSON boundary, including after reset. In an isolated transport fixture, predict that unavailable samples or invalid commands end the session with a stop attempt, and that both model paths scale and pass through the same telemetry fields. Any divergence sends us back to framing, freshness, or command conversion before fitting behavior.

The first physical evidence must come from each live body. Start with stationary telemetry, then one short supervised pulse per body. If the measured displacement does not follow the commanded heading, resolve the device axes and heading zero before connecting a learned board. The handwritten pulse supplies known drive at the roll port and can be retired from bring-up once a frozen board passes the same direction, stop and latency checks.
