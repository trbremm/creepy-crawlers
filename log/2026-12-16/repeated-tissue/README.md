# The pulse that lingered longest halfway down the chain

[Prediction](prediction.md) · [256 pieces](sample-256.json) · [Growth and pulse checks](summary.json) · [400 ticks](tails-256.json)

The local hive saw just the eight masked pieces and the requested length. Greedy decoding, empty system prompt, repeats allowed. Reused the earlier 32. Fresh 64, 128 and 256 replies all gave GHCFABDE then FABCDEGH to the end. The first 256 call timed out at 180 seconds. The retry allowed 480 seconds. These are related deterministic observations.

[Mendel](../../../mendel/octets.py) reads fixed groups of eight. Each complete set grows one independent Frankenbolt spring cloud. Incomplete groups stay silent, and an entirely incomplete genome is refused. This experimental dialect leaves the existing reader unchanged. [The runtime](../../../volumes/octets.py) passes the previous output to the next travel port with a one-tick delay. The experiment supplies the grouping and joins. No physical commands or extra sensory inputs. Every hive block grew. Among 100 whole-strand shuffles per length with the same pieces, no shuffle grew more than one volume. Shuffling within complete groups leaves identical founder tissue. A chain of plain founder copies matched every output exactly.

A six-tick input of (0.6, 0) enters the first volume and then stops. Each tick lasts 20 ms. Measure Euclidean output difference from a matched silent run. First arrival exceeds 0.000001, counting from tick 1. Late readings are 200 ticks after each arrival. The single founder is a reference.

| Pieces | Volumes | First tick | Peak tick | Peak | Late | Late, fixed geometry |
|---|---|---|---|---|---|---|
| 8 | 1 | 2 | 7 | .624 | .00031 | .00026 |
| 32 | 4 | 8 | 13 | .681 | .00190 | .00166 |
| 64 | 8 | 16 | 21 | .725 | .00731 | .00643 |
| 128 | 16 | 32 | 37 | .757 | .06649 | .05835 |
| 256 | 32 | 64 | 69 | .927 | .01252 | .01233 |

The strongest peak was at 32 volumes. The largest late difference among measured lengths was at 16. It persisted with transmitter release disabled and field weights held at their original values. Recurrent field dynamics suffice for a tail here. No resting lengths changed in the pulse test. An independent unit test applied a local modulator dose and verified retained spring change, downstream influence and restart. Neither assay measures learned behavior.

Each midpoint cut eliminated the pulse difference compared with a similarly cut silent chain. Intact silence has a small resting output, so comparing cut to intact would confound the measurement. JSON restart restored the full trace from the checkpoint onward for every length. The main assay blocked process launches, network connections and hive imports with zero attempts.

## Replay from the repository root

    python -m unittest pandora.test_octets pandora.test_hive
    python -m pandora.repeated_tissue
    python -m pandora.repeated_tail

The replays use saved validated pieces and run offline. The separate sampling command python -m pandora.repeated_sample only requests missing samples. For another comparison, vary the six-tick pulse in both assays and check which length has the largest late difference.
