"""Reference answers for the JavaScript model (docs/graft/gpt2.js), from the Python one.

  python graft/js_reference.py   -> graft/results/js_reference.json
  node graft/check_js.mjs        (needs GPT2_DIR/model.safetensors; this script writes it if missing)
Cases: plain text; a beat stream with the ring organ's look-back; a value added at blocks 5 and 12.
"""
import json, os, struct
import numpy as np, torch
from core import *

HERE = os.path.dirname(os.path.abspath(__file__))


def write_safetensors(model, path):
    head, off = {}, 0
    names = [k for k in model.w if not k.endswith(".attn.bias") and not k.endswith("masked_bias")]
    for k in names:
        n = model.w[k].numel() * 4
        head[k] = dict(dtype="F32", shape=list(model.w[k].shape), data_offsets=[off, off + n])
        off += n
    blob = json.dumps(head, separators=(",", ":")).encode()
    blob += b" " * (-(len(blob) + 8) % 8)
    with open(path, "wb") as f:
        f.write(struct.pack("<Q", len(blob))); f.write(blob)
        for k in names:
            f.write(model.w[k].numpy().astype("<f4").tobytes())


def main():
    tok, model = load()
    st = os.path.join(GPT2_DIR, "model.safetensors")
    if not os.path.exists(st):
        write_safetensors(model, st)
    cases = []

    def keep(name, ids, lg, **extra):
        last = lg[0, -1]
        top = torch.topk(last, 5).indices.tolist()
        probe = sorted(set(top + [0, 262, 1000, 50256] + ids[:4]))
        cases.append(dict(name=name, ids=ids, top=top, probe=probe, logits=[float(last[i]) for i in probe],
                          all_positions_top=lg[0].argmax(-1).tolist(), **extra))

    ids = tok.encode("The spider spins a web between two branches and waits for the")
    with torch.no_grad():
        keep("plain text", ids, model.forward(torch.tensor([ids])))

    pid = ids_of(tok, TEST[0])
    acc = stream(7, 31, 2)
    acc = acc[:max(t for t, a in enumerate(acc) if a)]          # ends one token before an accent
    ids = tokens(acc, pid)
    _, lags = run_organ(Rings(9, 11), acc)
    m = look_back(lags, len(acc), 10.0)
    with torch.no_grad():
        keep("beat, bare", ids, model.forward(torch.tensor([ids])))
        keep("beat, ring organ look-back", ids, model.forward(torch.tensor([ids]), look={l: m[None] for l in range(8, 12)}),
             rings=[9, 11], strength=10.0, layers=[8, 9, 10, 11], base=pid[0], accent=pid[1], lags=lags)

    g = torch.Generator().manual_seed(5)
    v5, v12 = torch.randn(768, generator=g) * 2, torch.randn(768, generator=g) * 5
    ids = tok.encode("One two three four five six")
    add5 = torch.zeros(1, len(ids), 768); add5[0, 3] = v5
    add12 = torch.zeros(1, len(ids), 768); add12[0, -1] = v12
    with torch.no_grad():
        keep("value added at block 5 (position 3) and 12 (last)", ids, model.forward(torch.tensor([ids]), add={5: add5, 12: add12}),
             add5=v5.tolist(), add12=v12.tolist())
    json.dump(cases, open(os.path.join(HERE, "results", "js_reference.json"), "w"))
    texts = ["Hello world", " tick tick boom", "The spider's web isn't 3.14 metres wide!", "  two  spaces\nand a line", "naïve café — 東京 🙂",
             " zip bang black white", "don't you'll we've I'm", "x=1;y=2"] + [" " + w for p in CALIB + DEV + TEST for w in p]
    json.dump([[t, tok.encode(t)] for t in texts], open(os.path.join(HERE, "results", "js_tokens.json"), "w"), ensure_ascii=False)
    print("wrote", len(cases), "cases")


if __name__ == "__main__":
    main()
