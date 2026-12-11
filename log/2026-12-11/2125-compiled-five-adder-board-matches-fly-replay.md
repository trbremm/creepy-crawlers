## 2026-12-11 21:25 — Compiled five-adder board matches fly replay and CUDA wins at batch 256


Compiled field seed 1 at density 2 (96 neurons per instance). The schedule has one ready group containing five instances, zero-initialized independent recurrent state, and two one-tick inter-cell links. The CPU runner matched all ten scalar components exactly at every tick on two 160-tick headless traces from the shipped fly controller, with normalized eyes and brake both off and on. Replayed both traces again after reset. The original 12 compiler tests and the six exported field parity checks passed.

One timing sweep on the Ryzen 7 3750H and GTX 1650 with Node 22.17.1 and PyTorch 2.6.0+cu124. Each row has 40 warmup ticks and 200 measured ticks. PyTorch uses dense binary64 weights and one CPU thread. Wall time includes input upload and synchronous readback of all five arrows for CUDA. PyTorch takes prepacked host tensors; Node takes named vectors. Figures cover board execution; sensing, physics, packing from a live scene and actuation are outside timing.

| Creatures | Node p99 ms / creature-ticks per s | Torch CPU | Torch CUDA |
| ---: | ---: | ---: | ---: |
| 1 | 0.788 / 4,757 | 0.199 / 6,734 | 1.373 / 1,280 |
| 8 | 3.575 / 5,363 | 0.321 / 36,337 | 1.856 / 7,925 |
| 64 | 17.634 / 6,019 | 1.069 / 84,570 | 1.241 / 81,649 |
| 256 | 60.959 / 6,313 | 4.648 / 79,315 | 2.078 / 194,145 |

The prediction held at one creature. CUDA first led at 256 among the sizes sampled. The largest observed absolute PyTorch error versus JavaScript was 3.53e-16 or less across all checked traces and batch sizes. This one host/seed sweep does not establish a portable dispatch threshold.
