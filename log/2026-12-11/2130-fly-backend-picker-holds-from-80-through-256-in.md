## 2026-12-11 21:30 — Fly backend picker holds from 80 through 256 in replay


For seed 1 density 2 on the local Ryzen 7 3750H and GTX 1650, calibrated 13 batch sizes from 64 through 256 in steps of 16. The median paired p99 ratio and consecutive upper-range rule selected CUDA from 80 through 256. At 64 the calibration medians were CPU 2.677 ms and CUDA 3.991 ms, and at 80 they were 2.485 and 1.715 ms.

Independent validation used a fresh process, shuffled size order and different trace offsets at 14 sizes. The picker chose the lower median p99 for all ten sizes tested at or above 80. At 64, 68, 72 and 76 it kept CPU, while CUDA led in validation. This supports 80 as a conservative local deployment cutoff and leaves the precise crossover variable. At 80 validation p99 was 1.797 ms CPU and 1.500 ms CUDA. At 256 it was 4.822 ms CPU and 1.406 ms CUDA. Comparisons use three paired rounds of 200 measured ticks after 50 warmup ticks on each backend, including CUDA upload and output readback. They exclude simulation, process setup and board construction.

The PyTorch deployment constructor checks the loaded profile once per batch. Verified device selection and recurrent output agreement against an explicit CPU runner for 20 varying ticks at 64 and 80 flies. The three selection tests and 12 compiler tests passed. Raw timings, target fingerprint and validation choices are in volumes/results/fly_backend_seed1_3750h_gtx1650.json and volumes/results/fly_backend_validation_3750h_gtx1650.json.
