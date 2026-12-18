"""Run python -B -m pandora.kraken_birth_choice FOLDER [full|pilot|restart|mixed|mixed-restart|audit]."""
import json
from pathlib import Path
import sys
from concurrent.futures import ThreadPoolExecutor
from mendel import cajal
from .kraken_routes import run, ROOT


def study(out, mode):
    if mode not in ('full', 'pilot', 'restart', 'mixed', 'mixed-restart', 'audit'):
        raise ValueError(mode)
    if not mode.endswith('restart'):
        out.mkdir(parents=True, exist_ok=False)
    gene = json.loads((ROOT/'kraken/results/earned-v1/genome.json').read_bytes())
    gene.update(version=7, orders=[2, 3])
    if mode.endswith('restart'):
        assert json.loads((out/'genome.json').read_bytes()) == gene
    else:
        (out/'genome.json').write_text(json.dumps(gene, indent=2)+'\n')
    def panel(i):
        seed = (101, 211, 307)[i]
        board = cajal.grow(cajal.branching(seed))
        cajal.say_back(board)
        cfg = dict(board=board, lessons=0 if mode=='audit' else 128,
                   audit=mode=='audit', pilot=mode=='pilot',
                   restart=mode.endswith('restart'), mixed=mode.startswith('mixed'))
        (out/f'policy{i}.json').write_text(json.dumps(cfg))
        run(out, 'birth', i)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(panel, range(1 if mode in ('audit','pilot') else 3)))


if __name__ == '__main__':
    study(Path(sys.argv[1]).resolve(), sys.argv[2] if len(sys.argv)>2 else 'full')
