## 2026-12-11 21:36 — Native fly replay and three-way deployment calibration


Built the seed-1 density-2 board as a single-threaded MSVC x64 shared library. Five cells per fly share weights and use separate binary64 state. The runner computes sparse sums only for neurons which consume them. The Python deployment wrapper passes contiguous tensor buffers through the C interface. Both 160-tick browser-controller replay traces matched on all five output arrows at startup and after reset, maximum absolute difference 3.01e-16 or less.

The three-way CPU/CUDA benchmark includes the Python call, host outputs, allocation and CUDA transfers. Each size/backend has three paired rounds of 50 warmup and 200 measured ticks in each sweep. The first calibration gave native through 64, PyTorch CPU below 96 thereafter and CUDA from 96. Combined calibration and validation samples favored CUDA from 80. Near the transition the CPU fallback lost to native in a separate check, so the final rule retains the established native CPU implementation while its paired p99 is within 5% of PyTorch CPU below the CUDA cutoff. Native qualification elsewhere requires a 10% median paired win against both alternatives. Profiles are bound to the target, board and compiled library digest.

Final separate process, median p99 milliseconds:

| Batch | Native | PyTorch CPU | CUDA |
| ---: | ---: | ---: | ---: |
| 1 | 0.058 | 0.410 | 2.413 |
| 8 | 0.152 | 0.473 | 1.743 |
| 64 | 1.355 | 2.010 | 2.662 |
| 72 | 1.658 | 3.522 | 2.275 |
| 76 | 2.698 | 4.278 | 2.970 |
| 80 | 1.534 | 2.236 | 1.540 |
| 88 | 1.582 | 2.029 | 1.733 |
| 96 | 2.210 | 2.746 | 3.189 |
| 128 | 2.470 | 4.768 | 2.004 |
| 256 | 5.293 | 6.323 | 2.420 |

For the matching profile, pick native at 1-79 and CUDA at 80-256; outside coverage use PyTorch CPU. The picker chose the fastest median in seven of ten final checks. At 80 native and CUDA were nearly tied, and native led at 88 and 96. CUDA led at 96 in the preceding holdout. The crossover varies with timing conditions. The benchmark covers board execution with host-visible outputs, excluding physics and sensing.

The pooled profile is volumes/results/fly_deployment_3750h_gtx1650.json. Its sources field names the two raw sweeps. The first policy holdout and final check are in volumes/results/fly_deployment_holdout_3750h_gtx1650.json and volumes/results/fly_deployment_final_check_3750h_gtx1650.json.
