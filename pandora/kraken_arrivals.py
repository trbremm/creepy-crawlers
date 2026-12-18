"""Launch offline Kraken branches and save numeric differences for the evaluator."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import gzip

ROOT = Path(__file__).resolve().parents[1]


def main(out, mode="pair"):
    out.mkdir(exist_ok=True, parents=True)
    def swim(index):
        data = subprocess.check_output(['node', 'kraken/arrivals.mjs', str(index), mode], cwd=ROOT)
        trial = json.loads(data)
        assert len(trial['rows']) == 48
        (out/f'{mode}{index}.json.gz').write_bytes(gzip.compress(data, mtime=0))
        print(trial['seed'], len(trial['rows']), flush=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(swim, range(3)))


if __name__ == '__main__':
    main(Path(sys.argv[1]), *sys.argv[2:])
