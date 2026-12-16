## 2026-12-14 01:14 — Can a glue language model write crawler instructions

#134 hive-glue. Owner asks to continue #129 with a glue LLM. Manager coordinates. Treasurer funds one local three-seed run and paired hatch, stop if ridge ties or wins. Before fitting. Blind NLP adviser (brief only) and project adviser (#129 wording failure, #116 variable seeds) expect ridge to tie or win since roles contribute independent values. Rival is content attention finding roles. After exchange both request a true-order ridge control. I expect at least one free-running decoder to lose a withheld pairing by learning an incidental correlation. Require a win over both controls on both held compositions and fresh wording in both orders across seeds before testing dependence on previous tokens. Check selective policy reversals with growth unchanged.

Use Smol block 12 sentence deltas, no order labels for glue. Four policies (ordinary forager, reverse, seek both, avoid both), four neural growth patterns (low, high, compact high gain, expansive low gain). Hold growth index (policy+1) mod 4 out of school. Train both orders on remaining 12 combinations with three phrasings per role, all crosses. Original #129 eight ordered requests diagnostic only, fresh 4x4 in both orders, two new explicit reversed cue phrases, same growth words across policies. Binary actions away=1, toward=0. Physical scaling, founder anatomy and field order supplied by compiler. Small causal model predicts six tokens with no supplied answers at test. Seeds 11/29/47, 300 updates of 48, fixed settings. No model selection. Hatch matched examples and check all generated movement tables.

Result. All models exact on 216 school requests. Held is four unseen profile combinations with nine wording crosses and both orders each. Fresh is 16 combinations in two orders using four new phrases per role, including held combinations. Old is the eight original #129 profiles, behavior first. Counts are requests, correlated by construction.

| Writer | Held /72 | Fresh /32 | Old /8 | Fresh reversed pairs both exact /8 |
|---|---:|---:|---:|---:|
| Linear ridge |72|10|0|2|
| Ridge given true roles |72|8|2|0|
| Bud 11 |51|2|0|0|
| Bud 29 |64|2|0|0|
| Bud 47 |64|4|0|0|

glue.py replaces #129 fixed profile expansion with two unlabelled sentence vectors and a start symbol, then six free binary outputs (food away, hunter away, stride, distance, reach, gain). One #116 Bud attention block with learned projection and token embeddings, 4x8 channels, stride 2, spread 3. Frozen local SmolLM2-135M block 12 differences from Wait via portrait.encode, 39 CUDA prompts. CPU AdamW .004, teacher forcing in school only. Centered ridge .001 receives identical vectors and targets. True-role control sorts before fitting and testing. All six values come from the writer. Two separate sentences, fixed sensor identities, scaling and growth on food tissue only via apprentice.cjs. No general genome source understanding. Every input gets an answer even if outside school. Growth adjectives describe neural settings, not physical size.

Hatched all 560 test outputs across writers. 351 exact codes, 351 matching both links and every joint movement vector against portrait_check.cjs independent reference. See glue134/reads.json, children.json and hatches.jsonl joined by id. Ignore legacy mixed/grouped columns which do not apply here. Seed 129013, 16 worlds plus reflections. Compare ridge-held-220 and 29-held-220. Seek both food and hunters, expansive with weak firing. Same 230 links, only 9/81 movements match between writers. Requested crawler 25 meals and 0 alive, mistaken hunter avoidance 78 meals and 24 alive. Standalone replay on 64 different worlds plus reflections (980099, apprentice hatch) gave 1 vs 109 alive of 128, seeds 11 and 47 agreed with ridge. Hatch meals there are safe trials. Performance can reward disobeying a request. Also 29-held-24 lost just the last gain bit, preserving 230 links yet changing 18 moves.

Both advisers independently favor ridge here. Stop as planned. Save ridge alongside all three frozen writers. The oracle control rules out simple sentence ordering as a complete fix for new wording. Next compare the same frozen language signal queried per field versus a single sentence vector, especially strongly vs weakly at fixed spacing. No causal claim about error propagation. About four minutes elapsed including manager as coordinator, Treasurer and two advisers. No paid calls, aggregate tokens unavailable. Unmatched, balances unpaid 2614784 cached, 38057 uncached, 12612 output.

Replay from repository root. Full cache replay verified, custom example verified. New training and custom files require unused paths.

~~~powershell
Set-Location agent_shelf/information
python -B glue.py --replay glue134
node portrait_check.cjs glue134 | Select-String 'held-220'
node apprentice.cjs hatch glue134/both.json
$py = "../dish/.venv/Scripts/python.exe"
& $py -B glue.py --write myPair.json "It seeks both food and hunters" "An expansive body with weak firing"
node apprentice.cjs hatch myPair.json
& $py -B glue.py --train newSchool
~~~
