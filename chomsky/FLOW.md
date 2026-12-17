# Which reader should hear the question?

Ask the address reader first. If it says zero, ask left. If it says one, ask right. Flip only the address, then try asking everyone at once.

~~~powershell
python -m chomsky.flow --bits 001
python -m chomsky.flow --bits 101
python -m chomsky.flow --bits 101 --width 3
python -m chomsky.flow "(mendel.valid & cajal.ready) | override" --bits 110
~~~

Bits follow the sorted names printed in the report. Each tree node lists a name and its zero and one branches. A number is a final answer. The CLI simulates requests locally. No hive calls are made. The compiler uses Chomsky's formal parser and typed intermediate language. The routing rule is handwritten. No learned parser, volume or new training is credited here.

## Two meanings of zeta

[Chorus](../chorus-zeta/README.md) measured closed walks. A finite question tree has no loops. In parent-first order its adjacency matrix is strictly upper triangular, so det(I − zA) is always one, even when removing a branch would change the answer. Measure the effect of an input on the output directly.

The [Chorus harmonic experiments](../chorus-criticality/README.md) included Walsh parity. Here each harmonic represents a set of replies whose parity might matter. On the full binary truth table, take the unnormalized Walsh transform of +1 for false and −1 for true. Square its coefficients. The **subset zeta transform** adds up this power for every subset of available readers. This is a different operation from the loop determinant.

For a set S, power(S) counts the energy of terms contained in S. Subtract power(all except i) from total power and divide by total power. This gives the fraction of assignments where flipping i changes the answer. Each term containing i changes sign on a flip and the other terms cancel in the difference. Direct flip counting matched the rankings. No speed advantage is claimed.

The address has zero standalone coefficient. All three inputs have influence ½. Break ties by conditioning on each possible reply and counting the remaining influential readers on both sides. Reading the address leaves one relevant reader either way. Reading a report leaves two. Repeat after each reply. Stop only when every remaining assignment agrees. This keeps parity questions alive even when all individual correlations vanish.

## What moved through the hive

The [earlier dialogue](../agent_shelf/information/dialogue.py) already asks the right two questions. We supplied its intended selection function and independently compiled it. The [replay](flow_replay.py) uses the same archived reader outputs for every strategy. Correctness is against the underlying bits. Rounds count sequential request batches assuming parallel replies arrive together.

| Strategy | Requests | Rounds | Correct out of 768 |
|---|---:|---:|---:|
| Ask everyone | 2304 | 768 | 588 |
| Rank individual harmonics, recheck after each answer | 1848 | 1848 | 588 |
| Archived best dialogue | 1536 | 1536 | 588 |
| Interactions with one-step tie break | 1536 | 1536 | 588 |
| Invert the address alone | 1536 | 1536 | 406 |

The compiler sent 768 address questions, 456 left and 312 right. Inversion changed 288 decisions. Reducing traffic left all 180 original errors in place. The archive was read in full to obtain counterfactual replies. Counts describe simulated demand, not measured inference savings.

## Wider branches

In a synthetic test with eight reports and three address bits, all 2,048 assignments gave the same answer across schedules. Asking one at a time took four rounds. With width three, the scheduler grouped the three shared address requests and then requested one report. Broadcasting to eleven readers took one round. The width is a ceiling on speculative requests. With other expressions it can spend requests on unused branches.

A plain influence ranking took 2.5 reads under four of six renamings of the small selector. The tie break brought all six to two. After this adjustment the compiler matched minimum mean reads on all 256 three-input Boolean functions. The first four-input miss in ascending truth-table order was mask 322 (true at indices 1, 6, 8 with a as low bit). It starts with a and costs 3.125 reads versus 2.875 starting with b. Both trees are in [the results](flow.json).

Use this only for pure, stable, equally priced Boolean reports within a single snapshot. The table grows exponentially and the CLI caps inputs at twelve. A new revision needs a fresh snapshot. A request that changes another reader's state invalidates the replay assumption. A next test could shadow a real hive exchange, record revision IDs, and check whether omitted questions change later replies before enabling any routing.

~~~powershell
python -B -m chomsky.flow_replay
python -B -m unittest chomsky.test_flow
~~~
