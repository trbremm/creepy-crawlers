"""Write the dent toy's engine: the seam genome's board, Aster's cloud board and exact copies of the shipped workers.

python frankenbolt-dents/export_toy.py   then   node frankenbolt-dents/check_toy.mjs
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT/'docs/frankenbolt/dents'
COPIES = {'curious.mjs': ("'../docs/frankenbolt/tissue.mjs'", "'../tissue.mjs'"), 'seams.mjs': None,
          'resistance.mjs': None, 'critical_stream.mjs': None, 'effort.mjs': None, 'hypercloud.mjs': None}


def main():
    from mendel import seams
    OUT.mkdir(exist_ok=True)
    (OUT/'board.json').write_text(json.dumps(seams.grow(seams.write()), separators=(',', ':')), encoding='utf8')
    # Aster's tissue below Aster itself: seams, fatigue, load following, effort and the delayed cloud loop
    from pandora.bolt_catalogue import recipe
    cloud = {k: v for k, v in recipe('aster')[1].items() if k != 'aster'}
    (OUT/'board_cloud.json').write_text(json.dumps(cloud, separators=(',', ':')), encoding='utf8')
    for name, swap in COPIES.items():
        text = (ROOT/'volumes'/name).read_text(encoding='utf-8-sig')
        if swap:
            assert text.count(swap[0]) == 1
            text = text.replace(*swap)
        (OUT/name).write_text('// Copied from volumes/'+name+' by frankenbolt-dents/export_toy.py. Do not edit.\n'+text, encoding='utf8')
    # the theory's contrast matrix, so the page can predict a push before it happens
    sys.path.insert(0, str(ROOT/'frankenbolt-dents'))
    from theory import Seams, contrast
    S = Seams(seams.grow(seams.write()))
    (OUT/'theory.json').write_text(json.dumps(dict(
        M=[[round(x, 6) for x in row] for row in contrast(S).tolist()],
        axis=[[round(x, 6) for x in a[:2]] for a in S.axis.tolist()],
        c=S.c, R=S.R, drive=S.drive, theta=S.theta), separators=(',', ':')), encoding='utf8')


if __name__ == '__main__':
    main()
