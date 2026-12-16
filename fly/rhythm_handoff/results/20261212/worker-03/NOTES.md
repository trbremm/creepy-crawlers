# Rhythm fly

## Reusable part

`cadence.cjs` implements a deterministic interval classifier with private state and no trained weights. It consumes only rising-edge events and elapsed time. It classifies gaps as short (43–90 ms), long (105–165 ms), or invalid. The windows accommodate the published intervals and sampling uncertainty.

Evidence becomes one after three consecutive alternating gaps. Every three-gap window of the grouped sequence contains a repeated interval class, so it cannot establish evidence with correctly detected edges. A repeated class restarts the count at one. Invalid intervals clear it. Silence exceeding 180 ms clears evidence and interval history. The reader operates independently of hunger.

## Sensor and pilot

The sensor takes temporal differences across the twelve retinal columns. A threshold on total brightness change and circular first-moment magnitude identifies transitions. The signed, normalized first moment estimates the flashing source direction while suppressing steady clutter. Both rising and falling transitions refresh the bearing, but only rising transitions enter the cadence reader. Its evidence multiplies the held bearing, which independently expires after 190 ms.

The pilot applies hunger-dependent pursuit with forward gain 0.96 and lateral gain 0.47. The lower lateral gain limits turning during held bearings. Horizontal velocity damping remains active regardless of hunger. Proportional height feedback targets 0.20 m.

## Runtime scaffolds and limitations

The supplied runner provides the retinal renderer, timing, hunger, height, heading-frame flow, motor board, rigid-body dynamics and capture evaluation. The sensor uses geometric readout without the optional frozen eye. Retinal bearing approximates heading-frame bearing during tilt. Large inter-frame motion or unusually weak flashes could impair transition detection. The interval classifier assumes sufficiently reliable rising edges.

## Development record

1. `node arena.cjs` with equal pursuit gains of 0.76. Fixed food and reject each passed 2/2. Oracle and visual each passed 2/2 food, 2/2 reject and 2/2 sated. Open passed 2/2 food and 2/2 sated but lost both rejections. Quiet missed both foods and passed both rejects and both sated cases. All 24 flights were safe.
2. `node arena.cjs` with forward gain 0.96 and lateral gain 0.47. All pass counts remained unchanged. Temporary pilot diagnostics recorded visual hunger ending at 1.480 and 1.718 s, compared with 1.470 and 1.709 s for oracle. Peak visual height errors through capture were 0.0003 and 0.0000 m at reported precision.
3. `node arena.cjs` with diagnostic logging removed and the cadence count capped at three. Fixed food and reject each passed 2/2. Visual and oracle each passed all six flights. Open lost both rejections and quiet missed both foods. All four modes reported 6/6 safe flights. Both matched rejections depended on the cadence gate.

The submitted modules are the third development version. Results cover the two supplied scenes, including one with a distractor. Hidden qualification remains unverified.

