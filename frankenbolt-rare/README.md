# Which surprise is worth remembering?

[Prediction](../log/2026-12-16/2017-can-forgetting-teach-a-one-visit-memory-what-to.md) · [Audit](audit.json) · [Swap and erase](controls.json) · [Training](result/training.json.gz) · [Sleep forks](result/forks.json.gz) · [Pool lead](../debt/pool/2026-12-16-consequences-of-blocked-recall-protect-rare.md)

**Exploratory lead.** Frankenbolt learned which kinds of contact became costly when recall was briefly blocked. He used that information on new contacts he experienced only once. The result depends on a family resemblance in touch. He had prior practice with that relationship.

## Try changing what survives sleep

Run `python -B -m pandora.rare_play`. Enter these lines in order.

~~~text
4115 both keep
4115 both swap
4115 both erase
4115 all keep
~~~

For this seed, the combined fork chose the lower-strain turn on 32/32 old and 32/32 recent probes. Swapping the two equally strong contacts' protection before sleep reduced both to 16. Removing the relevant fields after sleep also gave 16. Novel stayed at 16. Each line restores the same adult. Choose seeds 4101 through 4132. The 32 fluctuations per checkpoint are repeated measurements, not independent animals.

## What forgetting taught him

[Pandora](../pandora/rare.py) runs 32 seeded moving strips. The sequence is imposed so all four learners receive the same opportunities. A turn changes the force on the body. The next texture arrives independently of the turn. Body load and heat continue across surroundings. The original [sleep experiment](../frankenbolt-sleep/README.md) supplies the contact tissue, motor competition, heat cost, memory decay, replay and structural trimming.

Each 80-step stretch contains two common patterns encountered 23 times each, four practice patterns encountered eight times each, and two new patterns encountered once each. Common pushes are ±.025. Practice and rare pushes have magnitude .55. At an avoidable contact one turn relieves strain while the other increases it. At a matched unavoidable contact both turns deliver the same signed push. Neither the correct side nor the experimental group is sent to the learner. A continuous pressure component is similar within a family. The sign of this resemblance reverses across seeds. The other component distinguishes individual contacts. The old and recent one-off contacts occur at steps 68–69 and 148–149, counting from zero.

On familiar training contacts, the [live volume](../volumes/rare.py) randomly blocks recall about half the time, leaving the memory itself intact. Two local estimates track projected push times current strain with and without access. Their difference at a similar pressure sets protection on the chosen contact. The bounded learning rule and the sensory basis are designed in the [genome extension](../mendel/rare.py). The learner gets only the consequence of its actual movement. It never observes the alternative turn. The test contacts have no earlier visit from which to estimate their own cost. The score therefore transfers from related experience. All policies undergo the same masking protocol. No masks are applied during the sleep comparison.

The learned arm's mean extra outward push during blocked recall was .558 on avoidable practice contacts, .062 on unavoidable ones and .024 on common ones. The latter two estimates are imperfect. At the end of training, mean protection scores were .070 for rare avoidable, .011 for rare unavoidable and .027 for common contacts.

| Protection rule | Old correct / 32 | Recent correct / 32 | Novel correct / 32 | End upkeep | Training strain |
|---|---:|---:|---:|---:|---:|
| Previous prediction savings | 18 | 32 | 14 | 9.99 | 1.378 |
| Force magnitude | 32 | 32 | 14 | 13.16 | 1.478 |
| Reversed omission estimate | 17 | 32 | 14 | 6.97 | 1.267 |
| Learned omission estimate | 31 | 32 | 14 | 8.93 | 1.331 |

Magnitude protected both strong experiences equally. The learned rule came within one old choice at about 32% less end upkeep. Reversed credit gave the lowest training strain while losing older distinctions. The policies have unequal budgets. Immediate comfort alone would have selected a poor old memory.

## Five equal intervals

Each paid learner with learned protection is restored five times. Each interval lasts 32 ticks. Wake continues among recent common and practice contacts, with neither one-off contact repeated. Quiet arms receive no external experience. Pruning removes the bottom quarter of address rows by learned score and recalibrates the remaining receptors. Replay circulates one surviving address per tick against its slower trace. The combined arm prunes before replay. The first frozen test applies identical unit strain and motor fluctuations across contacts. It gives no feedback. Old, recent and novel columns count lower-strain turns on the avoidable contacts.

| Condition | Old / 32 | Recent / 32 | Novel / 32 | Upkeep | Later strain |
|---|---:|---:|---:|---:|---:|
| Wake | 30 | 32 | 16 | 8.22 | 1.554 |
| Passive rest | 30 | 32 | 16 | 7.33 | 1.512 |
| Replay | 30 | 32 | 16 | 7.08 | 1.499 |
| Prune and recalibrate | 29 | 32 | 16 | 6.28 | 1.447 |
| All three | 28 | 32 | 16 | 6.00 | 1.431 |

Later strain averages 32 further waking ticks, with the old and recent one-off patterns returning in the first eight. The combined arm made 61/64 correct first live turns against 62/64 after passive rest. Lower heat can help the body even when choice accuracy slips. The novel data are a check on guessing. The noise clock advances over the interval, so compare arms at the same age.

Each pruning arm actually lost 209 of 881 address rows. The combined condition kept 61/64 avoidable one-offs, 35/64 unavoidable one-offs and 219/256 common motor contacts. The old and recent layers each had 32 worlds. In the [paired intervention](controls.py) we exchanged only the protection of each rare pair before combined sleep, preserving the original memory contents and the set of protection values. This left 35/64 avoidable contacts and 61/64 unavoidable contacts. Correct old choices fell from 832 to 614 of 1,024 matched probes, recent from 1,024 to 842. Erasing surviving avoidable fields after ordinary combined sleep gave 513 and 497. Novel stayed at 515.

## Reproduce

~~~powershell
python -B -m pandora grow "Let's try it. Give Frankenbolt rare but consequential experiences alongside frequent but insignificant ones. Can he learn what to remember based on the consequences of forgetting? Then run the five-way sleep experiment again." --body Frankenbolt --test rare --out rare-fresh
python -B -m pandora verify frankenbolt-rare/result
python -B frankenbolt-rare/audit.py
python -B frankenbolt-rare/controls.py
~~~

The hive-disconnected full replay matched. All 128 midpoint restarts reproduced their tails and 160 forks restored the matched adult probes. The 32 learned adult checkpoints are in [result](result/). Single-density simulated body, supplied sleep schedule, externally driven contact order and no separate energy cost for replay. A useful next test would break the learned association between texture and avoidability.
