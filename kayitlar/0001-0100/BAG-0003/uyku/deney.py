"""DK3-T06 ve T07. İki yönlü, yarışmalı, çevrimiçi duyusal bağlantı deneyi."""
from pathlib import Path
import argparse
import json
import struct

import numpy as np

K, D = 16, 32
GAP = 3
METHODS = ("select", "one", "no_recall", "overwrite", "pool", "exact")
CASES = ("return", "stay", "fake2", "fake6", "novel", "partial", "no_pairs", "shuffled")
SEEDS = range(16101, 16109)   # İlk inceleme.
CHECK = range(16201, 16209)  # Aynı kurallar ile ayrı denetim.
LOCAL_METHODS = ("select", "one", "overwrite", "local", "local_off")
LOCAL_CASES = ("return", "partial", "stay", "fake2", "fake6", "novel")
LOCAL_SEEDS = range(16301, 16309)
HEAD = struct.Struct("<4sBBBB")


def image(bits, r):
    # Her ölçümde ışık ve piksel gürültülerini yeniden üret.
    means = 128 + 44 * bits.astype(float) + r.normal(0, 18, bits.shape)
    frame = means.reshape(-1, 4, 1, 8, 1) + r.normal(0, 16, (len(bits), 4, 4, 8, 4))
    gray = np.clip(np.rint(frame), 0, 255).astype("u1").reshape(-1, 16, 32)
    features = gray.reshape(-1, 4, 4, 8, 4).mean((2, 4)).reshape(-1, D)
    return np.where(features >= 128, 1, -1).astype("i1")


def audio(bits, r):
    # 16 kHz, 64 ms PCM16. Sabit 32 frekanstaki genlikler ölçülür.
    k = np.arange(8, 512, 16)
    amplitude = 750 + 400 * bits.astype(float) + r.normal(0, 162, bits.shape)
    wave = np.zeros((len(bits), 513), complex)
    wave[:, k] = 512 * amplitude * np.exp(2j*np.pi*r.random(bits.shape))
    x = np.fft.irfft(wave)
    pcm = np.clip(np.rint(x + r.normal(0, 360, x.shape)), -32768, 32767).astype("<i2")
    mag = abs(np.fft.rfft(pcm)[:, k])/512
    return np.where(mag >= 750, 1, -1).astype("i1")


class Competition:
    """İki duyu için K'şar birim. Giriş prototipi kazanan nöronun bağlantılarında birikir."""
    def __init__(self):
        self.w = np.zeros((2, K, D), "i1")
        self.n = np.zeros((2, K), "u1")

    def winners(self, m, x, train=False):
        n, w = self.n[m], self.w[m]
        proto = np.where(w >= 0, 1, -1).astype("i1")
        distance = (D - x @ proto.T) // 2
        distance[:, n == 0] = D + 1
        idx = distance.argmin(1)
        best = distance.min(1)
        reject = (best > 5) | ((distance == best[:, None]).sum(1) > 1)
        idx[reject] = -1
        if train:
            assert len(x) == 1
            j = int(idx[0])
            if j == -1 and not n.all() and best[0] > 5:
                j = int(np.flatnonzero(n == 0)[0])
                idx[0] = j
            if j != -1:
                n[j] = min(255, int(n[j])+1)
                w[j] = np.clip(w[j] + x[0], -31, 31)
        return idx


class Synapses:
    """İki yarışmalı katman arasındaki bağlar ve yakın çelişki kuyruğu."""
    def __init__(self, method):
        self.method = method
        self.links = np.zeros((2, K, K), "u1")
        self.on = 0
        self.pending = np.zeros((GAP, 2), "u1")
        self.count = 0
        self.wakes = 0  # Yalnız değerlendirme, kararda kullanılmaz.

    def observe(self, i, j):
        if i < 0 or j < 0:
            return
        active = self.links[self.on]
        if self.method == "overwrite":
            active[i, :] = 0
            active[:, j] = 0
            active[i, j] = 1
            return
        clash = not active[i, j] and (active[i].any() or active[:, j].any())
        if clash:
            self.pending[self.count] = (i, j)
            self.count += 1
            if self.count < (1 if self.method == "one" else GAP):
                return
            self.on ^= 1
            other = self.links[self.on]
            evidence = self.pending[:self.count]
            support = (other[evidence[:, 0], evidence[:, 1]] > 0).sum()
            if self.method == "no_recall" or 2*support <= self.count:
                other.fill(0)
            else:
                self.wakes += 1
            for a, b in evidence:
                other[a, b] = min(255, 1+int(other[a, b]))
        else:
            active[i, j] = min(255, 1+int(active[i, j]))
        self.count = 0
        self.pending.fill(0)

    def targets(self, m, units):
        weights = self.links[self.on] if self.method != "pool" else self.links.sum(axis=0)
        values = (weights if m == 0 else weights.T)[units]
        top = values.max(1)
        absent = (units < 0) | (top == 0) | ((values == top[:, None]).sum(1) != 1)
        return np.where(absent, -1, values.argmax(1))

    def encode(self, neurons):
        return (HEAD.pack(b"B3S1", K, D, self.on, self.count) + neurons.w.tobytes()
                + neurons.n.tobytes() + self.links.tobytes() + self.pending.tobytes())

    @classmethod
    def decode(cls, method, payload):
        obj, neurons = cls(method), Competition()
        magic, k, d, obj.on, obj.count = HEAD.unpack_from(payload)
        assert (magic, k, d) == (b"B3S1", K, D)
        start = HEAD.size
        for arr in (neurons.w, neurons.n, obj.links, obj.pending):
            arr[:] = np.frombuffer(payload, arr.dtype, arr.size, start).reshape(arr.shape)
            start += arr.nbytes
        assert start == len(payload) and obj.encode(neurons) == payload
        return obj, neurons


