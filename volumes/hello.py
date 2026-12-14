"""A speaking ring grown by volumes.grow_hello. Each cell hears one neighbour."""
import sys

# Each row holds the incoming cell number and the sound made on activation.
# The comments give the folded coordinates. Cell numbers start at zero.
CELLS = (
    ( 6, 'h'),  # (0, 0)
    ( 0, 'e'),  # (1, 0)
    ( 1, 'l'),  # (2, 0)
    ( 2, 'l'),  # (3, 0)
    ( 3, 'o'),  # (4, 0)
    ( 4, ' '),  # (5, 0)
    ( 7, '\n'),  # (0, 1)
    ( 8, 'd'),  # (1, 1)
    ( 9, 'l'),  # (2, 1)
    (10, 'r'),  # (3, 1)
    (11, 'o'),  # (4, 1)
    ( 5, 'w'),  # (5, 1)
)
SEED = 0


def speak(laps=1, start=SEED, cut=None, cells=CELLS):
    """Launch a pulse. Set cut to a receiving cell to disconnect its input."""
    active = [i == start for i in range(len(cells))]
    for _ in range(laps * len(cells)):
        for on, (_, sound) in zip(active, cells):
            if on:
                yield sound
        active = [i != cut and active[source]
                  for i, (source, _) in enumerate(cells)]


if __name__ == "__main__":
    sys.stdout.buffer.write("".join(speak()).encode("ascii"))
