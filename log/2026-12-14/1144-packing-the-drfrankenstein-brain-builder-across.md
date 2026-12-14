## 2026-12-14 11:44 — Packing the DrFrankenstein brain builder across projects


Before testing, see local director card drf-kit-v1. Compare a single offline kit with separate launchers. Predict that a frozen HighLife reader suppresses a stroke on an empty centre with six neighbours, while Life leaves it intact. Reject if moving the kit breaks replay or if the actuator ignores that distinction. Check all finite readout addresses and a reset. Stop at offline evidence.

[Guide and project boundaries](../../volumes/BUILDER.md) / [Linker](../../volumes/builder.py) / [Finite export](../../volumes/readouts.cjs) / [Packaging](../../volumes/kit.py) / [Checks](../../volumes/test_builder.py)

Started from 518229e2 with extensive local changes. Read sibling moire-cells (2d20851f), volumetric-networks (2c9826c9) and the older moire-experiment notes for design constraints only. Reused the lab's own modules. No sibling checkout needed. Chose a common build entry and explicit adapters over a new universal runtime. The five bud bodies retain their own simulator. The shelf contains 333 metadata/weight pairs. Most are not compiler kernels.

Windows, Python 3.13.5, Node 22.17.1, x64 VS 2022. From the root with a fresh output name run
~~~
python -B -S -m volumes pack --out kit.zip
python -B -S -m unittest volumes.test_artifacts volumes.test_robot volumes.test_robot_live volumes.test_diagrams volumes.test_mixed volumes.test_memory_classes volumes.test_morph volumes.test_shelves volumes.test_tensor_ir volumes.test_builder
~~~
52 passed. Final local volumes/results/DrFrankenstein-builder-v1.zip SHA256 11822F31534FE473959C52724212E9E62972E77D13743B3D571E563012FA1662. 747 entries, 12 rebuilt brains, 7 tests passed in extraction. The manifest pins actual working files. The earlier extraction also ran grow/evolve (10 to 7 steps, 38 swap transitions), listening (0.72 first stroke) and python -m volumes native brains/mixed.json --out native-mixed (48 ticks twice, max error 1.11e-16, reset passed). Mixed inputs, artifact and backend unchanged in final ZIP. The bud source changed independently between packs and passed the final body checks.

First failures retained here. The relay drawing names the tip root/delayed/tip instead of root/delayed, so equal hashes was the wrong prediction. Compared all 48 output ticks and all 40 fly ticks directly. The old scalar examples test rejected imports in two files. Kept its contract by moving both new files into recipes. No change to existing scalar format.

The frozen hive readers matched their compiled outputs at 162/162 addresses across two CA rules and two tape programs, seeds 11, 29, 47. Tape tasks each matched the reference on 3/3 seeds. Each CA task passed 2/3. Both seed 11 readers returned zero at all 18 addresses. No rescue or training. On empty centre, six neighbours, x_m=1 the compiled HighLife 29 and 47 suppress tick 0 and permit 18/25 at tick 8 after release. Life permits tick 0 on all three seeds. Changing only the reader to Life 29 rejects the old expected park flag at tick 0. HighLife 11 also lets the stroke through. This is a fixed-input designed brake with readout decisions compiled to a finite table. No claim about a deployed nervous system. Two folded clocks multiplied together coincided at ticks 0,24,48. Cutting the fast tip at tick 3 left only tick 0. Reopen when a consumer needs physical unit and cadence checks across the scalar boundary.
