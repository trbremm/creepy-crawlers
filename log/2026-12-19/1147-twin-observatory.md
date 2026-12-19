# Twin neural observatory

Starting point da3de2275. Reuse the local Chronos dashboard, Compass Cord
relays, Escher hands and the L36 reset and equal-input controls. The old
wave summary cannot reconstruct individual sites. Each new paired controller
now reads three relay fields and two light output fields after the motor and
light choice. Each is a 5 by 5 by 7 mesh. A signed byte per site and the
per-frame absolute peak preserve the relative displacement to within half
a quantization step. The inspector reads displacement without changing any
state. It is absent from the controller input. Non-Cord boards have no
such fields and show an explicit absence.

The lattice diagrams show local neighbours. Wires and moving dots outside
the lattice indicate signal classes and activity schematically. They are
not measurements of individual conduction times. The LED display prefers
the last successful SDK write and labels unconfirmed intent separately.
It cannot measure light emitted by hardware. Paths share a scale and
relative origins, with gaps on reconnect. Local receipt time aligns the
live streams. There is no common position or heading calibration.

Run python -m pandora.chronos_example to rebuild the included synthetic
loop. It uses two unmodified Cord controllers, Arena profiles 71 and 97
and simulated acknowledgements without a radio or physical logs. Inspect
the browser at the loopback address printed by python -m pandora.bolt_console.
With COMPASS_TIDE pointing at the prepared synthetic fields the live selector
uses Tide. The simulation always identifies itself as Cord.

The twin console, Cord port including Tide and chronos view tests passed
in the hardware environment with the field directory set for the port tests.
An initial older Chorus port failure exposed a single hand being treated as
a list of relays. Restricting the packet to Cord fixed it. Edge tests on
five viewport sizes exercised network selection, dragging, slicing, pause,
time seek and the control drawer. A separate disposable server using the
test_chronos_pair fixtures showed both controllers streaming all five fields,
a frozen display with ongoing updates, resume and both stopped. No new
physical run or hardware timing claim.
