## 2026-12-12 18:09 — Prepare light yaw and compass before first contact

Base 5bf60b94. Separate from duet. The twin assumes continuous compass heading, but the BOLT SDK exposes a north-yaw calibration notification and relative attitude. Preserve both separately. The SPRK+ SDK exposes attitude only among the requested channels. Prediction on replay: light falls under shade then recovers while posture stays steady. Crossing +179 to -179 should show a two-degree change. A missing north callback must leave north unknown. Stationary recording may never initiate compass calibration. No physical commands in this work session.

[Recorder and experiment](../../sphero/LIGHT.md) · [viewer](../../docs/bolt/light.html). Run python -B -m unittest sphero.check_hardware sphero.check_light_compass in the pinned environment and python -B sphero/check-light-browser.py with Chrome and Playwright.

Synthetic 10 Hz demo medians 300.21, 47.99, 294.79 lux. Signed boundary crossed without a full-turn artifact. An early timestamp subtraction put a boundary sample into the preceding third. Rounded elapsed times to nanoseconds and tested all three bins. The two pinned SDK decoders mapped injected payloads to signed yaw on both and lux on BOLT. Calibration success and timeout used simulated callbacks. Chrome checked the two formats, explicit reference, invalid input and a 375-pixel viewport. All 19 host tests passed offline.

No Bluetooth scan, connection or motion occurred. Actual firmware support, light scale, drift, signed convention relative to north and delivery timing remain unverified. Keep the hardware channels apart from the simulated compass and steering until measured.
