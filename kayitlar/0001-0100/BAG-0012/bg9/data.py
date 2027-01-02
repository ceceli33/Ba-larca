"""BG8 training and examination data. Channel order is sound, image, text, place, affect."""
import numpy as np


NAMES = ("clean", "noise2", "noise4", "mask1", "mask7", "true1", "true7")
NOISE_SEED = 222006
MASK_SEED = 713006


def draw(r, n):
    """Use the BG6/BG7 sampling, normalization and rounding order."""
    x = r.standard_normal((n, 28))
    return np.rint(x * 120 / np.linalg.norm(x, axis=1, keepdims=True)).astype(np.int8)


def _check(x, n, shared=False):
    if x.shape != (n, 5, 28) or x.dtype != np.int8:
        raise ValueError(f"Expected int8[{n},5,28]")
    expected = (50, n, n, 40, n) if shared else (n,) * 5
    for c, count in enumerate(expected):
        if len(set(map(bytes, x[:, c]))) != count:
            raise ValueError(f"Unexpected number of distinct cues in channel {c}")
    if len(set(map(bytes, x))) != n:
        raise ValueError("Duplicate events")
    return x


def _shared(r):
    sounds = draw(r, 50)
    places = draw(r, 40)
    while True:
        valid = np.zeros((50, 40), dtype=bool)
        for row in valid:
            row[r.choice(40, size=20, replace=False)] = True
        if (valid.any(axis=0).all() and np.unique(valid, axis=0).shape[0] == 50
                and np.unique(valid, axis=1).shape[1] == 40):
            return sounds, places, valid


def shared_meta(seed):
    """Examiner only. Reproduce the BG7 vocabularies and recorded pair mask."""
    r = np.random.default_rng(seed)
    draw(r, 5000)
    return _shared(r)


def make(seed, mode="main"):
    """Reproduce a single BG7 block of 1,000 events."""
    if mode not in ("main", "new", "shared"):
        raise ValueError(f"Unknown world mode {mode!r}")
    r = np.random.default_rng(seed)
    x = draw(r, 5000).reshape(1000, 5, 28)
    if mode == "new":
        x = draw(r, 5000).reshape(1000, 5, 28)
    elif mode == "shared":
        sounds, places, valid = _shared(r)
        sound, place = np.nonzero(valid)
        x[:, 0] = sounds[sound]
        x[:, 3] = places[place]
        r.shuffle(x, axis=0)
    return _check(x, 1000, mode == "shared")


def events(seed):
    """Train on BG7 main followed by BG7 new, in their original order."""
    return _check(np.concatenate((make(seed), make(seed, "new"))), 2000)


def unseen(seed):
    """Draw held-out events from a separate RNG stream reserved for BG8."""
    r = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(8,)))
    return _check(draw(r, 10000).reshape(2000, 5, 28), 2000)


def channels():
    """Repeat the complete BG7 sequence of query channels for each block."""
    block = np.random.default_rng(5117317).permutation(np.tile(np.arange(5), 200))
    return np.tile(block, 2)


def damage(x, name):
    """Corrupt cues in a fresh array. The first 1,000 rows reproduce BG7.

    Severities share noise draws or coordinate rankings. In true masks the
    ranking excludes existing zeros, so exactly k nonzero bytes are removed.
    """
    if (not isinstance(x, np.ndarray) or x.dtype != np.int8
            or x.shape not in ((1000, 5, 28), (2000, 5, 28))):
        raise ValueError("Expected int8[N,5,28] with N equal to 1000 or 2000")
    if name not in NAMES:
        raise ValueError(f"Unknown corruption {name!r}")
    if name == "clean":
        return x.copy()

    k = int(name[-1])
    if name.startswith("noise"):
        z = np.random.default_rng(NOISE_SEED).standard_normal(x.shape)
        return np.clip(np.rint(x + z * k), -128, 127).astype(np.int8)

    priority = np.random.default_rng(MASK_SEED).random(x.shape)
    if name.startswith("true"):
        if np.any(np.count_nonzero(x, axis=2) < k):
            raise ValueError(f"Every cue must have at least {k} nonzero bytes")
        priority[x == 0] = np.inf
    ix = priority.argsort(axis=2)[:, :, :k]
    q = x.copy()
    np.put_along_axis(q, ix, 0, axis=2)
    return q
