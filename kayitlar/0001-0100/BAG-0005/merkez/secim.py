"""T08 ve T10 bağımsız sayım denetimi. Eğitim ve ilk veri ayrımı ortak.
Sınamada seçici yalnız seslerden oluşan karıştırılmış bir dizi alır.
Her koşul kendi seçtiği görüntüleri puanlar. Referans sonuç en son okunur.
"""
import argparse
import json
from pathlib import Path
import deney as d
import temel as t
import numpy as np

HERE = Path(__file__).resolve().parent
LEVELS = ('normal', 'hard')
KINDS = ('old', 'new', 'swap', 'a_new', 'v_new')


def score(net, archive, x, channel):
    """Sadece çağrılan kanalın verilen satırları için olasılık ve benzerlik."""
    mu, sd, w, b, u, c, projection = net[channel]
    z = np.clip((x-mu)/sd, -4, 4)
    logits = np.tanh(z @ w + b) @ u + c
    exp = np.exp(logits-logits.max(axis=1, keepdims=True))
    prob = exp / exp.sum(axis=1, keepdims=True)
    direction = (t.one(z) if channel else x-mu) @ projection
    refs = archive[:, 56*channel:56*(channel+1)]
    sim = np.round(t.one(t.one(direction)) @ t.one(refs).T, 10)
    return prob, sim


def peaks(matrix):
    second, first = np.sort(matrix, axis=1)[:, -2:].T
    return np.c_[first, first-second]


def confidence(prob):
    return np.c_[peaks(prob), -(prob*np.log(prob.clip(1e-16))).sum(1)]


def pair(image, voice):
    p, v = image
    q, a = voice
    first = v + a
    i, j, k = (mat.argmax(1) for mat in (v, a, first))
    assert all((peaks(mat)[:, 1] > 0).all() for mat in (v, a, first))
    idx = np.arange(len(k))
    features = np.c_[confidence(p), confidence(q), (p*q).sum(1), p.argmax(1)==q.argmax(1),
                     peaks(v), peaks(a), i==j, a[idx, i], v[idx, j], peaks(first),
                     v[idx, k], a[idx, k]]
    return k, features


def history():
    tr, parts = t.source()
    cal = t.fresh(parts)
    nets = t.thaw(t.freeze([t.train(x, y, 4110+i) for i, (x, y) in enumerate(tr)]))
    net = t.unpack(t.compact(nets, t.weighted(nets, tr, 56)))
    past = d.groups(net, d.flat(parts['dev']), 1) + d.groups(net, d.flat(parts['test']), 4)
    tuning = d.groups(net, cal, 4)
    models, cuts = d.learn(past, tuning)
    # Denetim, bağlı dört grupta en çok 16 yanlış kabul koşulunu sınar.
    cut_check = {}
    for name, predict in models.items():
        neg = {tag: predict(d.select(tuning, 'normal', [tag])) for tag in KINDS[1:]}
        chosen = cuts[name]
        within = {tag: int(sum(s > chosen)) for tag, s in neg.items()}
        assert all(len(s) == 320 for s in neg.values())
        assert max(within.values()) <= 16 and max(sum(s >= chosen) for s in neg.values()) > 16
        cut_check[name] = within
    past = [r for r in past if r['tag'] in ('old', 'new')]
    cues = d.stack(past, 'single')
    old = np.repeat([r['tag'] == 'old' for r in past], 80)
    old_correct = d.stack(past, 'audio') == np.tile(np.arange(80), len(past))
    one = d.fit(cues, old & old_correct, 51021)
    negatives = one(d.stack(d.select(tuning, 'normal', ['new']), 'single'))
    one_cut = np.sort(negatives)[::-1][16]
    allow_audio = one(cues) > one_cut
    allow_pair = models['process'](past) > cuts['process']
    before = np.where(old, allow_audio & old_correct, ~allow_audio)
    after = np.where(old, allow_pair & d.stack(past, 'ok'), ~allow_pair)
    target = (after.astype(int)-before.astype(int)+1)/2
    gain = d.fit(cues, target, 51022)
    return net, t.fresh(parts, cal), models, cuts, one, one_cut, gain, cut_check


def rank_only_audio(voice, gain, single, cutoff):
    """Kayıt türü, doğru adres, eş görüntü ve görüntü puanı girişte yok."""
    q, a = voice
    x = np.c_[confidence(q), peaks(a)]
    mono = np.where(single(x) > cutoff, a.argmax(1), -1)
    chosen = {
        'learned': np.argsort(-gain(x), kind='stable')[:40],
        'small_gap': np.argsort(x[:, 4], kind='stable')[:40],
        'none': np.array([], dtype=int),
        'all': np.arange(len(x)),
    }
    for ids in chosen.values():
        assert len(ids) == len(np.unique(ids))
        ids.setflags(write=False)
    return mono, chosen


