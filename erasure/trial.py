"""Run python -m erasure.trial. Only this evaluator uses the prior school."""
import json
from pathlib import Path
import subprocess
from playground.highlife.train import Y, PATCHES, HERE, fit, np
from playground.highlife.swaps import infer
from .projection import learn, predict

OUT = Path(__file__).parent


def teach(x, seen, labels):
    model = learn(x[seen], labels)
    guesses = predict(model, x)
    guesses[seen] = labels
    return model[0].tolist(), guesses


def controls(seen, test):
    rng = np.random.default_rng(409)
    perm = rng.permutation(9)
    w, pred = teach(PATCHES[:, perm], seen, Y[seen])
    signed = np.array([-1, 1, 0, 1, 0, -1, 0, 1, 0])
    task = np.where(PATCHES @ signed == 1, 1, -1)
    shuffled = task.copy()
    for n in range(10):
        ids = seen[PATCHES[seen].sum(axis=1) == n]
        shuffled[ids] = rng.permutation(task[ids])
    results = dict(permutation=perm.tolist(), learned=w,
                   permuted_errors=int((pred[test] != Y[test]).sum()))
    for name, labels in [('signed', task), ('shuffled', shuffled)]:
        weights, got = teach(PATCHES, seen, labels[seen])
        results[name] = dict(weights=weights, errors=int((got[test] != task[test]).sum()))
    # Change just one hidden label. A second fit sees the exception.
    witness = next(i for i in test if pred[i] == Y[i])
    other = Y.copy()
    other[witness] *= -1
    assert np.array_equal(other[seen], Y[seen])
    reveal = np.append(seen, witness)
    model = learn(PATCHES[reveal], other[reveal])
    after = predict(model, PATCHES)
    rest = test[test != witness]
    results['exception'] = dict(index=int(witness), hidden_prediction=int(pred[witness]),
                                target=int(other[witness]), after_reveal=int(after[witness]),
                                other_errors=int((after[rest] != other[rest]).sum()))
    return results


def run():
    observed = json.loads((OUT/'examples.json').read_text())
    original = np.random.default_rng(20261217).permutation(512)[:384]
    assert observed == {str(i): int(Y[i]) for i in original}
    x = {}
    for seed in (11,29,47):
        data = json.loads(subprocess.check_output(['node', HERE/'bench.cjs', 'grow', str(seed)]))
        x[seed] = np.c_[data['x'], np.ones(512)]
    rows = []
    for split in range(20261217, 20261228):
        seen, test = np.split(np.random.default_rng(split).permutation(512), [384])
        weights, labels = teach(PATCHES, seen, Y[seen])
        _, baseline = infer(dict(zip(map(int, seen), map(int, Y[seen]))))
        old = np.array([baseline.get(i, 0) for i in range(512)])
        row = dict(split=split, weights=weights, abstain=test[labels[test]==0].tolist(),
                   wrong=test[labels[test]*Y[test]<0].tolist(), models={})
        if split == 20261217:
            row['controls'] = controls(seen, test)
        for seed, features in x.items():
            errors = {}
            for name, data in [('projection', labels), ('swaps', old)]:
                ids = np.flatnonzero(data)
                reader, *_ = fit(features[ids], data[ids])
                errors[name] = int(((features[test] @ reader > 0) != (Y[test]>0)).sum())
                if name == 'projection' and split == 20261217 and seed == 11:
                    row['full_errors'] = int(((features @ reader > 0) != (Y>0)).sum())
            row['models'][seed] = errors
        print(split, weights, row['abstain'], row['wrong'], row['models'])
        rows.append(row)
    (OUT/'results.json').write_text(json.dumps(rows, indent=2)+'\n', encoding='utf8')
    print(rows[0]['controls'])


if __name__ == '__main__':
    run()
