# Prediction for the BOLT motion mini-exams

Freeze the velocity field. These four independent probes use the project packet front end and finite information audit. Each changes one problem at a time.

- **Packet timing.** An even acquisition tick writes its own field once at the six-tick deadline. A measured zero must be distinguishable from a missing packet. Reorder packets, duplicate them and drop one past its deadline. Expect the bounded buffer to emit the same later records and accurately mark both late and missing samples.
- **Stationary bias.** Hold the target planar acceleration fixed and cross it with sensor offsets. Expect an independently calibrated stationary interval to remove constant offset. Repeat after changing the offset after calibration to expose where that exact part expires.
- **Tilt.** Hold the ground acceleration fixed and rotate the measured gravity vector independently. Expect the gyro-leveled arrow to stay within 0.05 m/s² of the level reference on clean input. A zero-pose control should show substantial false acceleration.
- **Shell ambiguity.** Construct short, flat kinematic traces that end with identical shell and acceleration packets but have different true ground speed. Test whether a recent independently validated velocity anchor resolves the ambiguity. After that anchor expires, require unknown instead of a numeric confident estimate. The anchor in this small exam is supplied as a declared input; acquiring it is a separate problem.

Use three disturbance grids with a fresh validation grid within each. The same true target across nuisance changes is an assertion. Report joint planar-arrow information at two quantization widths, raw vector error and accepted/rejected cuts. In shell ambiguity, compare the current packet alone, a bounded anchor, and its expiry. These controlled exams establish port behaviors and limitations, rather than a route-completion result.
