# Symbiont · which pocket?

A frozen two-input reader can teach a companion a convention and later benefit from it. Two demonstrations select a prewritten read operation. Two more yes/no observations fit a socket. A simple lookup with the same observations does just as well. This is a finite computational world. No language model learned these conventions.

[Original brief](BRIEF.md) · [prediction and say-back](../log/2026-12-14/0927-symbiont-and-the-delayed-address.md) · [results and clause addresses](../log/2026-12-14/0935-symbiont-learns-the-address-and-silences-the.md) · [prior experiments and four proposed exchanges](LINEAGE.md) · [next card](../log/2026-12-14/0936-next-symbiont-probe-after-a-missed-beat.md)

## Replay

From the repository root with Python 3.11+ (checked on 3.13), run

```sh
python -m symbiont.study
python -m symbiont.check
python genome/check.py
python docs/tools/site.py check
```

The first regenerates [evidence](evidence.json) and the [browser schedules](../docs/symbiont/frozen.js). The second independently checks the truth table, changes the teacher, flips every gene and reconstructs [ancestry](ancestry.json) across processes. Optional UI check uses Playwright for Python and installed Chrome via `python symbiont/check_page.py`. No model weights, RNG, network or accelerator required by the experiment. Card tools copied unchanged from 37ecc159de1f09269787c12b98d2db52f89e2939, absent on base eb82715ee55456aac403ef6d456f04bef0b570d5.

Open [the observatory](../docs/symbiont/index.html) directly. Set beetle B, keep socket A, predict and run. Fit and run again. On 11 the injury disappears. With a remembered bit and a stale copy, switch from replying on request to always replying. The history lasts for this page session. The repair button loads the fitted socket and restores the channel. It leaves the stale input setting alone. The three blank ticks in the page correspond to the short gap. Browser logic independently executes the same binary schedules. It never calls a model.

## Keep one

Use a fresh private directory outside the repository. Each line launches a new process.

```sh
python -m symbiont.individual ../pocket new
python -m symbiont.individual ../pocket connect A
python -m symbiont.individual ../pocket write 1 0
python -m symbiont.individual ../pocket read 0 0
python -m symbiont.individual ../pocket forget
python -m symbiont.individual ../pocket disconnect
python -m symbiont.individual ../pocket export
python -m symbiont.individual ../pocket connect B
python -m symbiont.individual ../pocket inspect
python -m symbiont.individual ../pocket restore 1
```

Read arguments are target and private inversion. Write replaces the two synthetic bits. Inspect memory.json directly. Forget deletes it. A transition also clears it, including reconnection and recovery. Restoring a generation appends a child pointing to its zero-based parent. Compare gene objects in identity.json. Export prints only the portable anatomy. Delete the individual's directory to erase its synthetic history. Single trusted local writer, ordinary files, no secrets. A saved input is replayed through a fresh schedule after restart. No claim of preserving a running process.

## Responsibility map and replacement ports

