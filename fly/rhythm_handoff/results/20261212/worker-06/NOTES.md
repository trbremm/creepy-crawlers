# Rhythm fly

## Reusable part

`cadence.cjs` implements a deterministic temporal classifier with private state. Its only inputs are rising edges and elapsed time. It uses no trained weights.

The reader classifies measured intervals of 43–89 ms as short and 107–165 ms as long, allowing timing margin around the published ranges. It counts consecutive intervals whose classes alternate. Three alternating intervals are required to emit evidence of 1. A repeated class restarts the count, an invalid interval clears it, and silence beyond 190 ms clears the evidence.

The food sequence contains alternating triples in either phase. Every triple in the repeating short–short–long–long sequence contains a repeated class. Thus the grouped sequence cannot pass with correctly observed edges. The first shared interval also cannot activate the reader.

## Sensor and pilot

The sensor detects transitions from changes in summed retinal brightness. A circular moment of the transition isolates the flashing source from steady clutter. It estimates the source amplitude and initializes an optional steady-light component from the residual. Four bounded Gauss–Newton refinements per tick track angular position and width using the supplied Gaussian retinal geometry. Rising edges feed the supplied cadence port, whose evidence multiplies the resulting unit bearing.

The pilot enables pursuit only with hunger and a nonzero cue. Otherwise it applies horizontal flow feedback. Proportional height feedback operates throughout the flight.

## Runtime scaffolds and limitations

The implementation relies on the supplied retinal renderer, decision clock, hunger signal, height and flow observations, motor board and flight dynamics. It uses geometric readout without the optional shelf eye. Its brightness decomposition assumes the published pulse brightness ratio, dark level and steady distractor model. The retinal bearing approximates the heading bearing during tilt. Large frame differences, overlapping sources or missed transitions could degrade tracking.

## Development record

One of three permitted development invocations was used. The submitted modules are unchanged from that invocation.

Run 1 used `node arena.cjs` and exited successfully.

| Mode | Food | Reject | Sated | Safe |
| --- | --- | --- | --- | --- |
| Oracle | 2/2 | 2/2 | 2/2 | 6/6 |
| Visual | 2/2 | 2/2 | 2/2 | 6/6 |
| Open | 2/2 | 0/2 | 2/2 | 6/6 |
| Quiet | 0/2 | 2/2 | 2/2 | 6/6 |

Fixed streams passed 2/2 food and 2/2 reject cases. Forcing the cadence port open lost both matched rejections. Both public visual food flights captured, including the cluttered scene. All six visual flights remained within the flight envelope. These observations cover the two supplied development scenes only. Hidden qualification remains unverified.

