"""Regrow saved Democracy cases without replacing any frozen files."""
from pathlib import Path
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CASES = {
    'board_results': [sys.executable, '-B', '-m', 'democracy.board_probe'],
    'revised_results': [sys.executable, '-B', '-m', 'democracy.board_probe', '--revised'],
    'swim': ['node', 'democracy/swim.cjs'],
    'selected': ['node', 'democracy/fraction.cjs', 'select'],
    'fraction_results': ['node', 'democracy/fraction.cjs', 'test'],
    'deficit': ['node', 'democracy/deficit.cjs'],
}


def main():
    for key, command in CASES.items():
        value = json.loads(subprocess.check_output(command, cwd=HERE.parent))
        if value != json.loads((HERE / (key + '.json')).read_text(encoding='utf-8-sig')):
            raise ValueError(f'{key} changed')
        print(key, 'matches')


if __name__ == '__main__':
    main()
