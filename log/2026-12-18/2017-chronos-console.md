# Chronos on loopback

Prediction and reuse. Following L09, keep the paired rolling and stationary
controls in the existing five-second launcher. The page should show different
responses to the same initial question. Reuse Pyro for the motor trace.

Run Chronos-Page.cmd and open http://127.0.0.1:8735/ in Chrome. Rolling
requested at 0.6 s and registered motion at 1.2 s before manual Stop.
Stationary at 390 px width spent all three requests (0.6, 1.3, 2.1 s)
without registering motion. The body stayed within the viewport width.
In an isolated serve(0) instance with scan returning one fake device and
run_selected waiting on the stop event, selecting the device left Start
disabled until confirmation. Escape after Connecting released the fake
and displayed Stopped. All 18 tests passed with python -m unittest
pandora.test_value sphero.check_hardware.

No real scan or movement. The browser requests a stop through the host.
Actual BLE response and stopping latency remain unmeasured.
