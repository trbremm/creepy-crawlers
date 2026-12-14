"""Export each donor's 32 name transitions and the child's three pick trees."""
import sys
import json
from .replay import g, SOURCE, SEEDS, HERE, torch


@torch.inference_mode()
def world(seed):
    base = SOURCE / 'frozen' / str(seed)
    data = {}
    for key, state in torch.load(base.with_suffix('.pt'), weights_only=True, map_location='cpu').items():
        bud = g.Bud(g.GENOME)
        bud.load_state_dict(state)
        data[key] = g.transition(bud.eval()).tolist()
    for key, rec in zip("EF", json.loads(base.with_suffix('.json').read_text())['rounds']):
        data[key] = [*rec['plan'], rec['dictionary']]
    return data


def export():
    payload = dict(names=g.NAMES, colors=g.COLORS, worlds={s: world(s) for s in SEEDS},
                   child=json.loads((HERE / 'child.json').read_text()))
    return '// python -B -m graft_diagnosis.export\nexport const data=' + json.dumps(payload, separators=(',', ':')) + '\n'


if __name__ == '__main__':
    path = HERE.parent / 'docs/dreamwalker/graft-data.js'
    text = export()
    if '--check' in sys.argv:
        assert path.read_text() == text
    else:
        path.write_text(text)
