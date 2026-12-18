# Which contacts carry “feeds”?

[View the measured comparison](plate-11.png) · [Prediction and results](../../../log/2026-12-18/1216-dreamscape-registration.md)

From the root with Node supporting --permission. Use a fresh output directory.
Only the figure needs Python Playwright with Edge.

```
python -m pandora.registration --out run --world 4187
python -m escher.registration_plate --folder run --seed 11
python -m unittest pandora.test_registration pandora.test_topology
```

Try seeds 29 and 47 for the figure or change the exam world. Each file
holds the genome, graph-only and matched practice, a twin with only the
feeds pairing reversed, eight probes in graph, scan, feeds and follows
order, and an exchange series. The room still supplies endpoint identity.
The walker sees only its local neighbours. The first 25 contacts connect
z4 to each of five motors. The last contact is tonic. Index sites across
rows from zero, left to right then top to bottom.

Pulse shows measured displacement for the first endpoint minus the
second at tick six. In Memory, delta is the normal pupil's outgoing
minus incoming weight minus the same difference in its twin. Contribution
multiplies delta by the normalized pulse difference at that site, before
motor dynamics. Dot radius scales as magnitude to power 0.34 relative
to the maximum of each column. Tiny dots below 0.45 pixels are omitted.
Effective count is squared absolute sum divided by sum of squares for
the contribution. It describes concentration, not the number of cells
needed. The test exchanges whole columns of five weights at chosen
addresses, keeping all other contacts and the navigator unchanged.

The companion registration-confounded folder preserves a failed first
control. To reproduce the fault in the first four geometries, mutate
g[0],g[1] in place instead of replacing the selected pair and omit the
pairing assertion. This corrupts shared scan supervision. Exclude that
run from the comparison.
