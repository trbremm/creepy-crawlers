# Could the shoebox have moved?

L219 points to the first Spark II trace. The earlier assessment assumed
a stationary enclosure. Sliding or rotating walls would violate that
assumption. Check whether signed displacement concentrates just after
collision notifications. This is a retrospective timing check on one
private trace. Other ball contacts, missed events, rolling, odometry bias
and slip remain confounded. No independent room or box pose was recorded.

For each of 6622 successive frame pairs, subtract intent.inquiry.xy at
the earlier frame from the later one. Assign that increment and its host
duration to the near group if the earlier frame's host_t is less than W
seconds after the latest frame carrying collision_detected, including
itself. Count overlapping windows once. Totals were 872.91 seconds and
-1.681 m net on the larger-span axis, distinct from its 1.912 m range.

| W seconds | Near seconds | Near net y (m) | Remaining net y (m) |
| --- | ---: | ---: | ---: |
| 0.25 | 173.44 | -0.346 | -1.335 |
| 0.50 | 251.41 | -0.665 | -1.016 |
| 1.00 | 398.53 | -1.195 | -0.486 |

At 250 ms about 20% of both time and signed displacement fell in the
windows. At one second these shares were 46% and 71%. Neither isolates
box translation. A fixed camera tracking two box corners and the ball
against a floor marker could measure translation and rotation separately
from motion inside the box. Keep personal recordings local.
