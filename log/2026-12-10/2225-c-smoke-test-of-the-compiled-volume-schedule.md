## 2026-12-10 22:25 — C++ smoke test of the compiled volume schedule

[Fixed protocol](2224-pre-run-native-descriptor-compiler-smoke-test.md). Cloud g++ 14.2.0 was available. Generated C++20 straight-line runners from the existing flat descriptors, with bounded delay storage and double arithmetic. Built with `g++ -O3 -std=c++20 -ffp-contract=off`. All 386 ticks across five cases matched the exact Python reference with maximum absolute error zero, including the flag outputs. Rust was not installed and was unnecessary for this smoke test.

| Matched workload | Median elapsed per 120 ticks |
|---|---:|
| Generated JavaScript | 10.7835 µs |
| Generated C++ | 0.7707 µs |

Each backend warmed up for 2,000 runs and then ran five batches of 20,000, with the amount of the first pulse varying over seven values. Both materialized all outputs and produced the identical consumed checksum 28148.391887192247. G++ compile time including linking was 1.766 s. C++ reused a caller-owned output buffer, while the JavaScript runner allocated the returned trace, so the 14× ratio is an end-to-end comparison of these runners and not an isolated language speed ratio. Parsing and generation were outside the timing. The native generator, generated source, executable, and matching benchmark script are in `/workspace/work/native-volume`. No native dependency was added to the main runner. The next performance check needs a representative shelf kernel and matching output allocation before choosing an execution backend.
