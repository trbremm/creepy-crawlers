# Who gets to grow next?

Two buds have the same energy and age. One was short of energy earlier. Exchange just that history and the other bud divides. Count elapsed time instead and the same bud wins both times. [Try the two-cell test](deficit.cjs) with `node democracy/deficit.cjs`. The first two rows are parent IDs. The third pair swaps only the incoming claims.

## What is inherited

Start with a [bud genome](../volumes/genome_buds.cjs). Add the following field to a copy to try the final experiment.

```js
g.council = {
  ...require('./democracy/revised.json').locus,
  fraction: 1/16, deficit: true
}
```

Use Node from the lab root. [The live example](deficit.cjs) does this on three archived bodies. The old genomes keep their original allocation. A seeded council can mutate through the existing `mutate` function. It never appears spontaneously in an unseeded run. The same recipe is expressed in every cell. Each newborn starts with its own empty memory.

| Input to the inherited bid | Instruction board | Growing swimmer |
|---|---|---|
| Drive | Assigned urgency | Existing scent-dependent claim |
| Social signal | Number of other boards sharing a missing part | Mean claim through incoming links |
| Memory | Unsuccessful rounds | Sum of the fraction missing from division energy after each upkeep payment, cleared at birth of an offspring. The clock control adds one per tick instead. |
| Price | Remaining bundle cost | Remaining energy to divide |
| Shortfall | Price above available credits, floored at zero | Price above this tick's whole supply, floored at zero |

The [reader](../volumes/claims.cjs) adds weighted drive, social signal and memory, then subtracts weighted price and shortfall. One switch squares drive. The five coefficients mutate by unit steps between zero and six. The fraction changes in steps of 1/64 within zero to one. The memory switch can flip when present. None of those values specifies a winning cell, a part name or the next grant.

The interpreter supplies sensing, arithmetic, tie breaking, conservation and the meaning of an award. Each living parent compares its own bid with the best bid from each child using the same operation as the roots. A dead parent splits the tree. The higher score wins, then the lower ID. This is equivalent to a flat maximum for fixed inputs. Messages are instantaneous and settlement still uses one shared bank. A local winner need not win globally.

On the boards, an unaffordable winner leaves funds in the bank. Every round votes again. Cancelling Curiosity after four credits released the next choice to Together. In swimmers the winner receives a fraction of the current flow and all cells split the rest proportionally. Cells store energy individually and pay upkeep even while saving. A birth can still fail for lack of space.

## What changed

**The five-credit puzzle.** The [first search](selection.cjs) found 485 of 16,807 linear recipes passing five small conflicts. The smallest passed four plus one on a name tie and [failed 14 of 16 splits](board_results.json). A [second search](revised.json) added two requirements, strict priority at every starting balance from one to five and eventual service against recurring cheap work. Of 33,614 candidates, 57 passed, all with squared drive. Selection minimizes the sum of coefficients and the square switch, then takes enumeration order. The [compiler replay](revised_results.json) completed 16/16 even with the urgent member renamed to lose ties. Without neighbors it completed 8/16. With equal drive, the expensive request finished in round nine against recurring Play. Removing memory left it waiting through round ten. Both the recurrence and the initial conflicts helped select the recipe. These are design checks.

**How much authority?** [Half the flow](swim.json) hurt feeding on two of three bodies. [Selection](selected.json) on 48 new worlds chose fractions 0, 1/64 and 1/16. On [128 fresh mirrored pairs](fraction_results.json), the selected bodies ate 262, 315 and 73 meals against 262, 322 and 59 originally. Time alone matched the 73. The reported pair wins and losses compare the full recipe to each row. Neither the ranking nor one favorable total establishes a general gain.

**What does memory contribute?** Fix the share at 1/16 for all three and give each 64 new worlds and their reflections, 80 ticks each. [Full results](deficit.json). Changes compare each intervention against deficit memory on the same worlds.

| Body | Meals with deficit / clock / original | Birth counts changed by clock | Birth counts changed by redirecting claims | Meals with redirected claims |
|---|---:|---:|---:|---:|
| 11 | 86 / 86 / 140 | 0 | 0 | 86 |
| 29 | 136 / 33 / 152 | 100 | 24 | 151 |
| 47 | 59 / 53 / 50 | 91 | 21 | 57 |

Family and flat choices agreed on all 29,395 occupied ticks in the three full runs. In the isolated two-cell fixture the share was one half and upkeep fixed at 0.07. In live bodies, redirecting claims rotates the received means one position among living cells before bidding. Some paths change, so the signals have causal influence. Body 29 did better with the wrong addresses. A neighbor wanting energy is weak evidence that giving it to me helps that neighbor.

The next distinguishing test is to fork at one contested birth. Hold the food field fixed and fund each rival in turn. Measure which existing neighbors receive a useful signal from the extra child and whether the swimmer eats. That would give the social input a consequence to predict.

## Replay

Run `python -B -m democracy.verify` with Python 3.10+ and Node 22. It compares all six saved results in memory, including the two searches and 768 archived swimmer run summaries. The live meter checks energy conservation. The isolated history test, compiler replays and closed-loop swimmers answer different questions.

[Initial prediction](../log/2026-12-14/1147-democracy-inherited-bids-and-delayed-development.md) · [Tie and impossibility argument](../log/2026-12-14/1149-democracy-when-the-cheapest-allele-depends-on-a.md) · [Transfer](../log/2026-12-14/1150-democracy-from-delayed-replies-to-living-buds.md) · [Age control](../log/2026-12-14/1152-democracy-how-much-of-the-purse-and-whose-need.md)
