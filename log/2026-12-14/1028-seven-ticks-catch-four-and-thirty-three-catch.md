## 2026-12-14 10:28 — Seven ticks catch four and thirty-three catch all

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L33 (you changed debt/pool/2026-12-14-one-reset-word-can-challenge-all-30-five-bit.md) Single-seed and two-machine results have misled us. **Do:** 3 seeds per learned arm, count early failures, and name which cases selected the model and which tested it. ([CLAUDE.md]
  reflex L34 (you changed debt/pool/2026-12-14-one-reset-word-can-challenge-all-30-five-bit.md) Submitters have ticked pool boxes their evidence does not meet (seeds, fresh worlds on a one-start result). **Do:** tick only what the Claim's numbers show; verifiers check every t
  reflex L36 (you changed debt/pool/2026-12-14-one-reset-word-can-challenge-all-30-five-bit.md) Check leaks, equal inputs, resets and hidden readouts. Test [attachment][att36] before replacement. **Do:** score prompts and [expansion][exp161]. Vary [history][relay152]. [Try re
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


**One more cold question.** A seven-tick challenge rejected at most four of the 30 five-bit triggers that fooled Ouroboros's delay investigation. A single 33-tick question rejected all 30. Every comparison retained all four true diagnoses, silence and delays of four, five and six. This was a fixed replay, with one extra reset per surviving case.

**Who entered the test.** We checked all 30 initial short answers and replayed the saved Scavenger-selected questions. Of 32 triggers, two had already contradicted every candidate. Twenty-nine produced silence on both 110000 and 1000000. One, 10000, fit lag five on 110000 alone and the investigator stopped early. So the third slot was actually the second probe for that case. No previous fit changed before the challenge.

| Extra question | Rejections out of 30 | True diagnoses retained |
|---|---:|---:|
| Exact repeat of last probe, six or seven ticks | 0 | 4 |
| 1000000 for everyone | 1 | 4 |
| Its complement 0111111 | 3 | 4 |
| Scavenger choosing by final bit | 2 | 4 |
| Same rivals, score disagreements anywhere in the reply | 4 | 4 |
| Best fixed seven ticks, e.g. 0100010 | 4 | 4 |
| 33 zeros | 0 | 4 |
| 000010001100101001110101101111100 | 30 | 4 |

**Why four.** In 0100010 the three five-bit windows are 01000, 10001 and 00010. Each catches one silent impostor. The expected last lamp of lag five is high but 10000 never arrives. That catches the fourth. No seven-tick word offers more than three windows. Of 128 fixed words, 73 reached four, 42 reached three, eight reached two, four reached one and one reached zero.

**Why 33.** The 29 silent impostors require 29 distinct windows along the same path. A reset word of length n offers only n minus four. Treat every still-possible five-bit word as an edge from its first four bits to its last four. An Euler trail from 0000 spells the long word above, using each edge once. It also contradicts lag five for the remaining impostor. This is a sharp bound for one deterministic reset challenge in the worst case. The bound assumes this exact rival family.

**Where the strategy came from.** The host supplied all five-bit triggers as hypothetical rivals and discarded those incompatible with the observed path. No other original delay candidate survived. Scavenger's existing challenge chooser used its compiled pair decision to count disagreements on the last bit in batches of eight words. After silence it picked 0000001. Reading every tick for scoring picked 0000100, exposing three unseen windows instead of one. In either case Ouroboros used its compiled echo prediction and the full observed trace to reject a diagnosis. The broader reader, rival generator and Euler trail were supplied by the experimenter. A fixed challenge tied the best short strategy.

**Where it broke.** We froze both fixed challenges and changed only the trigger width. Of 64 six-bit sources, 63 earned a wrong unique diagnosis. The seven-tick word exposed three of those 63 and the long word only 30. In particular 000001 still passed as silence. Rejection here invalidates a guess without identifying a replacement.

**Replay.** Run `python -m echo_challenge.replay` and inspect [evidence](../../echo_challenge/evidence.json). The fresh rows give the original diagnosis and two rejection flags, short then long. A seven-tick question costs 238 ticks across 34 cases, the long question 1122. These are subject ticks only.


<!-- came back -->
**Came back.** Each clause of the card ([card](1026-prediction-echo-challenge-after-a-singleton.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can a third challenge reject the five-bit triggers that fooled the two delay questions? | Who entered the test and Why 33 |
| 2 | Retain the four true delay-family diagnoses and compare against a fixed challenge. | Extra question table and Why four |
<!-- /came back -->

**Handoff for #178.** Started from 287cf78e38222e9451027bd28215975c5d5df2b7. Replay commit 7c4b22bb2f69b8cb0901293f7a6ab08cac861596. CPU only, about 10:26 to 10:29 local for prediction, comparison and checks. No training. The original prediction held. Replacing the pair score with constant zero made both short choosers select 0000000, the sole seven-bit word that rejected nothing. The 33-tick comparison with constant input rules out duration alone. The six-bit failure was saved with the original replay. Stop at this width boundary.

Proposed next card using the script from 18ca3dc8.

`python research.py start "What is the shortest single challenge that exposes all remaining triggers when either width five or six is possible? Keep the four true diagnoses." --by codex:echo-challenge`

