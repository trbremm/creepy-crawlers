"""Replay the same opposition images across jittered lamina densities.

Run python -B vision/lamina_matched.py. Frozen visual column parts only.
The evaluator knows the figure position. No location or movement is learned here.
"""
import json

import numpy as np
import torch

import eye
import figure_probe
import lamina
import oppose
import stack


def direction(image, position, velocity):
    """Compare the nearest column with the original best of four offsets."""
    motion = oppose.lp(oppose.hand_emd(image)[:, 20:], 2)
    column = np.rint(position[:, 20:]).astype(int) % image.shape[-1]
    local = np.take_along_axis(motion, column[..., None], axis=-1)[..., 0]
    nearest = float((np.sign(local) == np.sign(velocity[:, None])).mean())
    return dict(nearest=round(nearest, 4), best=round(oppose.sign_acc(motion, position[:, 20:], velocity), 4))


@torch.no_grad()
def replay():
    torch.set_num_threads(1)
    rng = np.random.default_rng(413297)
    _, image, position = figure_probe.world(96, 140, rng, 'oppose', 2.0)
    velocity = figure_probe.LAST['vfig']
    frames = torch.from_numpy(image)

    def score(signal):
        return direction(signal, position, velocity)

    results = {'image': score(image), 'change': score(lamina.target(frames).numpy())}
    models = [('glam_s2', 2)] + [
        (f'glam_{code}_s{seed}', seed)
        for code in ('sharp', 'bp') for seed in (1, 2, 3)
    ]
    for density in (0.5, 1, 2, 3):
        row = {}
        for name, seed in models:
            layer = stack.Stack([eye.load(name, seed)], image.shape[-1], density,
                                np.random.default_rng(5), [False], jitter=True)
            state = layer.init(len(image))
            signals = []
            for frame in frames.unbind(1):
                output, state = layer.step(frame[..., None], state)
                signals.append(output[:, 0])
            row[name] = score(torch.stack(signals, 1).numpy())
        results[str(density)] = row
    return results


if __name__ == '__main__':
    print(json.dumps(replay(), indent=2))
