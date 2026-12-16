// Runner for docs/chatter/chatter.mjs. node chatter/run.mjs [rounds] [seeds] [channels comma] [out.json]
import { makePair, randomWorld, round, summarize, CHANNELS, setVoices, setTicks } from '../docs/chatter/chatter.mjs';
if (process.env.PHASES) setVoices(+process.env.PHASES);
if (process.env.TICKS) setTicks(+process.env.TICKS);
import { writeFileSync } from 'node:fs';
const ROUNDS = +(process.argv[2] ?? 30000), SEEDS = +(process.argv[3] ?? 8);
const chans = (process.argv[4] ?? CHANNELS.join(',')).split(','), out = process.argv[5];
const EVAL = 8000;
const res = {}; const phases = +(process.env.PHASES ?? 8);
for (const ch of chans) {
  res[ch] = [];
  for (let s = 1; s <= SEEDS; s++) {
    const pair = makePair(s, ch, { listen: !!process.env.LISTEN }); const rng = pair.rng; const curve = []; let acc = 0;
    for (let i = 0; i < ROUNDS; i++) {
      acc += round(pair, randomWorld(rng), rng, { learn: true }).R;
      if ((i + 1) % 1000 === 0) { curve.push(+(acc / 1000).toFixed(3)); acc = 0; }
    }
    const live = [], worlds = [];
    for (let i = 0; i < EVAL; i++) { const w = randomWorld(rng); worlds.push(w); live.push(round(pair, w, rng)); }
    const cut = worlds.map(w => round(pair, w, rng, { cut: true }));
    const shuffled = worlds.map((w, i) => { const o = live[(i * 7 + 3001) % EVAL]; return round(pair, w, rng, { forced: { yin: o.yinSays, yang: o.yangSays } }); });
    const S = summarize(live), C = summarize(cut), H = summarize(shuffled);
    const row = { seed: s, curve, wvYin: Array.from(pair.yin.wv, x => +x.toFixed(4)), wvYang: Array.from(pair.yang.wv, x => +x.toFixed(4)), live: S, cut: { fedYin: C.fedYin, fedYang: C.fedYang }, shuffle: { fedYin: H.fedYin, fedYang: H.fedYang } };
    res[ch].push(row);
    const r = x => x.toFixed(2);
    console.log(ch, s, 'fed', r(S.fedYin), r(S.fedYang), '| speak MI', r(S.miYinSpeaks), r(S.miYangSpeaks), '| hear MI', r(S.miYinHears), r(S.miYangHears),
      '| both', r(S.bothVoiced), 'indep', r(S.bothIfIndependent), 'ticks yin', S.yinVoicedByTick.map(r), 'yang', S.yangVoicedByTick.map(r),
      '| cut', r(C.fedYin), r(C.fedYang), 'shuf', r(H.fedYin), r(H.fedYang), '| overlap', r(S.vocabOverlap));
  }
}
if (out) writeFileSync(out, JSON.stringify({ listen: !!process.env.LISTEN, phases, ticks: +(process.env.TICKS ?? 2), rounds: ROUNDS, seeds: SEEDS, eval: EVAL, res }, null, 1));
