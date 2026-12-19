"""Paired synthetic exam for #842. Run python -B -m pandora.matched_return."""
import json
from time import monotonic

from .look_exam import transfer
from .seebug_look import SEEDS, digest, fork, genome, panel, run


def compare(body, seed):
    board = genome.grow(genome.write(body['gene'], seed, .1, True))
    schools = run(body, board, [
        dict(cases=panel(seed, 3100, sham, True), teach=True)
        for sham in (False, True)
    ])
    saved = schools[0]['state']
    useful, sham = (transfer(seed, flag) for flag in (False, True))
    jobs = [dict(saved=saved, cases=cases) for cases in (useful, sham)]
    jobs.extend(dict(saved=saved, cases=useful, cut=cut) for cut in ('late', 'stale'))
    jobs.extend(dict(saved=saved, cases=useful, forced=[take]*128) for take in (False, True))
    live, fake, cut, stale, never, always = [x['rows'] for x in run(body, board, jobs)]
    replay = run(body, board, jobs[:2])
    assert [r['rows'] for r in replay] == [live, fake]

    changed = flips = paid = lost = 0
    for i, (w, z, a, b) in enumerate(zip(useful, sham, live, fake, strict=True)):
        assert dict(w, markers=z['markers'], side=z['side']) == z
        assert w['markers'][0] == z['markers'][0]
        assert abs(w['markers'][1][1]) == abs(z['markers'][1][1])
        assert a == (always if a['look'] else never)[i]
        assert a['start'] == b['start'] and a['p'] == b['p']
        for twin in (b, cut[i], stale[i]):
            assert twin['eye'] == a['eye'] and twin['look'] == a['look']
            if a['look']:
                for key in ('requested', 'delivered', 'head'):
                    assert a['step'][key] == twin['step'][key]
        if w == z or not a['look']:
            assert a == b
        if a['look']:
            paid += 1
            changed += a['step']['second'] != b['step']['second']
            flips += a['report'] != b['report']
            lost += a['prior'] != w['truth'] == a['report'] != cut[i]['report']

    def score(rows):
        return dict(loss=round(sum(r['loss'] for r in rows), 4),
                    wrong=sum(r['report'] not in (2, w['truth']) for w, r in zip(useful, rows)),
                    abstain=sum(r['report'] == 2 for r in rows),
                    fixed=sum(w['fee'] == .05 and r['look'] and
                              r['prior'] != w['truth'] == r['report']
                              for w, r in zip(useful, rows)))
    return dict(seed=seed, checkpoint=digest(saved), pairs=len(live), paid=paid,
                changed=changed, report_changes=flips, lost_on_cut=lost,
                useful=score(live), sham=score(fake), never=score(never),
                traces=digest([live, fake]))


if __name__ == '__main__':
    start = monotonic()
    body, _ = fork()
    for seed in SEEDS:
        print(json.dumps(compare(body, seed)), flush=True)
    print('seconds', round(monotonic() - start, 2))
