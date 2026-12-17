"""Challenge the incidental midpoint match with fresh neutral streams."""
from pathlib import Path
from .inherited_skill import (
    anatomy, Unary, torch, inputs, field, develop, CHILDREN, json
)


def check():
    root = Path(__file__).resolve().parents[1]
    cards = json.loads((root/'pandora/results/growth/inherited-location.json').read_text())['cards']
    K, F, _, _ = anatomy()
    c = Unary(F)
    output = {}
    for seed, noise, train in [(4052, i, False) for i in (7801,7802,7803)] + [
        (4050, 7804, False), (4050, 7804, True), (4052, 7801, True)]:
        h = field(c, K, F, seed, cards)
        schedule = list(inputs(8400+noise, 8, False))
        label = f"{seed}-{noise}-" + ('experienced' if train else 'neutral')
        output[label] = develop(h, CHILDREN, schedule, noise, location=True,
                                probe=92370, train=train)
    return output


if __name__ == '__main__':
    torch.set_num_threads(1)
    with torch.no_grad():
        print(json.dumps(check(), allow_nan=False))