| Boundary | Executable responsibility and condition for replacement |
| --- | --- |
| World → host | The harness chooses a pair, target, private bit and delay. A stateless host forgets by construction. Its immediate show port can read either cell. Later it translates the target, decodes a reply and applies private XOR. It receives no tape in the delayed decision. Replace with an independently defined consumer that passes immediate reads before measuring retention. |
| Host → development | A canonical demonstration port exposes 01 twice. Python enumerates four phenotypes. The compiler builds each and an external exact scorer selects one. Host feedback on raw 0 with trial reply 0 filters four offered sockets down to two then one. Search order, probes, hypothesis set and scoring are scaffolds. Retire when a generated strategy chooses its own discriminating observations on unseen host families under matched calls. |
| Genome → circuit | Five trial words in [the registry](../genome/words.json). Organ retention and reader, socket request_flip and reply_flip, coupling assist share one Gene. [Builder](core.py) uses volumes.genome.node/link and volumes.engine.Compiler/Runner. Only feedback select, nonzero and constants are needed. Changing membership by field is a design convention. No evidence that separate genome languages are necessary. Anatomy has two logical state bits. The schedule allocates 13 slots at depth two, eight operations per tick including diagnostic outputs. |
| Circuit → host | Write two bits once, 0–32 blank ticks, then one request bit and one explicit need flag, at most one reply bit plus presence. The harness supplies timing and may inject stale data. Gate choices are fixed. Replace availability with a learned intervention decision only after matching rescues without increasing harm under hidden staleness. The channel cannot see the private challenge. Diagnostic ports go only to observers. |
| Storage and authority | Only A–D in the local CLI. Connect chooses this fixed contract. Unknown hosts or invalid genes are rejected. No credential, arbitrary executable, tool, provider or actuator port. Missing or invalid episode data falls back to the unaided choice. Corrupt identity stops loading. With no connection, Host.decide remains callable. Python owns persistence, reset and recovery. The genome never reads files. |
| Evaluation | Separate target indexing and inequality score each decision. Extra checks in check.py fit an independent lookup from the acceptance bits. Summary is OR, unrelated reply is constant one, late means absent at deadline. Repetition reopens both cells, an informational upper control. Patch uses the learned mapping only on raw 0. Untranslated retrieval returns the raw-indexed bit. Equal lookup has the same two calibration bits and enough stored inputs, with cheaper computation. No time or energy advantage claimed. |
| Archive | [Recorded GPT-2 streams](../docs/graft/recorded.json), no third-word trials. An external scorer compares all three generated cycles exactly. It stores one binary choice per period from zip/bang, prefers bare on a tie, pairs adjacent periods with zero padding and supplies the bank and low address bit. The detached indexed reader retrieves that choice. Prior graft code supplied attention intervention, GPT-2 supplied tokens. Direct policy indexing is identical. Whole-stream arm selection cannot show what switching halfway would do. |
| Web | Shared Pyro drawing kit, site shell, pinning and generated schedules. The local browser executes only select and nonzero. Browser state and CLI identity are separate. |

## What survives

On B with 10 and raw 1 the target is left. A's socket reads right and sends 0. B's socket reads left and sends 1. Flip the private challenge and the correct final answer changes while the wire stays fixed. Flip the unselected cell and the answer stays fixed. For an equal pair even the wrong address succeeds. Testing only opposite-valued pairs also hides a simultaneous address and payload error.

Costs are two teaching calls once, eight candidate demo evaluations, then two acceptance calls and six candidate simulations per fit. Gaps 3 and 7 cost 40 and 72 scheduled operations. Every assisted arm runs the same clock. Silence saves a message, with no scheduled work saved here. On the mixed gate panel, never, always, requested scored 40, 32, 48 out of 48 for 0, 48, 16 replies, each with 1,920 scheduled operations. Eight requested replies left a correct default unchanged. Requested and fixed compiled policy coincide here.

The first control overlaps one reserved row. Treat the full enumeration as a mechanism check. Four host implementations are parameter settings of one class. The private rule prevents the organ alone from knowing the final answer. Removing the host leaves a working delayed reader. Removing Symbiont leaves an unchanged host. The baseline resources explain the accuracy. There is no evidence for superiority over conventional storage, for a larger hypothesis space, or for general cooperation.

## Resume by question

* I–V and VII–IX. See LINEAGE, teaching, profiles and the five registered words. The consultation combined disciplines in two independent readings. It was not a panel of nineteen specialists. What if the next dialect falls outside all four candidates?
* VI, XI, XIV and XV. Live structured and temporal coupling, plus retrospective graft evidence. Can a source identity survive paraphrase through an actual linguistic socket, or migrate to a hidden representation? No new internal or linguistic intervention here. The tiny memory task displaced the extended research-intention task.
* X, XII, XIII, XVI and XVII. A taught read operates after separation and on another simulated host. Can a new individual inherit a way of probing, and can an immature host itself learn to read after withdrawal? Neither happened here. The four exchanges in LINEAGE are proposals. No other worktree or hardware was changed.
* XVIII–XXI and XXIV. Local lifecycle, observatory, control-first card and portable evidence are the deliverables. Missing permissions remain closed. No general plugin negotiation, arbitrary payloads, continuous autonomous process or cross-user storage.
* XXII, XXIII and XXV. Local evidence for exchange, augmentation, fixed selective assistance, constrained socket discovery, persistence, related-host transfer and host-guided selection (0–6 in these narrow senses). An independent implementation of lookup matches the contract. No demonstrated migration from a learned host mechanism, acquired probing strategy, newly independent host or recursive improvement (7–10). Does the next case justify a richer language? Start with the failed period-13 forecast.