def active_check(net, data, archive, model, both_cut, one, one_cut, gain, level):
    """Her tekrar için önce ses sıralaması kilitlenir, sonra görüntü alınır."""
    rng = np.random.default_rng(51023)
    total = {}
    seen = {}
    for rep in range(4):
        # 80 eski ve 80 yeni sesi tek tabloda karıştır. Sıralama çözücünün dışında.
        order = rng.permutation(160)
        sound = np.vstack([data[tag, level, rep][1] for tag in ('old', 'new')])[order]
        voice = score(net, archive, sound, 1)
        mono, chosen = rank_only_audio(voice, gain, one, one_cut)
        # Seçilmemiş görüntü sınıflandırıcıya hiç gönderilmez.
        predictions = {}
        for name, ids in chosen.items():
            result = mono.copy()
            requested = order[ids]
            seen.setdefault(name, []).append(len(requested))
            if len(requested):
                img = np.stack([data['old' if j < 80 else 'new', level, rep][0][j % 80]
                                for j in requested])
                visual = score(net, archive, img, 0)
                candidate, x = pair(visual, tuple(a[ids] for a in voice))
                result[ids] = np.where(model([dict(x=x)]) > both_cut, candidate, -1)
            predictions[name] = result
        # Doğru yanıt yalnız puanlamada. -1, yanıtı reddetme kararı.
        old = order < 80
        truth = np.where(old, order, -1)
        for name, pred in predictions.items():
            ok = pred == truth
            row = dict(requests=seen[name][-1], total=ok.sum(),
                       old_correct=(ok & old).sum(), old_wrong=((pred >= 0) & old & ~ok).sum(),
                       new_accepted=((pred >= 0) & ~old).sum(),
                       fixed=(ok & (mono != truth)).sum(), spoiled=(~ok & (mono == truth)).sum())
            counts = total.setdefault(name, {})
            for key, value in row.items():
                counts[key] = counts.get(key, 0) + int(value)
    assert seen['learned'] == seen['small_gap'] == [40]*4
    for row in total.values():
        assert row['total'] == row['old_correct'] + 320 - row['new_accepted']
        assert row['total'] == total['none']['total'] + row['fixed'] - row['spoiled']
    return dict(scored_images_per_round=seen, policies=total)


def audit08(net, data, archive, labels, models, cuts, level):
    """Her koşulu ayrı oluştur. Eski kaydın doğru aday ve doğru ret ayrımını da izle."""
    a, b = data['old', 'y'], data['new', 'y']
    rotate, new_indices = np.empty(80, int), np.empty(80, int)
    for digit in range(10):
        old = np.flatnonzero(a == digit)
        rotate[old] = np.r_[old[-1], old[:-1]]
        new_indices[old] = np.flatnonzero(b == digit)
    assert np.all(rotate != np.arange(80)) and np.array_equal(a, a[rotate])
    assert np.array_equal(a, b[new_indices])
    pooled = {key: [] for key in KINDS}
    for rep in range(4):
        for key, (vtag, vorder, atag, aorder) in zip(KINDS, [
                ('old', slice(None), 'old', slice(None)),
                ('new', slice(None), 'new', slice(None)),
                ('old', slice(None), 'old', rotate),
                ('old', slice(None), 'new', new_indices),
                ('new', new_indices, 'old', slice(None))]):
            visual = score(net, archive, data[vtag, level, rep][0][vorder], 0)
            audio = score(net, archive, data[atag, level, rep][1][aorder], 1)
            pooled[key].append(pair(visual, audio))
    idx = np.hstack([item[0] for item in pooled['old']])
    right = idx == np.tile(np.arange(80), 4)
    joint = right & (labels[idx] == np.tile(a, 4))
    stats = {}
    for name, predict in models.items():
        scores = {key: predict([dict(x=np.vstack([x for _, x in val]))])
                  for key, val in pooled.items()}
        accepted = scores['old'] > cuts[name]
        false = {key: int((scores[key] > cuts[name]).sum()) for key in KINDS[1:]}
        brier = np.mean(np.concatenate([(scores[key] - (right if key=='old' else 0))**2
                                         for key in KINDS]))
        hit = int((accepted & right).sum())
        stats[name] = dict(right=hit, wrong=int((accepted & ~right).sum()),
                           reject=int((~accepted).sum()), joint=int((accepted & joint).sum()),
                           false=false, brier=round(float(brier), 8),
                           total_correct=hit+1280-sum(false.values()),
                           passed=hit >= 288 and max(false.values()) <= 16)
    process = stats['process']
    return dict(raw_right=int(right.sum()), raw_wrong=int((~right).sum()),
                process_rejected_right=int(right.sum())-process['right'],
                process_rejected_wrong=int((~right).sum())-process['wrong'], methods=stats)


def run():
    if not __debug__:
        raise RuntimeError("Doğrulamaları açık tutun.")
    net, last, models, cuts, single, threshold, gain, checks = history()
    # T10 sorgularından önce yalnız temiz ve kayıtlı çiftler birlikte kodlanır.
    _, labels, refs = d.gallery(net, last)
    t10 = {level: active_check(net, last, refs, models['process'], cuts['process'],
                               single, threshold, gain, level) for level in LEVELS}
    t08 = {level: audit08(net, last, refs, labels, models, cuts, level) for level in LEVELS}
    # Referans dosya hiçbir seçime veya değerlendirme eşiğine girdi sağlamaz.
    expected = json.loads((HERE / 'sonuc.json').read_text(encoding='utf-8'))
    for level in LEVELS:
        assert t10[level]['policies'] == expected['T10'][level]['policies']
        for name, row in t08[level]['methods'].items():
            assert row == expected['T08']['scores'][level][name]
    return dict(T10=t10, T08=t08, tuning_false=checks, matched=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--output', type=Path, required=True)
    args = cli.parse_args()
    args.output.write_text(json.dumps(run(), indent=2, sort_keys=True)+'\n', encoding='utf-8')
