# What good is a harmless memory?

[Prediction](../log/2026-12-16/1934-can-an-unvalued-sensation-become-useful-in-a.md) · [Results](result/results.json) · [160 paths](result/lives.json.gz) · [Independent accounting](audit.json) · [First-turn forks](forks.json) · [Later lives](carry.json) · [Reversed loads](revalue.json) · [Pool lead](../debt/pool/2026-12-16-remembering-harmless-pushes-can-alter-the-first.md)

**Exploratory lead.** Something felt while there was no strain could later influence a choice. On the first strained turn, retaining those memories reduced strain in four worlds, made it worse in one and left the turn unchanged in 27. The time of first strain ranged from step 7 to 127, counting from zero.

## Play the two gambles

Run `python -B -m pandora.incidental_play`. Try these lines.

~~~text
4122 keep
4122 skip
4122 place
4111 keep
4111 skip
4102 keep
4102 skip
~~~

Each line replays one life up to the first strain and follows the next twelve steps. Keep all writes, skip all initially harmless writes, skip only harmless writes at that place, or enter a single earlier step number. The push that crossed the threshold remains in every comparison. The first seven moves in 4122 took the animal back and forth. At site one, turns on steps 1, 3 and 5 were all left. With that history, the first strained move went right and cleared the load above the buffer. With those writes omitted, the left turn produced .414 units of strain.

In 4111 the same gamble raised strain from .372 to .583. Both learners knew only one exit at the place. The untried exit in 4122 carried little predicted cost. This is a reason to be cautious about calling a lucky escape foresight. In 4122 a completely strain-blind twin also happened to turn right on the first noise draw.

## Which relationships mattered?

Each row summarizes the same 32 worlds and starting random states. Strain is the distance beyond the buffer, lower is better. The first column is measured immediately after the first move made under strain. The second includes every step of every life.

| Learning condition | First move | Life mean |
|---|---:|---:|
| Remember all contacts | .231 | .440 |
| Write only if strain is present before or after a move | .264 | .588 |
| Do not sense place | .274 | 1.537 |
| Share one memory key across motors | .254 | 1.054 |
| Disconnect strain from choice | .254 | 1.000 |

The strain-only control continues to omit harmless writes throughout life. To isolate just the early period, [another replay](carry.py) omits only contacts before the threshold-crossing move and then enables identical learning. Mean lifetime strain was .546 without those writes. Early learning helped in 15 worlds, tied in eight and hurt in nine. In 4102 it improved the first result from .329 to .195 yet increased lifetime strain from .617 to 2.052. Later outcomes reflect everything that changed along each path.

In [32 matched noise draws per world](forks.py), first-turn strain averaged .185 with all memory and .242 without early writes. Omitting prior writes at the current place raised it to .231. Omitting the others left .185. These are repeated probes on the same histories. A [follow-up](revalue.py) reversed the load in place, keeping memory and fluctuations fixed. The first choice switched in 16 of 32 worlds. In 4122, all 32 probes went right with the lived load and left with the opposite load. The same trace can influence opposite movements.

## The physical relationships we supplied

[The return study](../frankenbolt-return/README.md) changed the meaning of two booths on a schedule. Here there is no scheduled change, decision prompt to retrieve, or target destination. Each of 32 seeded rings has eight sites with independent fixed two-channel textures. Moving one step left or right changes the next texture and delivers a push of length .42 in a direction fixed for that outgoing edge. The load vector keeps 97% of its previous value and adds the new push. A circular buffer absorbs the first 2.4 units of its length. Only the excess reaches the strain receptors. Position, load, contacts and motor noise continue for 160 steps from birth.

[The live port](../volumes/incidental.py) uses the Mendel-validated Horizon board, [oriented contact memory](../volumes/oriented.py) and [two motor sheets](../volumes/foresight.py). A chosen movement leaves a trace of the measured push at the texture and motor contact. The predicted change from a resting sensor is the negative of that push. Each site multiplies its local forecast by projected strain. The two sheets compete over six rounds on the existing 48-site 3D geometry. With zero strain, memory cannot tilt that competition. No direction is chosen by the world or evaluator. No glands, phase windows, external reward or dedicated reinforcement channels enter this port.

[Pandora](../pandora/incidental.py) supplies the body and terrain. The same axes that carry touch also carry bodily strain. We chose the buffer, relief coupling, memory rule and possible actions. We knew that pushes could eventually matter. We did not designate which contact would matter, when it would matter or which way the animal should go. Writing during neutrality is automatic. This tests incidental learning, not an organism learning for itself to value the act of remembering.

## Reproduce

~~~powershell
python -B -m pandora grow "Yes, do it" --body Frankenbolt --test incidental --out incidental-fresh
python -B -m pandora verify frankenbolt-incidental/result
python -B frankenbolt-incidental/audit.py
python -B frankenbolt-incidental/forks.py
~~~

All 160 midpoint restarts and the full disconnected replay matched. The inspection scripts reproduce the individual examples on the recorded board.
