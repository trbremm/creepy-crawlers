"""Run disposable simulated bodies from a private Spark II seed. No device I/O."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor

from .spark_ii import ROOT, command, gene, load
from .spark_ii_live import HOME, initial


def compare():
    path = HOME/"seed.json"
    if (HOME/"yin-live.json").exists():
        raise ValueError("This audit expects the pre-hardware seed")
    original = path.read_bytes()
    board, state, _ = initial(load(path)["body"])
    cmd = command()
    prefix = cmd[-1].partition("for await(const line")[0]
    cmd[-1] = prefix + """
for await(const line of createInterface({input:process.stdin})){
  const {board,seed,mode,arena,initial}=JSON.parse(line);
  const fork=(b,s)=>grow(b,s??structuredClone(initial));
  const result=trial(fork,board,seed,mode,192,arena);
  delete result.state;
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify(result));
}
"""

    def job(args):
        seed, arena, mode = args
        raw = json.dumps(dict(board=board, initial=state, seed=seed, arena=arena, mode=mode),
                         allow_nan=False).encode()
        return json.loads(subprocess.check_output(cmd, cwd=ROOT, input=raw))

    jobs = [(seed, arena, mode) for seed, arena in zip((3130, 3151, 3163), ("lower","upper","side"))
            for mode in ("spark","sparkII","noCuriosity")]
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(job, jobs))
    if path.read_bytes() != original:
        raise ValueError("Seed changed")
    return results


if __name__ == "__main__":
    for row in compare():
        print(row["arena"], row["mode"], row["escaped"], row["stalls"], row["places"],
              round(row["travel"], 4), round(row["probeError"], 5))
