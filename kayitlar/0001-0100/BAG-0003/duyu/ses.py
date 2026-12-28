"""DK3-T04. FSDD için yalnız eğitim konuşmacılarından seçilen doğrusal rakam okuması."""
from itertools import product
import struct
import numpy as np

# Sıra, eğitim doğrularında eşitlik olursa ilk adayı seçer.
GRID = tuple(product((0., .5, 1.), (False, True), (1., .5), (0., .1, 1., 10.)))
CONTROL = (0., False, 1., 0.)
PRIMARY = 'speaker_cv'
BASELINE = 'simple_centroid'
HEADER = struct.Struct('<4sHHf')


def unit(x):
    return x/np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-10)


def center_one(x, fraction):
    # İlk 104 sütun sekiz zaman dilimi. Yalnız o kaydın ortalaması çıkarılır.
    x = np.asarray(x, dtype=float).copy()
    frames = x[:, :104].reshape(-1, 8, 13)
    frames -= fraction*frames.mean(1, keepdims=True)
    return x


def train(x, y, speakers, config):
    fraction, remove, power, penalty = config
    x = center_one(x, fraction)
    mu, sd = x.mean(0), x.std(0)
    sd = np.maximum(sd, max(.05*sd.max(), 1e-10))
    sd = sd**power
    z = np.clip((x-mu)/sd, -5, 5)
    # Yalnız eğitim konuşmacılarının ortalamaları arasındaki yönleri kaldır.
    if remove:
        means = np.array([z[speakers == s].mean(0) for s in np.unique(speakers)])
        _, sv, directions = np.linalg.svd(means-means.mean(0), full_matrices=False)
        directions = directions[sv > 1e-9]
        z -= (z@directions.T)@directions
    z = unit(z)
    if penalty == 0:
        weights = unit(np.array([z[y == d].mean(0) for d in range(10)])).T
    else:
        weights = z.T @ np.linalg.solve(z@z.T + penalty*np.eye(len(z)), np.eye(10)[y])
    if remove:
        # İzdüşüm matrisi sınıf ağırlıklarına katılır. Sorgu başına ek matris yok.
        weights -= directions.T@(directions@weights)
    return fraction, mu, sd, weights


def predict(model, x):
    fraction, mu, sd, weights = model
    z = np.clip((center_one(x, fraction)-mu)/sd, -5, 5)
    # Sorgunun tüm sınıf puanları aynı pozitif normu paylaşır.
    scores = np.round(z @ weights, 10)
    pred = scores.argmax(1)
    pred[(scores == scores.max(1, keepdims=True)).sum(1) != 1] = -1
    return pred


def pack(model):
    fraction, mu, sd, weights = model
    return HEADER.pack(b'VOC1', *weights.shape, fraction) + b''.join(
        np.asarray(v, dtype='<f4').tobytes() for v in (mu, sd, weights))


def unpack(buf):
    magic, d, k, fraction = HEADER.unpack_from(buf)
    if (magic, d, k) != (b'VOC1', 130, 10) or len(buf) != HEADER.size + 4*d*(2+k):
        raise ValueError('Bozuk ses modeli')
    values = np.frombuffer(buf, dtype='<f4', offset=HEADER.size).astype(float)
    return fraction, values[:d], values[d:d+d], values[d+d:].reshape(d, k)


def validate(x, y, speakers):
    x, y, speakers = np.asarray(x, float), np.asarray(y), np.asarray(speakers)
    if (x.shape != (len(y), 130) or y.shape != speakers.shape or y.ndim != 1
            or len(np.unique(speakers)) != 4 or not np.isfinite(x).all()
            or not np.isin(y, np.arange(10)).all()):
        raise ValueError('Dört konuşmacının etiketli 130 ölçüsü gerekli.')
    y = y.astype(np.int64)
    for s in np.unique(speakers):
        if len(np.unique(y[speakers == s])) != 10:
            raise ValueError('Her eğitim konuşmacısı için on rakam gerekli.')
    return x, y, speakers


def select(x, y, speakers):
    x, y, speakers = validate(x, y, speakers)
    people = np.unique(speakers)
    counts = np.zeros((len(GRID), len(people)), int)
    for col, person in enumerate(people):
        held = speakers == person
        for row, cfg in enumerate(GRID):
            fit = train(x[~held], y[~held], speakers[~held], cfg)
            labels = predict(unpack(pack(fit)), x[held])
            counts[row, col] = int((labels == y[held]).sum())
    return int(counts.sum(1).argmax()), counts


def apply(trainX, trainY, trainSpeakers, queryX):
    x, y, speakers = validate(trainX, trainY, trainSpeakers)
    q = np.asarray(queryX, float)
    if q.shape != (len(q), 130) or not np.isfinite(q).all():
        raise ValueError('Her sorgu için sonlu 130 ölçü gerekli.')
    idx, _ = select(x, y, speakers)
    return {name:predict(unpack(pack(train(x, y, speakers, cfg))), q)
            for name, cfg in [(BASELINE, CONTROL), (PRIMARY, GRID[idx])]}
