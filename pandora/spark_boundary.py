"""Run #611 without editing or invalidating the archived Spark II fixture."""
import argparse
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from .spark_ii import ROOT, command, gene, load

HOME = ROOT / "frankenbolt-spark-ii"


def edit(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def worker(folder):
    # Compile private copies beside the original directories. Keep the paired
    # room, transport, restart, evaluator and network guard in use verbatim.
    volume = (ROOT / "volumes/spark_ii.mjs").read_text()
    volume = edit(volume, "./spark_episodic", "../volumes/spark_episodic")
    volume = edit(volume, "const current=at(x,y);",
                  "const current=cut.departure && length>0 ? at(...before) : at(x,y);")
    volume = edit(volume, "const heading=trace.heading;",
                  "cut.inspect?.(p,o,trace); const heading=trace.heading;")
    trial = (ROOT / "pandora/spark_ii.mjs").read_text()
    trial = edit(trial, "../volumes/spark_ii", "./volume")
    trial = edit(trial, 'arena="lower"', 'arena="lower",study')
    trial = edit(trial, "function trial(", "function* trial(")
    trial = edit(trial, "const cut=cuts[mode]", "const cut=study.cut")
    trial = edit(trial, "const o=b.sense(p,cut),[motor,angle]=command(o);", """
    const o=b.sense(p,cut),[requested,angle]=command(o);
    const motor=yield {requested,brake:!!o.actions.brake[0]};
    study.apply(i,requested,xy,twin.snapshot().robot.velocity,p,motor);
    """)
    trial = edit(trial, "const d=norm", "study.end(twin.snapshot().robot.position); const d=norm")
    cmd = command()
    for name, body in [('volume', volume), ('trial', trial),
                       ('study', (ROOT / 'pandora/spark_boundary.mjs').read_text())]:
        path = folder / (name + '.mjs')
        path.write_text(body, encoding='utf8')
        cmd.insert(2, '--allow-fs-read=' + path.relative_to(ROOT).as_posix())
    prefix = cmd[-1].split('import {trial,check}')[0]
    cmd[-1] = edit(prefix, "./volumes/spark_ii.mjs", f"./{folder.name}/volume.mjs") + f"""
import {{study}} from './{folder.name}/study.mjs';
for await(const line of createInterface({{input:process.stdin}})){{
  const result=study(grow,JSON.parse(line));
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify(result));
}}
"""
    return cmd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='compare with saved rows without writing')
    args = parser.parse_args()
    card = load(HOME / "paired/genome.json")
    assert card == gene.write()
    board = gene.grow(card)
    jobs = [dict(seed=r['seed'], arena=r['arena'], trace=r['trace'], probe=r['probe'])
            for file in ('trials', 'transfer') for r in load(HOME / f"paired/{file}.json")
            if r['mode'] == 'sparkII']
    assert len(jobs) == 12
    jobs.extend(dict(seed=s, arena=a) for s in range(61101, 61113)
                for a in ('lower', 'upper', 'side', 'open'))
    with TemporaryDirectory(dir=ROOT, prefix="boundary_") as tmp:
        cmd = worker(Path(tmp))

        def run(job):
            raw = json.dumps(dict(board=board, **job)).encode()
            return json.loads(subprocess.check_output(cmd, cwd=ROOT, input=raw))

        with ThreadPoolExecutor(max_workers=4) as pool:
            rows = list(pool.map(run, jobs))
    path = HOME / "boundary.json"
    if args.check:
        if load(path) != rows:
            raise ValueError("Boundary replay mismatch")
    else:
        path.write_text(json.dumps(rows, indent=2)+'\n', encoding='utf8')


if __name__ == '__main__':
    main()
