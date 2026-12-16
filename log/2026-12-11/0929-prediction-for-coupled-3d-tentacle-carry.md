## 2026-12-11 09:29 — Prediction for coupled 3D tentacle carry

Repeat the 24 matched far-mouth contacts with the live learned hook. Compare the existing split-axis reach and depth controller with a 3-D Jacobian-transpose controller of the prey position using only joints upstream of both the physical touch and the learned hook boundary. Leave the distal commands and suckers as the live hook computed them. Compare delivery, slip, timeout, and minimum mouth distance. Save 0.1 s mouth-distance traces.

Prediction: steering the grasped prey with both hinge axes reduces mouth distance during carry and delivers at least some far-mouth cases. A reduction in distance without deliveries would separate steering progress from the remaining grip or reach limit. The comparison changes the control law and its task point together, so it tests a carry replacement rather than isolating axis coupling.
