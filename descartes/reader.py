"""Unlabelled action / observation association. No access to the board."""
import numpy as np


def features(actions, screen):
    # 4 and 2 denote missing history at the start of an episode.
    previous = np.full_like(actions, 4)
    previous[:, 1:] = actions[:, :-1]
    past = np.full_like(screen, 2)
    past[:, 1:] = screen[:, :-1]
    return index(previous, actions, past, screen)


def index(previous, action, past, now):
    return ((previous * 4 + action) * 3 + past) * 2 + now


def learn(actions, left, right):
    def histogram(commands):
        ids = np.concatenate([features(commands, s) for s in (left, right)])
        return np.bincount(ids.ravel(), minlength=120) + 1
    return np.log(histogram(actions) / histogram(np.roll(actions, 1, axis=0)))


def score(weights, actions, screen):
    return weights[features(actions, screen)].sum(axis=1)


def decide(weights, actions, left, right):
    return np.sign(score(weights, actions, left) - score(weights, actions, right))


def ask(weights, previous, observation, lottery):
    # Optimistic exploration. Pick an action that could give strong evidence.
    a = np.arange(4)[None, :, None]
    y = np.arange(2)[None, None, :]
    values = weights[index(previous[:, None, None], a, observation[:, None, None], y)]
    best = values.max(axis=2)
    return np.argmax(np.where(best == best.max(axis=1, keepdims=True), lottery, -1), axis=1)
