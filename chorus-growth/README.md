# A volume that grows its own links by listening to itself

[Round 3: zeta and factorability](../chorus-zeta/README.md) · [Local instruments](../volumes/chorus_loops.py) · [Genome](../mendel/chorus_grow.py) · [Growth](../volumes/chorus_grow.py) · [Route](../pandora/chorus_grow.py) · [Log](../log/2026-12-17/0011-a-point-can-feel-its-own-loops-only-when-the.md)

Owner, 2026-12-17 00:10 and 00:15 Amsterdam: *I want this to guide self growth ultimately* — then: do it right after, autonomously.

## The rule

Every point starts with 6 of its 12 candidate links. In an episode the world is quiet and every point babbles with its own independent noise. Each point measures how much of its own state comes back to it 2 to 6 ticks later: its echo, which is the weight of its own closed walks of that length. Then, locally:

- echo too weak (below 0.35): open one more of its own candidate links
- echo too loud (above 0.75): close its weakest open link

Nothing outside the volume chooses. The babble, the measurement and the move are the point's own; the genome supplies only the band and how long to babble. Readers score afterwards and never act. The echo is readable at all only because the volume babbles: under a shared input a point's own return is drowned by the world (0.28 against 0.72 at lag 2, 3 seeds; see the log).

## Arms (3 seeds, 20 episodes, scored with a fresh-stream reader out of 40)

`random` makes the same number of moves per episode as the rule asks for, on randomly chosen points. It separates *how many* links the volume opens from *which points* open them.

| Arm | links | score | quiet, settled | loud, settled | links per point |
|---|---:|---:|---:|---:|---:|
| echo (the rule) | 5,765 ± 376 | 16.11 ± 0.30 | 21.35 | 12.27 | 9.6, spread 3.4 |
| random, same counts | 6,092 ± 699 | 16.06 ± 0.42 | 20.82 | 12.48 | 10.2, spread 2.3 |
| no growth (6 links) | 3,600 | 12.66 ± 1.03 | 15.38 | 10.84 | 6.0 |
| every link open (12) | 7,200 | 14.81 ± 0.48 | 18.48 | 12.43 | 12.0 |

**Growing by its own echo works, and it stops by itself.** From 3,600 links the volume settles near 5,800 and then holds: in the last episodes it opens about 15 links and closes about 15. It is not a target anybody set; it is where the echo band balances. The grown volume beats both the sparse start it came from (+3.5) and the fully connected ceiling (+1.3), with a fifth fewer links than the ceiling.

**But which points grow does not matter.** The matched random control scores the same (16.06 against 16.11, inside one seed's spread), although the rule does shape the volume differently: its points end up far more unequal (spread 3.4 links per point against 2.3, from 1 to 12). On this task the useful thing the rule supplies is the *number*, a self-limiting amount of connection, not the choice of where.

So the honest version of the claim: a volume can decide for itself how much to connect, from a signal it can measure locally, and that beats both too little and all of it. It cannot yet tell *which* of its points deserve the links, at least not for a task where every point hears the same world.

## What to try next

- Give the halves different work (the two-stream world of round 3). If points need to specialise, the choice may start to matter while the count alone cannot.
- Let the band itself be inherited and vary: the stopping point is the interesting number, and it is currently a constant in the genome.
- The echo falls with lag; check whether the lag where it dies matches the ~9-bit memory horizon from round 2.

## Replay

```
python -m pandora grow "I want this to guide self growth ultimately" --body Frankenbolt --test chorus_grow --out my-growth
python -m pandora verify chorus-growth
```
