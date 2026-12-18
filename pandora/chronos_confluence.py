"""One offline birth and paired diagnostic worlds for the Chronos twins."""
import json
import subprocess
from mendel import value
from .bolt_trial import experience
from .chronos import ROOT


def run():
    board=value.grow(value.write('bolt-chorus'))
    payload=json.dumps(dict(board=board,experience=experience(board)),allow_nan=False)
    return json.loads(subprocess.check_output(
        ['node',str(ROOT/'pandora/chronos_confluence.mjs')],input=payload.encode()))


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
