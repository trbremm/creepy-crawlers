"""Offline local signal school and transport. No relation answers in the dialogue."""
import numpy as np
from mendel import chorus
from volumes.dialogue import Listener
from volumes.relation_relay import Wire


def cloud(seed):
    return Wire(chorus.grow(chorus.write(points=600, seed=seed, arms=["fixed"])))


def practice(wire, seed):
    rng = np.random.default_rng([seed, 291])
    signals = rng.integers(2, size=(768, 12)).astype(bool)
    # Independent spontaneous disruptions during unsupervised practice.
    noise = rng.random((768, 12, 3)) < .22
    reads = sense(wire, signals, noise, 21)
    late = wire.send(signals ^ (rng.random(signals.shape) < .02), 22)
    moves = rng.integers(3, size=signals.shape)
    return reads, late, moves


def sense(wire, packet, flips, trial, addresses=None):
    # Alternate polarity. A third, optional reference compares to the address clock.
    reference = np.arange(12) % 2 == 1
    drive = np.stack((packet, ~packet, packet ^ reference), axis=1)
    drive ^= flips.transpose(0, 2, 1)
    if addresses is not None:
        # Undriven slots remain at the same physical low level for all rails.
        drive &= addresses[:, None, :]
    got = wire.send(drive.reshape(len(packet), -1), trial).reshape(drive.shape)
    got[:, 1] ^= True
    got[:, 2] ^= reference
    return got.transpose(0, 2, 1)


def school(tissue, seed, examples, cost=.1, rails=3):
    listener = Listener(tissue, seed)
    reads, late, moves = examples
    listener.practice(reads[:, :, :rails], late, moves, cost)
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

