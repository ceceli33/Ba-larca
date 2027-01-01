"""Bağlarca 8 yakın anı sınavı. Her i olayının eşi i + 1000 konumunda."""
import numpy as np

if __package__:
    from . import data
else:
    import data


def twins(seed):
    """İkinci binin yalnızca sesini ilk binin benzerleriyle değiştir."""
    x = data.events(seed)
    rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(8, 1)))
    sound = x[:1000, 0] + rng.normal(0, 4, size=(1000, 28))
    sound = sound * 120 / np.linalg.norm(sound, axis=1, keepdims=True)
    x[1000:, 0] = np.rint(sound).astype(np.int8)
    return data._check(x, 2000)


def close_queries(x):
    """Her sese bağımsız σ=2 gürültü ekle. Sabit akış sınavı tekrarlanabilir kılar."""
    if not isinstance(x, np.ndarray) or x.shape != (2000, 5, 28) or x.dtype != np.int8:
        raise ValueError("Expected int8[2000,5,28]")
    rng = np.random.default_rng(np.random.SeedSequence(data.NOISE_SEED, spawn_key=(8, 2)))
    sound = x[:, 0] + rng.normal(0, 2, size=(2000, 28))
    return np.clip(np.rint(sound), -128, 127).astype(np.int8)
