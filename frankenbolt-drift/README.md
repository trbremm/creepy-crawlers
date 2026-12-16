# Can Frankenbolt recognise an external push?

[Prediction](../log/2026-12-16/0000-t1-drift.md) · [Mendel](../mendel/drift.py) · [Brain](../volumes/drift.mjs) · [Tests](../pandora/drift.py) · [Independent score](../pandora/drift_score.py)

The soft cloud chooses its own movement. At each of 107 sites, recursive least squares predicts the projection of velocity along the site axis using the last five applied rolls and a constant. Each site retains a slowly relaxing estimate of its offset. The spatial pattern reconstructs a possible bias for observation. Local prediction offsets and learned motor sensitivities drive the second port of a field adder. That field supplies the final motor intent. A restoring response is supplied by the experimenter. No downhill label, assigned heading, ordered probes or score enters the living brain. The model assumes roughly stationary dynamics. No calibration distinguishes a slope from wind, steering error, sensor drift, or wall interaction.

## Tests

[Hidden additive velocity](synthetic.json) at 1.2 cm/s. A deliberately simple world responds at three times the encoded applied speed. The mean velocity error relative to each brain's own uncorrected, encoded intent over the second half of a 25 s run fell from 1.2 to 0.657 cm/s across four imposed directions. A level world gave a residual estimate below 0.007 cm/s. Replacing the push with a sensor offset produced the same estimate, and correction made true tracking worse. This is a counterexample to identifying slope from velocity alone.

[Soft cloud](soft.json) and [paired](pair.json) are earlier console recordings replayed on fixed inputs. Fit the first half, then predict the second half. Allowing an offset changed velocity RMSE from 3.390 to 3.374 cm/s and from 6.552 to 6.556 cm/s respectively. Weak evidence. Angles belong to the session, with no global reference.

[Passive T1](passive.jsonl) supplied 50 samples over 5.28 seconds. No motor commands were sent. Peak reported speed over the final 20 samples was 0.015 cm/s. The internal attitude of a stationary spherical robot does not measure the floor angle. Without applied rolls this learner records no directional evidence.

## First live floor run

[Trace](run-1/window-01.jsonl) · [Score](run-1.json) · [Stop](run-1/stop.json)

T1 at 4.12 V, one 25 s motor window, five quiet readings after stop. The PC volume reproduced all 239 intents and its final state offline. The learned port changed 199 requested commands in a same-input replay. This does not establish improved physical tracking.

178 of 231 powered frames fell in one 45° sector. Integrated speed gave 2.03 m travel and integrated velocity gave about 1.65 m net displacement. Around 18 s, speed collapsed while the motors were still commanded and internal pitch rose above 20°. No collision event arrived. A physical obstruction is plausible and unverified. Opposing halves differed by 175.3° in fitted bias. Held-out velocity RMSE with drift was 9.54 cm/s versus 9.29 without. The full run failed the prediction test. A post hoc split limited to the first 17.8 s favoured the offset slightly, but the poor coverage remains. No downhill bearing established.

## Second live floor run

[Trace](run-2/window-01.jsonl) · [Score](run-2.json) · [Stop](run-2/stop.json)

T1 at 4.10 V, 25 s motor window, five quiet readings after stop. All 239 intents and the final state reproduced. Integrated travel 2.29 m, estimated displacement 1.99 m. The 135–180° sector accounted for 212 of 231 powered frames versus 178 of 231 previously. Circular mean requests were 150.5° and 145.2° respectively, each in its own local frame. Speed fell sharply near 22 s with elevated pitch and no registered collision. The two half-run offset estimates differed by 155.8°. Held-out RMSE with the offset was 7.400 cm/s versus 7.393 without. Neither run showed a predictive advantage for drift. A common room direction cannot be inferred.

## Third live floor run, 90° clockwise

[Trace](run-3/window-01.jsonl) · [Score](run-3.json) · [Rotation audit](rotation.json) · [Stop](run-3/stop.json)

The same genome and fresh starting state ran at 4.09 V. Transport added 90° to each powered heading and inverted the mapping on planar feedback and the orientation reference. Body-local signals stayed local. Five quiet frames after stop. All 238 intents and the checkpoint reproduced. The audit verified all 227 powered headings and the return mapping of odometry and applied roll. No global heading reference was recorded.

The path integrated to 1.52 m with 0.25 m net displacement. Across powered frames there were 18 changes over 90° versus one in each earlier trial. Heading concentration fell from 0.883 and 0.917 to 0.102. All eight sectors were visited by commands. This single rotated trial cannot separate changed initial conditions, sensory feedback and physical surface effects. The offset estimates from the two halves differed by 21.7°, but including the offset worsened held-out velocity RMSE from 7.68 to 7.79 cm/s. No reliable downhill identification.

## Offline reproduction

    python -m pandora verify frankenbolt-drift
    python -m pandora.drift frankenbolt-drift
    python -m pandora.drift_score frankenbolt-drift soft pair
    python -m pandora.drift_score frankenbolt-drift run-1 run-2 run-3
    python -m pandora.rotation_check

The worker runs disconnected from the hive. Reconnecting clears the directional model. No ordinary memory, web brain or firmware was replaced.
