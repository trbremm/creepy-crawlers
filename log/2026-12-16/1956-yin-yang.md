# Yin and Yang · prediction

“Give yang a brain. Create one if you suggest” / “I want yang to be wiser” / “Yin impulsive and curious”

Pandora has no SPRK+ grow target. Reuse the validated Mendel Aster recipe and restricted ring worker for Yang, with light disconnected and measured motion following zero delivered drive. Keep Yin’s memory out. Intervenability and lookup L210 suggest checking first eligible changes, including exact restart. I expect retained prediction corrections to lower mean projected velocity error on a repeated motion trace. A tie or loss against a fresh adaptive copy counts against that interpretation. Compare also to the uncorrected forecast. With no delivered drive, Aster's effort strain should be zero. Do not infer wiser choices from that experiment.

For Yin compare the same Effort genome with faster directional habituation. Expect identical first intent, then stronger early familiarity and earlier departure from a repeated direction. Compare motion in the same simulated worlds. A bigger trace alone cannot establish curiosity. Neither personality implies criticality.

## What happened

Yang's first Aster pass scored 1.4734 and the second 1.4758. Lookup on speed memory found no part for distinguishing identical angles at different speeds. The Yang fork spreads the angular key over six overlapping speed bands using only the preceding velocity. A quarter-strength sensory error can load the seams during passive motion. Disconnecting the speed address restores the earlier pair of errors. Yang scored 1.0738 and 0.5060 on the same 49 transitions against 1.0613 without correction. These are mean squared projected errors in drive units. This is a development replay, with no evidence of transfer yet. The initial ball movement was not labelled.

Two live motor-free recordings on the host reached 49 and 97 updates with a matching checkpoint chain. One connection timed out before the successful trials. Only the volume produces intent. The recording path sends none of it. Local state lives in .yang/memory.json with one previous copy. Missing here are active drive feedback, an ambient light sensor, evidence of criticality and an independent fresh-world assessment.

Yin's Spark doubles habituation from 3 to 6. With repeated 4 cm/s forward velocity, intent first turned past perpendicular after 0.5 s versus 0.8 s for Fatigue. Removing familiarity erased the difference. In six 18-second planar twins Spark visited 27 cells summed across worlds against 32 and travelled less in five. The faster change in intent does not establish wider exploration.

Run python -m pandora.partners and python -m unittest pandora.test_partners pandora.test_sprk pandora.test_deck. Rebuild the annotated replay with python -c "from pandora.partners import build_replay; build_replay()". The sample inputs remain unchanged. The two replays start fresh and from the reconnected first state. Only live recording writes to Yang's private checkpoint. No hive runs in these workers.

## First autonomous roll · 20:06

Owner request “Let Yang move on its own. I want to see what it does”. Floor confirmed clear. Lookup on roll motor stop found no matching lesson. Reused sphero.curious_t1.Gate and hardware.run_body. Yang received the previous applied roll in the sensor packet and chose every intent. The host limited speed and stopped the run. [48 samples and commands](../../pandora/yang-first-roll.jsonl) · [runner](../../pandora/yang_roll.py). Open /sprk#roll for playback only.

At 0.7 seconds the host admitted motor 20 at device heading 348 degrees. At 1.5 seconds the locator reported 7 cm forward and about 25.1 cm/s, crossing the 22 cm/s ceiling. Intent remained positive. The gate sent zero. The locator settled at 13 cm forward and 1 cm left. The owner reported agreement by sight. This is a single floor observation, not a calibration. The commanded speed in model units substantially underestimated observed speed. Recheck the body gain before increasing exposure.

Private .yang/roll-20261216-200643.jsonl links the parent and final checksums. Replaying all packet(row) inputs with worker("yang"), reconnect(previous state) and CUT matched all 48 summary outputs and the final volume state exactly. Zero attempted network calls. Memory writes advanced from 97 to 144.

## First paired run · 20:10

The owner confirmed both floor positions and asked for motor caps without a measured-speed cutoff. pandora.paired_roll used two independent workers after a shared connection barrier. Both peaked at 10/255. The overlap in their nonzero drive intervals was approximately 1.69 s. Time, distance, initial stillness, telemetry and power checks remained. No shared heading frame or interaction test.

Yin ran Spark from a fresh branch (frankenbolt-console/spark/session-000001/window-01.jsonl). Integrated travel reached 6.2 cm before the stop request. No post-stop stream. Yang resumed from 144 updates and finished at 191 (.yang/pair-20261216-201024.jsonl). Its locator ended 5 cm forward and 2 cm right in its own frame. These measures differ and cannot rank distance covered. Both checkpoints loaded after the trial.
