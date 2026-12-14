// The model, the tokenizer and the organ live here so the page stays awake.
// Messages in: {type:'load', weights: ArrayBuffer, vocab: object, merges: string}
//              {type:'run', id, base, accent, third, d, arm, strength, scramble, promptCycles, writeCycles}
// Messages out: {type:'ready'} {type:'step', id, ...} {type:'done', id} {type:'error', message}
import { GPT2, parseSafetensors, softmax } from './gpt2.js';
import { BPE } from './bpe.js';
import { Rings, lookBack } from './organ.js';

let model = null, bpe = null, current = 0;

function one(word) {
  const ids = bpe.encode(' ' + word.trim());
  if (ids.length !== 1) throw new Error(`"${word.trim()}" is ${ids.length} tokens for this model; pick a word it holds as one`);
  return ids[0];
}

async function run(job) {
  const base = one(job.base), accent = one(job.accent), third = job.third ? one(job.third) : null;
  const d = job.d, P = job.promptCycles || 3, W = job.writeCycles || 3;
  const prompt = [];
  for (let t = 0; t < P * d; t++) prompt.push(t % d === d - 1 ? accent : base);
  if (third !== null) prompt[P * d - 1] = third;                 // the last accent the model reads is another word
  const organ = job.arm === 'bare' ? null : new Rings(9, 11, job.arm === 'scrambled' ? job.scramble : null);
  const stream = model.start();
  let token = null, lag = null, t = 0, logits = null;
  const total = (P + W) * d;
  for (; t < total; t++) {
    if (job.id !== current) return;
    const written = t >= P * d;
    token = written ? token : prompt[t];
    if (organ) lag = organ.hear(token !== base).lag;
    const look = organ ? lookBack(t, lag, job.strength) : null;
    const wantLogits = t >= P * d - 1 && t < total - 1;
    logits = stream.step(token, { look, wantLogits });
    const msg = { type: 'step', id: job.id, t, word: bpe.decode([token]), written, lag,
                  kind: token === base ? 'base' : token === accent ? 'accent' : token === third ? 'third' : 'other',
                  lookAt: look ? t + 1 - lag : null,
                  rings: organ ? { a: organ.a, b: organ.b, ea: organ.ea, eb: organ.eb } : null };
    if (wantLogits) {
      const p = softmax(logits);
      let top = 0;
      for (let i = 1; i < p.length; i++) if (p[i] > p[top]) top = i;
      msg.next = { pAccent: p[accent], pBase: p[base], pThird: third === null ? null : p[third], top: bpe.decode([top]) };
      token = top;
    }
    postMessage(msg);
    await new Promise((r) => setTimeout(r));                     // let a newer job interrupt
  }
  postMessage({ type: 'done', id: job.id });
}

onmessage = async (e) => {
  const m = e.data;
  try {
    if (m.type === 'load') {
      model = new GPT2(parseSafetensors(m.weights));
      bpe = new BPE(m.vocab, m.merges);
      postMessage({ type: 'ready' });
    } else if (m.type === 'run') {
      current = m.id;
      await run(m);
    } else if (m.type === 'stop') current = -1;
  } catch (err) { postMessage({ type: 'error', message: String(err.message || err) }); }
};
