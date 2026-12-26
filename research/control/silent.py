"""Which polymers predict a signal away all by themselves? They answer when it changes, and go silent when it goes on as before."""

import numpy as np

from research.control.worlds import episode
from research.weights.weighted import weighted

DRAWS = 40
SEGMENTS, STEPS = 5, 800
SMALLEST, LARGEST = 0.3, 1.5
BEGINNING, END = 60, 24
ANSWERS, SILENT = 1e-3, 1e-6
FAR = 1e3


def share_silent(polymers, push, draws=DRAWS, seed=0):
    """(share, count) for each polymer. A draw gives it random weights with random signs. It counts if the readout stays within
    bounds and moves each time the signal changes. In what share of those is it silent at the end, every time?
    """
    bench, random = weighted(polymers), np.random.default_rng(seed)
    signal = episode(push, SEGMENTS, STEPS, random)[0]
    silent, count = np.zeros(len(bench), int), np.zeros(len(bench), int)
    for _ in range(draws):
        said = (
            bench.with_weights(_drawn(bench, random))
            .run(signal, np.zeros_like(signal))
            .reshape(len(bench), SEGMENTS, STEPS)
        )
        bounded = np.abs(said).max(axis=(1, 2)) < FAR
        answers = (np.abs(np.diff(said[:, :, :BEGINNING], axis=2)).max(axis=2) > ANSWERS).all(axis=1)
        quiet = np.abs(said[:, :, -END:]).max(axis=(1, 2)) < SILENT
        count += bounded & answers
        silent += bounded & answers & quiet
    return silent / np.maximum(count, 1), count


def _drawn(bench, random):
    size = np.exp(random.uniform(np.log(SMALLEST), np.log(LARGEST), bench.weights.shape))
    return np.where(bench.wires, size * random.choice([-1, 1], bench.weights.shape), bench.weights)
