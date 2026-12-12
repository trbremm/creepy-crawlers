## 2026-12-12 15:29 — Prediction for BOLT surface listening without motors


Before testing, base 057dee8c. The commissioning loop may discard burst packets because its queue holds one observation. For surface listening, expect a separate accelerometer stream to retain all three raw axes and their host times even when packets arrive in a burst, without touching drive control or needing a locator. A missing frame, fabricated regular timestamp or motor call would reject this recorder. Compare a synthetic burst with the existing controller and observe checks. A fake stream cannot establish which vibrations reach a BOLT.

Result. All nine checks passed with `python -B -m unittest sphero.check_hardware`. An isolated fake BOLT without a drive interface delivered three accelerometer packets together before the consumer could read. The recorder kept all three raw triples and callback gaps of 13 and 33 ms. A silent stream raised a timeout. No Bluetooth connection was made.

For a real test, install the pinned hardware requirements and run `python sphero/hardware.py scan`. On a stationary BOLT use `python sphero/hardware.py listen --address ADDRESS --seconds 30 --interval-ms 20 --out table.jsonl` with the printed address. Keep quiet first, then try repeated single taps and pairs. Repeat at 100 ms and on the couch with distinct output names. The requested interval is metadata. Measure gaps from host_t in seconds. SDK callback scheduling and Bluetooth can distort timing. No tap detection, command meaning or source bearing has been established by this check.
