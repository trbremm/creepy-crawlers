// GPT-2 small in plain JavaScript, with two places to graft a skill onto it.
// Runs in a browser (main thread or worker) and in Node. No dependencies.
//
//   const model = new GPT2(parseSafetensors(arrayBuffer));
//   const run = model.start();                    // one stream, keeps what it has read
//   const logits = run.step(tokenId, {add, look, wantLogits});
//
// Graft points, both off unless given:
//   add:  {layer: Float32Array(768)}   added to the stream entering that block at this position
//                                      (layer 12 = just before the last layer norm)  -- a value port
//   look: {layer: [[position, strength], ...]}  added to every head's attention score for looking
//                                      at those earlier positions                     -- an index port
// Checked against the Python reference (graft/gpt2.py) by graft/check_js.mjs.

export function parseSafetensors(buf) {
  const view = new DataView(buf);
  const n = Number(view.getBigUint64(0, true));
  const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, n)));
  const out = {};
  for (const [name, t] of Object.entries(head)) {
    if (name === '__metadata__' || t.dtype !== 'F32') continue;
    const [a, b] = t.data_offsets;
    const start = 8 + n + a;
    const arr = start % 4 === 0 ? new Float32Array(buf, start, (b - a) / 4)
                                : new Float32Array(buf.slice(start, 8 + n + b));
    out[name.replace(/^transformer\./, '')] = { data: arr, shape: t.shape };
  }
  return out;
}

const L = 12, H = 12, D = 768, DH = 64, F = 3072;

function layerNorm(x, g, b, out) {
  let m = 0;
  for (let i = 0; i < D; i++) m += x[i];
  m /= D;
  let v = 0;
  for (let i = 0; i < D; i++) { const c = x[i] - m; v += c * c; }
  const s = 1 / Math.sqrt(v / D + 1e-5);
  for (let i = 0; i < D; i++) out[i] = (x[i] - m) * s * g[i] + b[i];
}

// y[j] = sum_i x[i] * W[i * nOut + j] + b[j]   (GPT-2 stores its maps as (in, out))
function linear(x, W, b, nIn, nOut, y) {
  y.set(b);
  for (let i = 0; i < nIn; i++) {
    const xi = x[i];
    if (xi === 0) continue;
    const row = i * nOut;
    for (let j = 0; j < nOut; j++) y[j] += xi * W[row + j];
  }
}

const gelu = (x) => 0.5 * x * (1 + Math.tanh(0.7978845608028654 * (x + 0.044715 * x * x * x)));

export class GPT2 {
  constructor(tensors) {
    this.w = {};
    for (const [k, t] of Object.entries(tensors)) this.w[k] = t.data;
    for (const k of ['wte.weight', 'wpe.weight', 'h.11.mlp.c_proj.weight', 'ln_f.weight'])
      if (!this.w[k]) throw new Error('weights missing: ' + k);
    this.vocab = this.w['wte.weight'].length / D;
  }

  start() { return new Run(this); }
}

class Run {
  constructor(model) {
    this.m = model;
    this.t = 0;
    this.keys = Array.from({ length: L }, () => []);     // per block: one Float32Array(768) per position
    this.vals = Array.from({ length: L }, () => []);
    this.x = new Float32Array(D); this.h = new Float32Array(D);
    this.qkv = new Float32Array(3 * D); this.att = new Float32Array(D);
    this.proj = new Float32Array(D); this.mid = new Float32Array(F);
    this.lastAttention = null;
  }

  // Reads one token. Returns Float32Array(vocab) of logits for the next token (or null if wantLogits === false).
  step(token, { add = null, look = null, wantLogits = true, keepAttention = false } = {}) {
    const w = this.m.w, x = this.x, h = this.h, t = this.t;
    if (t >= 1024) throw new Error('GPT-2 reads at most 1024 tokens');
    const wte = w['wte.weight'], wpe = w['wpe.weight'];
    for (let i = 0; i < D; i++) x[i] = wte[token * D + i] + wpe[t * D + i];
    if (keepAttention) this.lastAttention = [];
    for (let l = 0; l < L; l++) {
      const p = 'h.' + l + '.';
      if (add && add[l]) for (let i = 0; i < D; i++) x[i] += add[l][i];
      layerNorm(x, w[p + 'ln_1.weight'], w[p + 'ln_1.bias'], h);
      linear(h, w[p + 'attn.c_attn.weight'], w[p + 'attn.c_attn.bias'], D, 3 * D, this.qkv);
      this.keys[l].push(this.qkv.slice(D, 2 * D));
      this.vals[l].push(this.qkv.slice(2 * D, 3 * D));
      const K = this.keys[l], V = this.vals[l], q = this.qkv, n = t + 1;
      const bias = look && look[l] ? look[l] : null;
      this.att.fill(0);
      const score = new Float32Array(n);
      const rows = keepAttention ? [] : null;
      for (let hd = 0; hd < H; hd++) {
        const o = hd * DH;
        let top = -Infinity;
        for (let s = 0; s < n; s++) {
          const k = K[s];
          let d = 0;
          for (let i = 0; i < DH; i++) d += q[o + i] * k[o + i];
          score[s] = d / 8;
        }
        if (bias) for (const [s, b] of bias) if (s >= 0 && s < n) score[s] += b;
        for (let s = 0; s < n; s++) if (score[s] > top) top = score[s];
        let z = 0;
        for (let s = 0; s < n; s++) { score[s] = Math.exp(score[s] - top); z += score[s]; }
        for (let s = 0; s < n; s++) {
          const a = score[s] / z;
          if (a < 1e-9) continue;
          const v = V[s];
          for (let i = 0; i < DH; i++) this.att[o + i] += a * v[o + i];
        }
        if (rows) rows.push(Array.from(score, (e) => e / z));
      }
      if (rows) this.lastAttention.push(rows);
      linear(this.att, w[p + 'attn.c_proj.weight'], w[p + 'attn.c_proj.bias'], D, D, this.proj);
      for (let i = 0; i < D; i++) x[i] += this.proj[i];
      layerNorm(x, w[p + 'ln_2.weight'], w[p + 'ln_2.bias'], h);
      linear(h, w[p + 'mlp.c_fc.weight'], w[p + 'mlp.c_fc.bias'], D, F, this.mid);
      for (let i = 0; i < F; i++) this.mid[i] = gelu(this.mid[i]);
      linear(this.mid, w[p + 'mlp.c_proj.weight'], w[p + 'mlp.c_proj.bias'], F, D, this.proj);
      for (let i = 0; i < D; i++) x[i] += this.proj[i];
    }
    this.t++;
    if (add && add[12]) for (let i = 0; i < D; i++) x[i] += add[12][i];
    if (!wantLogits) return null;
    layerNorm(x, w['ln_f.weight'], w['ln_f.bias'], h);
    const V = this.m.vocab, out = new Float32Array(V);
    for (let v = 0; v < V; v++) {
      const row = v * D;
      let d = 0;
      for (let i = 0; i < D; i++) d += h[i] * wte[row + i];
      out[v] = d;
    }
    return out;
  }
}

export function softmax(logits) {
  let top = -Infinity;
  for (const v of logits) if (v > top) top = v;
  const p = new Float32Array(logits.length);
  let z = 0;
  for (let i = 0; i < p.length; i++) { p[i] = Math.exp(logits[i] - top); z += p[i]; }
  for (let i = 0; i < p.length; i++) p[i] /= z;
  return p;
}
