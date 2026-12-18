"""Offline local signal school and transport. No relation answers in the dialogue."""
import numpy as np
from mendel import chorus
from volumes.dialogue import Listener
from volumes.relation_relay import Wire


def equal_schools(train):
    """Use only the training pool to check three disjoint curricula before deployment."""
    from .relay_transfer import schools, develop
    target = develop(train)
    rng = np.random.default_rng(293)
    for attempt in range(32):
        order = np.arange(len(train)) if not attempt else rng.permutation(len(train))
        groups = [order[g] for g in schools(train[order])]
        if all(np.array_equal(develop(train[g]), target) for g in groups):
            return groups, attempt
    raise ValueError("No equivalent disjoint schools found within the calibration budget")


def cloud(seed):
    return Wire(chorus.grow(chorus.write(points=600, seed=seed, arms=["fixed"])))


def practice(wire, seed, back, compare=False):
    rng = np.random.default_rng([seed, 291])
    signals = rng.integers(2, size=(768, 12)).astype(bool)
    # Independent spontaneous disruptions during unsupervised practice.
    noise = rng.random((768, 12, 3)) < .22
    reads = sense(wire, signals, noise, 21)
    late = wire.send(signals ^ (rng.random(signals.shape) < .02), 22)
    moves = rng.integers(3, size=signals.shape)
    heard = reply(wire, back, signals, moves == 2, 23)
    result = (reads, late, moves, heard)
    if compare:
        cut = reply(wire, back, signals, np.zeros_like(moves, bool), 23)
        return result, (reads, late, moves, cut)
    return result


def sense(wire, packet, flips, trial, addresses=None):
    # Alternate polarity. A third, optional reference compares to the address clock.
    reference = np.arange(12) % 2 == 1
    drive = np.stack((packet, ~packet, packet ^ reference), axis=1)
    drive ^= flips.transpose(0, 2, 1)
    if addresses is not None:
        # Idle slots remain at the same physical low level for all rails.
        drive &= addresses[:, None, :]
    # Separate the third observation from a fault tied to a physical column.
    drive[:, 2] = np.roll(drive[:, 2], 1, axis=1)
    got = wire.send(drive.reshape(len(packet), -1), trial).reshape(drive.shape)
    got[:, 1] ^= True
    got[:, 2] = np.roll(got[:, 2], -1, axis=1) ^ reference
    return got.transpose(0, 2, 1)


def school(tissue, seed, examples, cost=.13, rails=3):
    listener = Listener(tissue, seed)
    reads, late, moves, heard = examples
    listener.practice(reads[:, :, :rails], late, moves, heard, cost)
    return listener


def request(listener, reads):
    listener.begin(len(reads))
    return listener.hear(reads)


def reply(forward, backward, packet, mask, trial, disturbance=None):
    # Fixed slots. Sender receives only the return waveform, never a truth or error mask.
    addresses = backward.send(mask, trial)
    if disturbance is None:
        disturbance = np.zeros((*packet.shape, 3), bool)
    return sense(forward, packet, disturbance, trial, addresses)
