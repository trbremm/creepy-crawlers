"""Independent finite-channel audit of the relay. No volume training on evaluation answers."""
import json
import numpy as np
from pandora.relation_relay import sample, examine
from pandora.relay_transfer import schools
from volumes.relation_relay import Field, develop


def check():
    train, test = sample(74)
    a, b, c = schools(train)
    fields = [develop(train[s]) for s in (a,b,c)]
    assert np.array_equal(fields[0], fields[1]) and np.array_equal(fields[1], fields[2])
    # Full domain audit, includes training data. No held-out claim here.
    worlds = np.vstack((test, train))
    words = {}
    for y in worlds:
        sender, asks = examine(fields[0], y.__getitem__)
        assert set(asks).isdisjoint((5,7,9,11))
        packet = sender.emit()
        receiver = Field(fields[1]).receive(packet)
        assert np.array_equal(receiver.read(), y)
        assert np.array_equal(receiver.emit(), packet)
        words[tuple(packet)] = y
    assert len(words) == len(worlds) == 1728
    # Look up only in this evaluator. Receiver has just its learned contacts.
    changes = silent = local = 0
    for p, y in words.items():
        for i in range(len(p)):
            damaged = list(p)
            damaged[i] = not damaged[i]
            z = Field(fields[2]).receive(damaged).read()
            if np.array_equal(z, y):
                continue
            changes += 1
            if tuple(damaged) in words:
                silent += 1
                local += int(np.array_equal(z[[5,7,9,11]], y[[5,7,9,11]]))
    # Contradict a sampled view and withhold a distinguishing view.
    f = Field(fields[0])
    f.observe(0, 2)
    assert f.focus() is not None
    f.observe(0, 3)
    assert not f.live[0].any() and f.focus() is None
    try:
        f.emit()
    except ValueError:
        pass
    else:
        raise AssertionError("contradiction emitted")
    return dict(words=len(words), ten_bit_prefixes=len({p[:10] for p in words}),
                flips=12*len(words), changed=changes, canonical_wrong=silent,
                canonical_wrong_missed_by_four=local)


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
