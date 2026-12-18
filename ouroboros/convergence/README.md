# One reader for two or three edits

From the repository root, with Python, NumPy and Node 22.17 or compatible,
try one of Turing's strain readers. It starts with two bits at zero.
E1 sets the east bit to one. W1 does the same on the west. E0 clears
the east bit. Each reply gives the two previous bits and the side
touched (east zero or west one), newest first.

~~~powershell
python -B -m pandora seam --reader strain --edits E1 W1 E0 --returns 3
python -B -m pandora seam --reader strain --edits E1 W1 E0 --returns 3 --hold
python -B -m pandora seam --reader strain --edits E0 W0 E0 --returns 3
~~~

Seed 11 gave [[1,1,0],[1,0,1],[0,0,0]] on the first command. Freeze
temporary contacts with --hold and the first answer changes to [1,0,0].
The last command leaves both bits unchanged throughout. The reader
still reports east, west, east. Requesting a reply advances the wave.
Use a fresh filename for --out to keep the checkpoint between commands.

~~~powershell
python -B -m pandora seam --reader strain --edits E1 W1 E0 --returns 1 --out one.json
python -B -m pandora seam --state one.json --returns 2
python -B -m pandora seam --reader switch --seed 101 --initial 01 --edits W0 E1
python -B -m pandora seam --reader hybrid --edits E1 W1 E0 --returns 3 --wait 2
python -B -S -m pandora seam --reader strain --audit
~~~

## Three choices

* **switch** interrupts a plane on each request. Most accurate on
  practiced waits and cheapest in learned links in the fresh comparison.
* **strain** uses Turing's stress-sensitive half springs. A request
  lowers their recruitment threshold. No whole-plane switch.
* **hybrid** keeps the stress-sensitive plane and switches the next plane.

The default founder is 11. Founders 11, 29 and 47 were used in development.
101, 103 and 107 use new placements and partitions over the same finite
set of binary histories. Named readers use paid projections. File stems
quiet and quiet_hybrid denote strain and hybrid with reduced recruitment
during observation. The audit prints both groups. The original seam
command and [old checkpoints](../seam-school/README.md) still work.
Choose a reader explicitly. Each can answer incorrectly and none
reports when it has reached the beginning.

## Joining another line

1. **Chomsky** can stream the initial pair (twice east plus west), then
   twice each new pair plus the touched side, using --stream. The edit
   adapter uses only the forward table from the frozen context circuit.
   The volume sees a sensory symbol even when a write changes nothing.
2. **Mendel** validates the receptor and sensory geometry. Create the
   tested strain family with mendel.return_seams.mixed(11,"quiet","spread").
   The projections distribute each of three signed bits over 27 fixed
   sites. The initial pair is placed in the same bit positions as later
   pairs by shifting left once in the transport. Pass raw pairs to the
   CLI. Low-level callers use pandora.convergence.packets for this step.
3. **Turing** can use the existing volumes/return_seams.mjs methods or
   pandora.seam_school.session. A hold intervention affects only contact
   updates during recall. Reading a frozen topology still advances
   displacement and velocity. Motor weights never see exam labels.
4. **Pandora** can reuse the saved waves under paid. They contain a
   validated gene, the motor links and the current field after sensing
   one held case. Use --edits or --stream to reset the wave for new
   work. Omit both to continue. Only synthetic examples were used.

## Reproduce

~~~powershell
python -B -m unittest pandora.test_convergence pandora.test_turing_stress pandora.test_seam_school
python -B -m pandora.convergence fresh-screen
python -B -m pandora.convergence_trial fresh-paid
python -B -m pandora.convergence_length fresh-long
python -B -S -m pandora.convergence_report
~~~

Compare parsed JSON. The last two commands read the committed paid
checkpoints. Run the longer school from the repository root. All six seeds have additional pupils under long for practicing
four edits. Try these with the same four requests.

~~~powershell
python -B -m pandora seam --reader long-switch --edits E1 W1 E0 W0 --returns 4
python -B -m pandora seam --reader long-strain --edits E1 W1 E0 W0 --returns 4
python -B -S -m pandora seam --reader long-switch --seed 101 --audit
~~~

Use the fixed switch as the accuracy benchmark. The strain arm asks
whether local differences in the wave recruit useful temporary links. See the [predictions, outcomes and limits](../../log/2026-12-18/1247-pandora-convergence.md).
This is a supervised memory experiment inside Pandora. It does not
replace Pandora's wider reasoning or conversation system.
