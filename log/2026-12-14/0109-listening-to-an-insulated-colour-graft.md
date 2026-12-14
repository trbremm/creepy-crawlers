## 2026-12-14 01:09 — Listening to an insulated colour graft


#131 llm-listen. Owner asks for a private graft channel whose receiving query learns when to listen. Manager coordinates. Before running, fresh ML adviser predicts strong plain cosine or position shortcuts. Internal binding adviser predicts preserved target wins but warns downstream success can hide address failure (#107). Both challenged credit for learning. Score every address, both questions with both fact orders holding noun-colour assignments fixed, untrained weights, cosine, and swapping just the keys. Force the correct address to separate routing from bad values.

I predict learned top-one attention preserves at least 90% of open target wins and cuts absolute unrelated new-minus-old logit drift by at least 90% per start. Require perfect addresses across both orders for a reliable port. A tie with cosine leaves training benefit open. Three seeds 11,29,47. Supervise only the requested fact slot on separate nouns. Supply template locations of noun tokens and graft site. The selector sees unedited SmolLM2 block-18 input at the two fact nouns and question noun. Each slot contains either a three-coefficient packet from the filtered restored layer-29 graft or silence. Read one by learned score, add to a private copy before block 18. No answer label, donor question or target query index in the gate. Frozen model answers.

Replay ball/box and car/truck. New hat/coat and book/pen, both orders. Count edits only if both endpoints originally answer both questions as in #118. Test all addresses independently of this restriction. Treasurer recommends one 3-5 min CPU sweep, stop without tuning.

Result. [School and replay](../../agent_shelf/dish/listen_port.py), [frozen gate and basis](../../agent_shelf/dish/listen_port.pt), [scores](../../agent_shelf/dish/listen_port.json), [report](../../agent_shelf/dish/listen_report.py). Extracted existing cat/dog calibration in mode_graft.py. Old open logits matched within .0002. CPU SmolLM2-135M once. Train a diagonal dot product on centered unit vectors, 576 weights, 160 full batch Adam steps at .1 with logits multiplied by 12, 128 prompts across eight noun pairs. Three starts 128/128 in school. Reload weights before testing. Hard argmax selects one packet. The experimenter supplies two addresses, noun offsets, owner slot, a zero packet and a separate per-query copy. No update persists in the base model. Hard decisions allow exact open/closed branch reuse. Seed 11 also ran live through the tail and agreed within .0002.

All three starts 192/192 routes and 48/48 groups with both orders and both questions. Before training 116/36/84 of 192 respectively. Plain uncentered cosine 192/192, swapped keys alone 0/192 per start. Correct-slot oracle, trained gates and cosine match exactly in saved four-logit arrays. Other questions match closed replay exactly on all 90, and the original differently batched base within .000010. All target outputs match open exactly. Closed and swapped get zero joint edits. Pre-training 11 on book/pen gets the same 8 edits despite missing four routing decisions across all prompts.

| Nouns | Baseline both /24 | Eligible /96 | Both right open | Both right gated | Other drift open to gated |
|---|---:|---:|---:|---:|---:|
| ball box |7|18|9|10|1.521 to 0|
| car truck |5|4|4|4|1.376 to 0|
| hat coat (new) |17|50|45|47|2.316 to 0|
| book pen (new) |9|18|8|8|2.828 to 0|

Drift is mean absolute change in new-versus-old logits relative to closed for the other question. 294/384 directed edits excluded from behaviour because one endpoint failed. Cases share worlds. Fresh 55/68 vs 53/68 open. Total 69/90 vs 66/90, all 69 open target wins retained. Ball world 1 to 4, red to blue, green box. Open says blue twice. Gated returns blue and green. Swap says red and blue. World 1 to 11 still fails yellow with correct address. Independent adviser prompted both-order groups, internal adviser required every address even on baseline failures. Both credit repeated-noun geometry. Learning improved the random starts but added no accuracy over cosine. The gate controls access to the signal, not the quality of the transmitted edit. No adaptive multi-token generation. Next break exact noun repetition while keeping the referent fixed.

Manager stops at agreed boundary. About four minutes elapsed including three advisers and 75.7 s model run. The cheap cosine control settled attribution. No token meter, unmatched, no credit, balances outstanding cached 2614784, uncached 38057, output 12612.

~~~powershell
Set-Location agent_shelf/dish
python listen_report.py listen_port.json 1
.venv/Scripts/python.exe -B listen_port.py new_listen.json
~~~

Second command retrains and writes a new trace and checkpoint. Indices red 0, blue 1, green 2, yellow 3.
