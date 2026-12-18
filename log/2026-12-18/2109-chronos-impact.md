# Does an impact end a Chronos pulse?

L20 and the 13 Dec 0219 missing receipt control suggest separating the
command from the body's response. Prediction from volumes/bolt-value.mjs
at f9d6abe0a. Changing only acceleration should leave the next pulse
unchanged. Removing velocity feedback should advance the second pulse.

Run python -B -m pandora.chronos_impact with Node on PATH. At 10 Hz,
the first pulse began at frame 6. With reported speed 0.2 m/s on frames
9 and 10 the next request came at 127, including with a 3 g sample on
frame 11. Without the speed response the next request came at 13.
Passing local JSONL paths instead compares recorded decisions against
replay and a second replay with a constant accelerometer. Keep files
and individual traces local. Both live excerpts reproduced and the
acceleration cut changed no decisions.

This is fixed input replay. Motion can indirectly affect reuse and
settling. The 0.19 s request window and zero heading are supplied.
Peak speed can count a rebound as success. The next comparison needs
equal early speed and different later progress. Measure displacement
and reversal independently before interpreting contact or escape.
No live changes.