class Local(Synapses):
    """Yalnız değişen kenarın iki ucunu güncelle. Serbest kalan komşuları sınayabilirsin."""
    def observe(self, i, j):
        if i < 0 or j < 0:
            return
        a, archive = self.links
        if a[i, j]:
            a[i, j] = min(255, 1+int(a[i, j]))
            return
        prior = int(archive[i, j])
        archive[i, j] = 0
        freed = np.flatnonzero(a[:, j])
        vacant = np.flatnonzero(a[i, :])
        # Sadece yeni gözlemle çelişen eski iki kenarı ayır.
        for old in freed:
            archive[old, j] = a[old, j]
            a[old, j] = 0
        for old in vacant:
            archive[i, old] = a[i, old]
            a[i, old] = 0
        a[i, j] = min(255, prior+1)
        if self.method == "local" and prior:
            # Yeni gözlem önceki bir çiftle eşleştiyse, onun serbest bıraktığı
            # uçlarda seçenekleri araştır. İki uçta da tek aday olması gerekir.
            free_in, free_out = ~a.any(axis=1), ~a.any(axis=0)
            candidates = (archive > 0) & free_in[:, None] & free_out[None, :]
            near = np.zeros((K, K), bool)
            near[freed, :] = True
            near[:, vacant] = True
            valid = candidates & near & (candidates.sum(0)==1)[None, :] & (candidates.sum(1)==1)[:, None]
            a[valid] = archive[valid]
            archive[valid] = 0
            self.wakes += int(valid.sum())
        # En fazla 16 uyuyan ve 16 etkin kenar. En zayıfın ilk adresi ayrılır.
        while np.count_nonzero(archive) > K:
            archive.flat[np.where(archive > 0, archive.astype('i2'), 256).argmin()] = 0
        assert max(a.astype(bool).sum(0)) <= 1 and max(a.astype(bool).sum(1)) <= 1
        assert not (a.astype(bool) & archive.astype(bool)).any()


def make(seed):
    r = np.random.default_rng(seed)
    # Biçim, ses ve geçiş kuralları yalnızca dünyaya aittir.
    templates = r.choice(np.array([-1, 1], "i1"), size=(2, K, D))
    for m in (0, 1):
        assert len(np.unique(templates[m], axis=0)) == K
    order = r.permutation(K)
    b = np.roll(order, 1)
    half = b.copy()
    half[:8] = np.roll(b[:8], -1)
    assert (half == b).sum() == 8 and (half == order).sum() == 7
    perm = np.array([order, b, np.roll(order, 2), half])
    lengths = [int(r.integers(124, 161)), int(r.integers(124, 161)), 128]
    n = sum(lengths)
    indices = r.integers(K, size=(3, n))
    tr = indices[0]
    # Eşli öğrenme görüntüleri ve sesleri başka örneklerdir. Sorgulara geri bildirim yok.
    tx = image(templates[0, tr], r)
    # Kollar aynı ses gürültüsünü kullanır.
    sr = int(r.integers(1 << 30))
    bank = [audio(templates[1, p[tr]], np.random.default_rng(sr)) for p in perm]
    views = []
    for m, sensor in enumerate([image, audio]):
        old = templates[m, indices[m+1]]
        new = r.choice(np.array([-1, 1], "i1"), size=old.shape)
        near = old.copy()
        near[np.arange(n), r.integers(D, size=n)] *= -1
        views.append(sensor(np.stack([old, new, near], axis=1).reshape(-1, D), r).reshape(n, 3, D))
    # Duyuların aynı tur içindeki bağını koparma denetimi.
    unpaired = [r.permutation(x) for x in np.split(np.arange(n), [lengths[0], n - lengths[2]])]
    return templates, perm, lengths, indices, tx, bank, views, np.concatenate(unpaired)


