"""Train small networks to predict a signal, and look for the signal's own rhythms in their eigenvalues.

Needs JAX. `python -m research.wavelets.predict` writes tables/prediction.json (a few minutes).
"""

import json
from functools import partial

import jax
import jax.numpy as jnp
import numpy as np

from research.wavelets.write_tables import TABLES

NEURONS, STEPS, BATCH = 16, 80, 64
START = 20  # the first steps don't count, since nothing is known yet
NOISE = 0.05
FIRST, SECOND = (0.05, 0.13, 0.21), (0.08, 0.17, 0.31)  # turns per step
CUED = (0.06, 0.17)  # the rhythm while the cue is off, and while it's on


def swings(key, rhythms):
    """(signals [batch, step], cues that are never on). Sizes and starts are random."""
    sizes, starts, noise = jax.random.split(key, 3)
    size = jax.random.uniform(sizes, (BATCH, len(rhythms), 1), minval=0.5, maxval=1)
    start = jax.random.uniform(starts, (BATCH, len(rhythms), 1))
    signal = (size * jnp.sin(2 * jnp.pi * (jnp.array(rhythms)[:, None] * jnp.arange(STEPS + 1) + start))).sum(axis=1)
    return signal + NOISE * jax.random.normal(noise, signal.shape), jnp.zeros((BATCH, STEPS + 1))


def cued_swings(key, rhythms=CUED):
    """One swing whose rhythm depends on a cue. The cue changes at random, about every 12 steps, and the swing goes on."""
    flips, starts, noise = jax.random.split(key, 3)
    cues = jnp.cumsum(jax.random.uniform(flips, (BATCH, STEPS + 1)) < 1 / 12, axis=1) % 2
    turns = jnp.where(cues == 1, rhythms[1], rhythms[0])
    angle = jnp.concatenate([jnp.zeros((BATCH, 1)), jnp.cumsum(turns, axis=1)[:, :-1]], axis=1)
    signal = jnp.sin(2 * jnp.pi * (angle + jax.random.uniform(starts, (BATCH, 1))))
    return signal + NOISE * jax.random.normal(noise, signal.shape), cues.astype(float)


def new_network(key):
    keys = jax.random.split(key, 3)
    return {
        "wires": 0.6 * jnp.linalg.qr(jax.random.normal(keys[0], (NEURONS, NEURONS)))[0],
        "ears": 0.3 * jax.random.normal(keys[1], (NEURONS, 2)),
        "mouth": 0.3 * jax.random.normal(keys[2], (NEURONS,)),
    }


