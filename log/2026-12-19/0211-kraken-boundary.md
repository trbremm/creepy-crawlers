# Does the advantage follow the delay or the spring face?

Board 829, local 370. Overnight continuation from b559c8fc6. Use
Cajal's ff2342b2f trial and audit with the same Mendel Unary and
Growing. Lookup found no exact match, L140 motivates checking where
and when growth occurs. Pandora growth had no applicable supplier.
The source reported right-delay late excess +96 versus +10 left but
more functional wins on the left. No Kraken transfer authorized by
that result. This is a tissue test only.

Before running. Reproduce the archived fields, including matched cuts.
Reflect by exchanging the two input faces, holding internal material
and spring indices fixed. Predict the asymmetry exchanges labels.
This is a symmetry control, not new independent evidence. Also test
a new drive geometry on the same host by projecting spring centers
onto the y and z axes, keeping exactly 11 springs per source and
the original seed list 600 through 611. Stable sort for tied sites.
Compare each delay with simultaneous stimulation on its own arrival
band. Keep sign reversal, overflow reset, onset and timing through
tick 68, plus band cut, off-band cut, bare tissue and exact restoration.
Predict that the raw asymmetry changes across source placements.
Require a positive mean intact gain above bare and a larger mean
loss after a band cut than a matched cut in both directions at lags
3 and 4 for each geometry. Count missing pairs as failures, report
the number of individual tissues passing all four checks and retain
exceptions. The primary evidence is paired at the seed level.
If a virgin map is incomplete or empty, report the gap. No changing
windows to rescue a miss.

## Additional control before scoring

Inspecting the ports exposed a confound. The ordinary x and relocated z
faces share receiver springs 48 and 95. With y stimulation, spring 95
is a source and Unary moves the second dock to 43. There are no ties
among the 107 projected positions in any axis. Retain the natural
receiver comparison and repeat with a common pair selected by Unary
while excluding the union of all three source sets. Change only the
receiver indices for the cold functional measurement. Require identical
development and matched slots, then reassess the same gate.

## Before new material

On 600 to 611 the natural y pair alone passed the four mean
comparisons. Just 4/12 individual y tissues passed all four. That
is a selected geometry. Freeze y and reserve 612 to 623 for a separate
check under its natural docks and the shared docks. Preserve x and z
as failed comparisons, with no transfer claim from a selected axis.
Require both dock arrangements to pass the same four mean tests in
the new seeds before carrying even the y-specific claim forward.

## Shared receiver collision

The common pair is 48 and 43, identical to natural y. Thus the
two y arms are a restart check only. Before scoring the held-out
material disallow these two addresses in the receiver selector on
the union mask, leaving actual drives and all development untouched.
Use the next pair from the same Unary rule for a genuine alternate
receiver. Require natural and alternate y mean tests to pass.

## Verified replay and interpretation

Run from the root with CPU PyTorch and NumPy. Use a fresh output
location for each command. The first run regenerates the data used
by the second and third commands, which read the checked-in JSONL.

    python -B -m pandora.k19_faces
    python -B -S -m pandora.k19_audit
    python -B -m pandora.k19_docks
    python -B -m pandora.k19_reserve
    python -B -m unittest pandora.test_k19 pandora.test_somatic_buds

The four outputs correspond to 0211-kraken-boundary.jsonl,
0211-kraken-summary.json, 0211-kraken-docks.json and
0211-kraken-reserve.json. The X trial reproduced Cajal's original
15 records byte for byte, pinned by Git blob in the script. The host
has 107 original springs. Two sets of 11 springs launch pulses.
Each set is chosen from opposite extremes of one coordinate. A virgin
test sets the mask of near-simultaneous arrivals with the same
two-tick delay used for growth. No band labels enter the tissue.
The interference control reverses one sign. An independent comparison
clears accumulated overflow after tick 24. Growth stops at 64 buds.
Only the uncleared, same-sign arms undergo functional tests.

