## 2026-12-12 23:46 — BOLT direct motor deployment decision and prediction

Owner wants full control, no stabilization in BOLT deployment. Check the command boundary before hardware. Predict explicit stabilization off before any drive, signed independent commands, stop on loss or bad output, no roll calls, and no changes to passive observation. Verify with fake body, Node worker and pinned SDK. Keep commissioning bounds, no physical tests.
