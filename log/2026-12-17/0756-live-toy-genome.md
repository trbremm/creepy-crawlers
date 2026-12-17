# Grow a live toy from a Chorus experiment

Starting at cb2eade3. L205 suggests a reset copy before changing a live
clock. L38 calls for a source check and a control above redraw noise.
Reuse the noise port of docs/volume/chorus.mjs, Mendel's actual card
grower, the browser exporter and DaVinci from e87b86dc. The table
decoder has no transition rule, so it cannot supply a playable world.

Prediction. At fixed seed and input, a local pulse changes nearby points
on the first step and a remote receiver later through signed links. A
no-pulse twin should stay equal. Style switches at pause must leave state
and next tick unchanged. A direct hit or score without propagation
rejects the game as a demonstration of transmission.

## Outcome

The initial folder contained README.md, request.json, best.json and
research results only. The existing ignored dish environment supplies
the local model. Run python -m pandora toy chorus-criticality --grow --live.
The local hive chose incoherent and pen twice. The measured gain is 1.5
and spread 0.05. Mendel grew seed 1 with 1,000 points and 12 neighbours.
The classroom game uses new seeded bits and noise. No reader score or
research replay is claimed. DaVinci, Leonardo and facets are the three
unchanged drawing scripts from e87b86dcd28791b8bd0f15c6e5580ed848b7c059.
No other branch changes were imported.

The tap is a local input to the live solver, one tick of radial drive
on a projection of the cloud. The lantern and threshold are supplied.
An untouched copy starts from the same material state at each tap.
The target cannot receive the tap directly. The score sees only the
difference between the two states at that point. It changes no link.

Development sweep from restart, 12 taps spaced by 30 degrees on a radius
of 126 from the lantern, quiet background and strength 6. The original
0.02 threshold was too easy, with 12 hits. The peaks, starting left
and moving down, were 0.374, 0.417, 0.054, 0.034, 0.057, 0.153, 0.214,
0.545, 0.112, 0.104, 0.106 and 0.261. We chose 0.15 for play on these
same trials. This is tuning on one board, not a held-out result.

- node volumes/check_chorus.mjs matched the noise-free Python reference
  on nine supported arms. The tap experiment uses a separate random stream.
- node chorus-criticality/check_live.cjs compared all 1,000 values at
  every tick to an independent control, also after a second fork. Target
  change was zero at tick one. The left tap at power 6 lit on tick six,
  peak 0.37438. Power 1 peaked at 0.09598. Power 6 in loud peaked at
  0.07271. Restart reproduced the full state after 40 ticks.
- python chorus-criticality/check_toy.py passed offline in Chrome, both
  themes at widths 390 and 1280. Pointer positions round differently by
  viewport. Use Tap left for an identical position. Tests cover a rejected
  direct hit, pause, step, running to expiry, restart, drawn styles, saved
  style and readout after resuming from the same intervention.
- python -m unittest pandora.test_toy passed ten tests including a second
  seed and size with a stubbed hive. Rebuild and --check work from the
  genome without calling the hive. Site check passed 180 pages.

Only the Chorus research format is supported for live growth. This is
a material toy, with no learned agent or physical device. No deployment.