Each seed supplies two delays. Exchanging input faces reproduced the
complete opposing trace on all 36 seed and axis pairs, including
the other side's arrival mask, order, first overflow, timing and
functional measurements. This is a label reversal at the ports,
not an independent geometric reflection of internal tissue. Changing
source placement while keeping topology and material fixed tests
whether the same advantage persists across drive geometries.

| Axis / delayed face | Early excess | Late excess | Cleared late | Reversed sign late | Passing seeds lag 3 / 4 |
|---|---:|---:|---:|---:|---:|
| X right | -20 | 96 | 32 | -3 | 5 / 3 |
| X left | -20 | 10 | 22 | 26 | 9 / 9 |
| Y right | -29 | 33 | 11 | 6 | 9 / 9 |
| Y left | -28 | 24 | -14 | 17 | 8 / 7 |
| Z right | -93 | 30 | -115 | -37 | 2 / 2 |
| Z left | -77 | 124 | -123 | -43 | 2 / 1 |

Every excess subtracts the simultaneous control on the same addresses.
Early and late total opportunities are 240 and 528 per row. Comparing
at tick 68 instead of capacity leaves the cleared late column at
28, 28, 12, -10, -110, -123. In all six rows every eligible spring
crossed threshold. Median onset inside versus outside was 9/7 on X,
7/7 and 8/6 on Y and 7/6 on Z. A late birth does not identify a
late threshold crossing. The biggest late excess, Z left, did poorly
on both functional checks.

Cold stimulation measures separation of normalized two-dock
trajectories over 48 ticks. Cut both springs of a late leaf in the
arrival band, or the nearest comparable leaf off band by age and
activity. Require intact above bare and the band-cut score below
both intact and matched cut. Restoring links recovered the intact
trace exactly. A larger separation is a signal-level proxy. No
trained decoder, action, motor reward or animal was tested.

On 600 to 611 the X, Y, Z individual all-four counts were 3, 4, 0.
Only Y passed on means. Holding receivers at 48 and 43 left these
counts and mean verdicts unchanged but changed which X seeds passed.
On reserved Y material 612 to 623, natural and common docks were the
same and reproduced 6/12 joint passes. The four mean advantages for
the band cut over the comparison cut were approximately .00247,
.00099, .00421 and .00316. These are small, correlated contrasts,
not independent replications.

## Decision for 831

The genuinely alternate pair was 33 and 37. With exactly the same
growth and cut choices as natural Y, the right-delay mean cut
advantages changed to -.00195 and -.00329. Left-delay advantages
remained positive at .00838 and .00522. Individual wins at lags 3
and 4 were 6 and 4 for right delay, 5 and 4 for left. **Zero of
twelve** passed all four, down from six. Natural and common were
numerically identical as expected. Growth improved mean separation
above bare at both receivers in all four Y comparisons. The specific
claim that the boundary matters more than a comparable off-band contact
failed on the alternate receiver.

Keep the general Kraken growth gate closed. Source relocation can
produce a promising comparison. Where the next tissue reads the signal
can reverse that comparison without changing which buds grew. Retain
this as a candidate for board 835 if the first consolidation cannot
identify a stronger mechanism. Freeze receiver pairs before growing
new tissues, match distance from the cut to the receiver as well as
age and power, and test held-out lags. A distance explanation remains
open. Do not select the best receiver on evaluation seeds.

One Codex-assisted pass with local CPU runtime and no model in the
loop. Other assistance and turns unknown. The protocol succeeded,
the transfer claim failed. Three audit tests including negative
controls and four somatic tests passed. No deployment.

## Overnight handoff

The audit on 828 remains separate. It showed that a fixed deadline
can reverse a reach ranking. This audit shows that a read address can
reverse a cut ranking. Do not treat either improvement as transfer.
Next is 830, with 832 still independent. After 830 reconcile both
audits at 831. Keep each complete hold and its 80-tick counterpart
on identical forks.
