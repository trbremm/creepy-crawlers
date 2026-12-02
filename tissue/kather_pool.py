"""Sample a fixed pool of 500 patches per class from NCT-CRC-HE-100K (the Macenko-normalised version) without downloading
all 13 GB: the shards on Hugging Face (1aurent/NCT-CRC-HE) are sorted by class, so for each class we read 10 randomly
chosen row groups (about 98 patches each) spread over that class's shards and keep 50 random patches from each.
Seeded (seed 0). Writes <VOLNET_DATA>/kather/pool500.npz with X uint8 (4500,224,224,3), y, and the source (shard, group, row).
Run: python kather_pool.py"""
import os, io, numpy as np
import pyarrow.parquet as pq
from huggingface_hub import HfFileSystem
from PIL import Image
import data
# class label -> shards holding it (from a scan of the label column on 2026-12-01)
SH = {2: [0, 1, 2, 3], 7: [3, 4, 5, 6], 0: [6, 7, 8, 9, 10], 3: [10, 11, 12, 13], 6: [13, 14, 15, 16], 8: [16, 17, 18, 19, 20],
      1: [20, 21, 22, 23, 24], 4: [24, 25, 26], 5: [26, 27, 28, 29, 30]}
PER, NG = 500, 10
out = os.path.join(data.ROOT, 'kather', 'pool500.npz'); assert not os.path.exists(out), 'pool already exists'
fs = HfFileSystem(); base = 'datasets/1aurent/NCT-CRC-HE/data/'
files = sorted(f for f in fs.ls(base, detail=False) if 'NCT_CRC_HE_100K-' in f); assert len(files) == 31
rng = np.random.default_rng(0); X, y, src = [], [], []
for c in sorted(SH):
    cand = [(s, g) for s in SH[c] for g in range(33)]; order = rng.permutation(len(cand)); got = 0; used = 0
    for j in order:
        if got >= PER: break
        s, g = cand[j]
        with fs.open(files[s], 'rb') as fh: rows = pq.ParquetFile(fh).read_row_group(g).to_pylist()
        idx = [i for i, r in enumerate(rows) if r['label'] == c]
        if not idx: continue
        take = rng.permutation(idx)[:min(PER // NG, PER - got)]
        for i in take:
            X.append(np.array(Image.open(io.BytesIO(rows[i]['image']['bytes'])).convert('RGB'))); y.append(c); src.append((s, g, int(i)))
        got += len(take); used += 1
    print(data.KATHER[c], got, 'patches from', used, 'row groups', flush=True)
np.savez(out, X=np.stack(X), y=np.array(y, np.int16), src=np.array(src, np.int32)); print('wrote', out, np.stack(X).shape)
