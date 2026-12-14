// GPT-2's byte-pair tokenizer: text -> token ids and back. Needs vocab.json and merges.txt
// from the model's repository. Checked against the Python tokenizer by graft/check_js.mjs.

export class BPE {
  constructor(vocab, mergesText) {
    this.enc = vocab;
    this.dec = [];
    for (const [k, v] of Object.entries(vocab)) this.dec[v] = k;
    this.rank = new Map();
    mergesText.split('\n').slice(1).forEach((line, i) => { if (line.trim()) this.rank.set(line.trim(), i); });
    // bytes shown as printable characters, the way GPT-2 does it
    const bs = [];
    for (let b = 33; b <= 126; b++) bs.push(b);
    for (let b = 161; b <= 172; b++) bs.push(b);
    for (let b = 174; b <= 255; b++) bs.push(b);
    const cs = bs.slice();
    for (let b = 0, n = 0; b < 256; b++) if (!bs.includes(b)) { bs.push(b); cs.push(256 + n++); }
    this.b2u = new Map(bs.map((b, i) => [b, String.fromCodePoint(cs[i])]));
    this.u2b = new Map(bs.map((b, i) => [String.fromCodePoint(cs[i]), b]));
    this.cache = new Map();
  }

  word(token) {
    if (this.cache.has(token)) return this.cache.get(token);
    let parts = Array.from(token);
    while (parts.length > 1) {
      let best = null, at = Infinity;
      for (let i = 0; i < parts.length - 1; i++) {
        const r = this.rank.get(parts[i] + ' ' + parts[i + 1]);
        if (r !== undefined && r < at) { at = r; best = i; }
      }
      if (best === null) break;
      const a = parts[best], b = parts[best + 1], out = [];
      for (let i = 0; i < parts.length; i++) {
        if (i < parts.length - 1 && parts[i] === a && parts[i + 1] === b) { out.push(a + b); i++; } else out.push(parts[i]);
      }
      parts = out;
    }
    this.cache.set(token, parts);
    return parts;
  }

  encode(text) {
    const pat = /'s|'t|'re|'ve|'m|'ll|'d| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+/gu;
    const utf8 = new TextEncoder(), ids = [];
    for (const m of text.matchAll(pat)) {
      const tok = Array.from(utf8.encode(m[0]), (b) => this.b2u.get(b)).join('');
      for (const p of this.word(tok)) ids.push(this.enc[p]);
    }
    return ids;
  }

  decode(ids) {
    const bytes = [];
    for (const id of ids) for (const ch of this.dec[id] || '') bytes.push(this.u2b.get(ch));
    return new TextDecoder().decode(Uint8Array.from(bytes));
  }
}
