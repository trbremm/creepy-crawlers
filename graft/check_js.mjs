// Checks docs/graft/gpt2.js and organ.js against the Python reference.
//   GPT2_DIR=~/models/gpt2 node graft/check_js.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { GPT2, parseSafetensors } from '../docs/graft/gpt2.js';
import { Rings, lookBack } from '../docs/graft/organ.js';
import { BPE } from '../docs/graft/bpe.js';


const here = path.dirname(fileURLToPath(import.meta.url));
const dir = process.env.GPT2_DIR || path.join(process.env.HOME, 'models/gpt2');
const file = fs.readFileSync(path.join(dir, 'model.safetensors'));
const model = new GPT2(parseSafetensors(file.buffer.slice(file.byteOffset, file.byteOffset + file.byteLength)));
const cases = JSON.parse(fs.readFileSync(path.join(here, 'results/js_reference.json')));
let bad = 0;
for (const c of cases) {
  const run = model.start();
  const organ = c.rings ? new Rings(...c.rings) : null;
  let logits = null, tops = [], t0 = Date.now();
  c.ids.forEach((id, t) => {
    const g = {};
    if (organ) {
      const { lag } = organ.hear(id === c.accent);
      if (lag !== c.lags[t]) { bad++; console.log('  organ lag differs at', t, lag, c.lags[t]); }
      g.look = lookBack(t, lag, c.strength, c.layers);
    }
    if (c.add5 && t === 3) g.add = { 5: Float32Array.from(c.add5) };
    if (c.add12 && t === c.ids.length - 1) g.add = { 12: Float32Array.from(c.add12) };
    logits = run.step(id, g);
    let top = 0;
    for (let i = 1; i < logits.length; i++) if (logits[i] > logits[top]) top = i;
    tops.push(top);
  });
  const diff = Math.max(...c.probe.map((i, k) => Math.abs(logits[i] - c.logits[k])));
  const sameTop = tops.every((v, i) => v === c.all_positions_top[i]);
  const ok = diff < 2e-2 && sameTop;
  if (!ok) bad++;
  console.log(`${ok ? 'ok ' : 'BAD'} ${c.name}: largest logit difference ${diff.toExponential(2)}, top word equal at ${tops.filter((v, i) => v === c.all_positions_top[i]).length}/${tops.length} positions, ${((Date.now() - t0) / c.ids.length).toFixed(0)} ms per token`);
}
// tokenizer against the Python one
const bpe = new BPE(JSON.parse(fs.readFileSync(path.join(dir, 'vocab.json'))), fs.readFileSync(path.join(dir, 'merges.txt'), 'utf8'));
const ref = JSON.parse(fs.readFileSync(path.join(here, 'results/js_tokens.json')));
let tokOk = 0;
for (const [text, ids] of ref) {
  const got = bpe.encode(text);
  if (JSON.stringify(got) === JSON.stringify(ids) && bpe.decode(got) === text) tokOk++; else { bad++; console.log('BAD tokens', JSON.stringify(text), got, ids); }
}
console.log(`tokenizer: ${tokOk}/${ref.length} texts give the same ids and decode back`);
process.exit(bad ? 1 : 0);
