# Twin port for persistence

Start from a22714bdc. L36 suggests checking reconnect boundaries. The previous
Cord hardware port built a different board from the continuity experiment.
Enable the new path only when COMPASS_TIDE points at a prepared directory.

Run python -m pandora.tide_port DIRECTORY, set COMPASS_TIDE to that directory
and run python -m unittest pandora.test_cord_port. Launch with python -m
pandora.bolt_console on loopback. Without the variable the previous controller
remains available. The supervisor carries the setting through a server restart.

The offline generator uses continuous training seed 1103. Both fields received
3328 updates. Yin occupied 621 addresses and Yang 1032. Each hemisphere gets
an independent copy of its own body profile. No active motor state, unresolved
feedback or world labels enter the port. The reader learns during a connection
and survives a Bluetooth relink. A new play session loads the synthetic starting
field again. Earlier long sleep and physical states were left separate.

The 100-frame port test for each body includes a reconnect at frame 55.
Both produced motion, votes, bilateral feedback and pressure-modulated writes
with the expected lamp and peer paths. A separate moving smoke test used
pandora.tide_life.run with the persistence card, seed 1103, 175 learning frames
and 140 replay frames. Both replayed exactly across restart. Erasing the field
shifted maximum requested headings by 0.26 and 3.31 degrees respectively
without detectable travel changes at four decimals. No navigation benefit
or cross-session hardware memory is established.
