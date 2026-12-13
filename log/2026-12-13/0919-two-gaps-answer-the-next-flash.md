## 2026-12-13 09:19 — Two gaps answer the next flash


[Prediction and independent exchange](0917-prediction-for-two-gaps-and-a-possible-flash.md) · [question](../../rationality/BACKLOG.md#cog-next-event) · [probe](../../cog/check_next_event.cjs) · [trace](../../cog/results/next_event.json)

Try node cog/check_next_event.cjs --probe 20 40 60 140 60 and reverse the last three numbers to 140 60 140. First number is elapsed ms, second is additional wait including the flash tick. Change 20 to 100. At 20 ms seed 1 gives exactly .9999950419973802 in both histories. With the imagined pulse it gives .000000052 vs .999994. At 100 ms the same wait gives .999994 vs .0000182. All three seeds reverse, no middle clashes. Even the final gap plus age fails. At age 100 replace 60 140 60 with 60 60 60 and the strong answer becomes quiet.

[The wrapper](../../cog/next_event.cjs) keeps the last two completed gaps, age in ms and first-edge status alongside the unchanged real reader. At a proposed edge the frozen school shifts [a,b,c] to [b,c,new gap] and scores both neighbours at age zero. Replaying only b and c after a starting pulse in a separate reader therefore suffices. Zero padding comes from the school. Changing a alone made no difference. Adding age to delay and asking immediately also matched. External code supplies the question, timing and memory. This says nothing about autonomous imagination or steering in flight.

Node 22.17.1, frozen s1-s3, no training. Run node cog/check_next_event.cjs --quick for 48 native-clock comparisons per seed plus cold starts. Across 111,552 real ticks including four later flashes per trial every output matched the untouched twin exactly. Batched hypothetical vs explicit tick reference differed by at most 1.21e-14, zero decision changes. After 1250 ms silence the returning pulse and next two were quiet. The third fresh gap of 60,140,60 restored strong evidence.

Equal integer gaps from 84 through 112 ms lie outside the brief. Seed 1 was strong at 96-101, intermediate at 91-95 and 102-106, quiet elsewhere. Seeds 2 and 3 were quiet throughout. At 100 ms scores were .849, .032 and .190. Keep the surprising 08:20 catch visible.

Full run with node cog/check_next_event.cjs adds every legal integer triple after prefix 71,127. For each seed 415,576 quiet, 0 middle and 135,792 strong (36 x 46 x 82 alternating triples). Exact equality to full bundled replay in all 1,654,104 comparisons. The grid tests the register reduction against identical frozen weights, not new model generalization. The quick rerun matched the saved native results exactly.

Both advisers reviewed the native trace and agreed on isolated prospective evidence only. No minimal encoding claim. Next #17 should vary observation coverage separately from phase and test a late flash against a fixed timer. A permissive score cannot by itself establish when a flash was overdue. Leave the food gate alone.
