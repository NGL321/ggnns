"""How many pieces of a dictionary it takes to rebuild a signal."""

import numpy as np

from research.wavelets.haar import basis

SIZE = 256
SHARE = 0.95  # of the signal's energy, after its average is taken out


def wavelets(size=SIZE):
    return basis(size)


def waves(size=SIZE):
    """What the eigenvectors of a ring look like: a sine and a cosine for every rhythm that fits."""
    time = np.arange(size)
    rows = [np.ones(size)]
    for rhythm in range(1, size // 2 + 1):
        rows.append(np.cos(2 * np.pi * rhythm * time / size))
        if rhythm < size / 2:
            rows.append(np.sin(2 * np.pi * rhythm * time / size))
    return np.array([row / np.linalg.norm(row) for row in rows])


def random_pieces(size=SIZE, seed=0):
    return np.linalg.qr(np.random.default_rng(seed).normal(size=(size, size)))[0]


DICTIONARIES = {"wavelets": wavelets, "waves": waves, "random": random_pieces}


def pieces_needed(signals, dictionary, share=SHARE):
    """For every signal: the smallest number of pieces that together carry this share of it."""
    centered = signals - signals.mean(axis=1, keepdims=True)
    energy = np.sort((centered @ dictionary.T) ** 2, axis=1)[:, ::-1]
    so_far = np.cumsum(energy, axis=1) / energy.sum(axis=1, keepdims=True)
    return 1 + (so_far < share).sum(axis=1)


def rebuilt(signal, dictionary, pieces):
    """The signal from its largest pieces."""
    amounts = dictionary @ signal
    small = np.argsort(-np.abs(amounts))[pieces:]
    amounts[small] = 0
    return dictionary.T @ amounts


def jumps(random, count=200, size=SIZE):
    """Constant, with six jumps at random places."""
    result = np.zeros((count, size))
    for row in result:
        for place in random.integers(1, size, 6):
            row[place:] += random.normal()
    return result


def swings(random, count=200, size=SIZE):
    """Three swings with random rhythms, sizes and starts."""
    time = np.arange(size)
    rhythm, start = random.uniform(0.02, 0.4, (count, 3, 1)), random.uniform(0, 1, (count, 3, 1))
    return (random.uniform(0.3, 1, (count, 3, 1)) * np.sin(2 * np.pi * (rhythm * time + start))).sum(axis=1)


def photo_lines(random, count=200, size=SIZE):
    """Lines of two photos that come with scikit-learn, in gray."""
    from sklearn.datasets import load_sample_images

    photos = [photo.mean(axis=2) for photo in load_sample_images().images]
    lines = []
    for number in range(count):
        photo = photos[number % 2]
        row, start = random.integers(photo.shape[0]), random.integers(photo.shape[1] - size)
        lines.append(photo[row, start : start + size])
    return np.array(lines)


def noise(random, count=200, size=SIZE):
    return random.normal(size=(count, size))


SIGNALS = {"jumps": jumps, "swings": swings, "photo lines": photo_lines, "noise": noise}


def table(seed=1):
    """{signal: {dictionary: median number of pieces}}"""
    result = {}
    for name, make in SIGNALS.items():
        signals = make(np.random.default_rng(seed))
        result[name] = {other: int(np.median(pieces_needed(signals, some()))) for other, some in DICTIONARIES.items()}
    return result
