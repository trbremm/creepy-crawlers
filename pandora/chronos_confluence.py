"""Compass trials by default. The old slot is a memory fixture only."""
import json
import subprocess
from mendel import value
from .bolt_trial import experience
from .chronos import ROOT
from .compass import run


def slot_fixture():
    board=value.grow(value.write('bolt-chorus'))
    payload=json.dumps(dict(board=board,experience=experience(board)),allow_nan=False)
    return json.loads(subprocess.check_output(
        ['node',str(ROOT/'pandora/chronos_confluence.mjs')],input=payload.encode()))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--slot-fixture',action='store_true')
    print(json.dumps(slot_fixture() if parser.parse_args().slot_fixture else run(),indent=2))