def run(env, case, methods):
    codes, maps, (na, nb, nc), idx, tx, bank, views, exchange = env
    neurons = Competition()
    models = [(Local if m.startswith("local") else Synapses)(m) for m in methods]
    # İndisler sırayla iki yön, üç tip, dört durum.
    acc = np.zeros((len(models), 2, nc, 4), dtype="i2")
    n0 = na + nb
    wakes = None
    prefix = None
    proto = None
    for t in range(n0+nc):
        u = t - n0
        # Dünya kuralları. Öğrenci bu durumları almaz.
        observed = expected = 0 if t < na else 1
        if u >= 0:
            if case in ("return", "no_pairs", "shuffled"):
                observed = expected = 0
            if case in ("fake2", "fake6") and u < int(case[-1]):
                observed = 0
            if case == "novel":
                observed = expected = 2
            if u == 0:
                prefix = models[0].encode(neurons)
                wakes = [a.wakes for a in models]
                proto = [int((a.links > 0).sum()) for a in models]
            if case == "partial":
                observed = expected = 3
            for m in (0, 1):
                # Önce sorgu. Doğru hedef seçilmiş işlemlere verilmeden puanlanır.
                units = neurons.winners(m, views[m][t])
                predictions = [model.targets(m, units) for model in models]
                # Son kopyada tanıma eşiğini yalnız sorguda sıfıra indir.
                if "exact" in methods:
                    proto_key = np.where(neurons.w[m,units] >= 0, 1, -1)
                    predictions[methods.index("exact")][(proto_key != views[m][t]).any(1)] = -1
                target = (maps[expected] if m == 0 else np.argsort(maps[expected]))[idx[m+1,t]]
                desired = codes[1-m, target]
                for j, (old, new, near) in enumerate(predictions):
                    if old >= 0:
                        recalled = np.where(neurons.w[1-m, old] >= 0, 1, -1)
                        acc[j, m, u, int(not np.array_equal(recalled, desired))] = 1
                    acc[j, m, u, 2:] = (new >= 0, near >= 0)
        if case == "no_pairs" and u >= 0:
            continue
        i = neurons.winners(0, tx[t:t+1], True)[0]
        at = int(exchange[t]) if case == "shuffled" else t
        j = neurons.winners(1, bank[observed][at:at+1], True)[0]
        for model in models:
            model.observe(i, j)
    if "pool" in methods:
        assert models[0].encode(neurons) == models[methods.index("pool")].encode(neurons)
        assert models[0].encode(neurons) == models[methods.index("exact")].encode(neurons)
    if "local_off" in methods:
        assert np.array_equal(acc[methods.index("local_off")], acc[methods.index("overwrite")])
    for model in models:
        payload = model.encode(neurons)
        copy, ncopy = type(model).decode(model.method, payload)
        assert copy.encode(ncopy) == payload
    reports = {}
    for j,m in enumerate(methods):
        reports[m] = {"all":acc[j].sum(axis=1).tolist(), "first16":acc[j,:,:16].sum(axis=1).tolist(),
                      "wake":models[j].wakes - wakes[j], "edges_before":proto[j]}
    return reports, prefix


def counts(z, n):
    right, wrong, new, near = map(int,z)
    return dict(n=n, right=right, wrong=wrong, reject=n-right-wrong,
                false_new=new, false_one_bit=near, pass_ordinary=right >= .9*n and new <= .05*n,
                pass_near=right >= .9*n and near <= .05*n)


def evaluate(seeds, methods=METHODS, branches=CASES):
    rows = []
    for seed in seeds:
        env = make(seed)
        results = {}
        prior = None
        for case in branches:
            summary, prefix = run(env, case, methods)
            if prior is None:
                prior = prefix
            if case != "shuffled":
                assert prior == prefix
            results[case] = summary
        rows.append(dict(seed=seed, lengths=env[2], results=results))
    summary = {}
    for case in rows[0]["results"]:
        summary[case] = {}
        for model in methods:
            rr=[d["results"][case][model] for d in rows]
            total=dict(wakes=sum(x['wake'] for x in rr),
                       edges_before=sum(x['edges_before'] for x in rr))
            for window,n in [('all',128), ('first16',16)]:
                raw=np.array([x[window] for x in rr]).sum(0)
                total[window]=[counts(z,n*len(rows)) for z in raw]
            summary[case][model]=total
    return dict(directions=['image_to_audio','audio_to_image'], state_bytes=len(prior),
             row_fields=['right','wrong','false_new','false_one_bit'], summary=summary, rows=rows)


def main(args):
    out = evaluate(CHECK)
    out["initial"] = evaluate(SEEDS)
    out["local_test"] = evaluate(LOCAL_SEEDS, LOCAL_METHODS, LOCAL_CASES)
    summary = out["local_test"]["summary"]
    args.output.write_text(json.dumps(out,separators=(",",":"))+'\n',encoding='utf-8')
    for case,d in summary.items():
        print(case)
        for name,t in d.items():
            print(name, t['wakes'], t['edges_before'], [[x[a] for a in ('right','wrong','reject','false_new','false_one_bit')] for x in t['all']], [x['right'] for x in t['first16']])


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    main(p.parse_args())