def predictions(network, signal, cue, switches):
    """What it says about each next step. With `switches`, half of the neurons are shut while the cue is off, and the
    other half while it's on. Everything else is linear."""

    def step(values, heard):
        now, on = heard
        values = network["wires"] @ values + network["ears"] @ jnp.array([now, on])
        if switches:
            values = values * jnp.where(jnp.arange(NEURONS) < NEURONS // 2, on, 1 - on)
        return values, network["mouth"] @ values

    return jax.lax.scan(step, jnp.zeros(NEURONS), (signal[:-1], cue[:-1]))[1]


def error(network, signals, cues, switches):
    """Mean squared error, as a share of what the signal varies."""
    said = jax.vmap(lambda signal, cue: predictions(network, signal, cue, switches))(signals, cues)
    missed = (said - signals[:, 1:])[:, START:]
    return (missed**2).mean() / signals.var()


@partial(jax.jit, static_argnums=(3, 4))
def learn(network, memory, key, make, switches, rate):
    """One step of Adam on new signals."""
    count, mean, square = memory
    loss, slopes = jax.value_and_grad(error)(network, *make(key), switches)
    size = jnp.sqrt(sum((one**2).sum() for one in jax.tree.leaves(slopes)))
    slopes = jax.tree.map(lambda one: one * jnp.minimum(1, 1 / size), slopes)
    mean = jax.tree.map(lambda old, new: 0.9 * old + 0.1 * new, mean, slopes)
    square = jax.tree.map(lambda old, new: 0.999 * old + 0.001 * new**2, square, slopes)
    scale = jnp.sqrt(1 - 0.999 ** (count + 1)) / (1 - 0.9 ** (count + 1))
    network = jax.tree.map(lambda one, m, s: one - rate * scale * m / (jnp.sqrt(s) + 1e-8), network, mean, square)
    return network, (count + 1, mean, square), loss


def alone(network):
    """The wires between its neurons."""
    return np.array(network["wires"])


def listening_to_itself(network, on=None):
    """The wires if its own prediction takes the place of the signal. With switches, `on` picks the frame."""
    wires = alone(network) + np.outer(network["ears"][:, 0], network["mouth"])
    if on is None:
        return wires
    return wires * np.where(np.arange(NEURONS) < NEURONS // 2, on, 1 - on)[:, None]


def rhythms_of(matrix):
    return [[round(float(value.real), 4), round(float(value.imag), 4)] for value in np.linalg.eigvals(matrix)]


def distance(matrix, rhythms):
    """How far the signal's own eigenvalues are from the closest ones of the matrix, at worst."""
    values = np.linalg.eigvals(matrix)
    return max(float(np.abs(values - np.exp(2j * np.pi * rhythm)).min()) for rhythm in rhythms)


def train(make, switches=False, network=None, rounds=6000, every=200, seed=0, rate=3e-3, watch=None):
    key = jax.random.PRNGKey(seed)
    network = network or new_network(jax.random.fold_in(key, 1))
    nothing = jax.tree.map(jnp.zeros_like, network)
    memory, history = (0, nothing, nothing), []
    for round_ in range(rounds + 1):
        if watch and round_ % every == 0:
            history.append(watch(network))
        slower = rate * (0.1 if round_ > 0.75 * rounds else 1)
        network, memory, _ = learn(network, memory, jax.random.fold_in(key, 100 + round_), make, switches, slower)
    return network, history


def test_error(network, make, switches=False, seed=99):
    errors = [float(error(network, *make(jax.random.PRNGKey(seed + number)), switches)) for number in range(8)]
    return float(np.mean(errors))


def floor(make, seed=99):
    """The noise alone, which nobody can predict."""
    return float(np.mean([NOISE**2 / make(jax.random.PRNGKey(seed + number))[0].var() for number in range(8)]))


def same_eigenvalues_other_patterns(network, seed=5):
    """Turns the wires into others with exactly the same eigenvalues. What comes in and goes out stays."""
    turn, _ = np.linalg.qr(np.random.default_rng(seed).normal(size=(NEURONS, NEURONS)))
    return network | {"wires": jnp.array(turn @ alone(network) @ turn.T)}


def carry_on(network, rhythms, heard=40, steps=100, seed=3):
    """(the signal without noise, what the network says if it only hears itself after `heard` steps)."""
    random = np.random.default_rng(seed)
    size, start = random.uniform(0.5, 1, len(rhythms)), random.uniform(size=len(rhythms))
    time = np.arange(steps + 1)
    signal = (size[:, None] * np.sin(2 * np.pi * (np.array(rhythms)[:, None] * time + start[:, None]))).sum(axis=0)
    values, said = np.zeros(NEURONS), [0.0]
    for step in range(steps):
        now = signal[step] if step < heard else said[-1]
        values = alone(network) @ values + np.array(network["ears"])[:, 0] * now
        said.append(float(np.array(network["mouth"]) @ values))
    return signal.round(3).tolist(), np.round(said, 3).tolist()


def snapshot(make, network):
    return {
        "error": round(test_error(network, make), 5),
        "alone": rhythms_of(alone(network)),
        "loop": rhythms_of(listening_to_itself(network)),
    }


def study():
    result = {}
    first, second = partial(swings, rhythms=FIRST), partial(swings, rhythms=SECOND)
    network, history = train(first, watch=partial(snapshot, first))
    result["first"] = {
        "rhythms": FIRST,
        "history": history,
        "noise": floor(first),
        "carries on": carry_on(network, FIRST),
        "distance alone": distance(alone(network), FIRST),
        "distance in the loop": distance(listening_to_itself(network), FIRST),
        "error with other patterns": test_error(same_eigenvalues_other_patterns(network), first),
        "error on the second signal": test_error(network, second),
    }
    network, history = train(second, network=network, watch=partial(snapshot, second), seed=1)
    result["second"] = {
        "rhythms": SECOND,
        "history": history,
        "noise": floor(second),
        "carries on": carry_on(network, SECOND),
        "distance alone": distance(alone(network), SECOND),
        "distance in the loop": distance(listening_to_itself(network), SECOND),
        "distance to the first signal": distance(listening_to_itself(network), FIRST),
    }
    linear, _ = train(cued_swings, seed=2)
    switched, _ = train(cued_swings, switches=True, seed=2)
    result["cued"] = {
        "rhythms": CUED,
        "noise": floor(cued_swings),
        "error without switches": test_error(linear, cued_swings),
        "error with switches": test_error(switched, cued_swings, switches=True),
        "loop without switches": rhythms_of(listening_to_itself(linear)),
        "loop, cue off": rhythms_of(listening_to_itself(switched, 0)),
        "loop, cue on": rhythms_of(listening_to_itself(switched, 1)),
        "distance, cue off": distance(listening_to_itself(switched, 0), CUED[:1]),
        "distance, cue on": distance(listening_to_itself(switched, 1), CUED[1:]),
        "distance without switches": distance(listening_to_itself(linear), CUED),
    }
    return result


if __name__ == "__main__":
    TABLES.mkdir(exist_ok=True)
    (TABLES / "prediction.json").write_text(json.dumps(study(), indent=1), encoding="utf-8")
