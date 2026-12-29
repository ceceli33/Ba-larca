"""T06–T07. Öğrenilmiş alarm, isteğe bağlı doğrulama ve iki aşamalı yazma."""
import os
for var in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[var] = '1'
import argparse, importlib.util, json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
OLD = Path(__file__).resolve().parents[1]/'kaynak'/'degisim'
spec = importlib.util.spec_from_file_location('bag0006_alarm', OLD/'deney.py')
v6 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v6)
T, SEEDS = v6.T, tuple(range(70621, 70629))
MODES = ('tek', 'kopya', 'bagimsiz', 'ortak')


def ask(env, x, row, at, source):
    """Simülatör yalnız talep edilen (dizi, zaman) çiftlerini döndürür."""
    assert np.all((at >= 0) & (at < T))
    if source == 'kopya':
        return x[row, at]
    a, start, delta, err, duration = env
    age = at-start[row]
    changed = (age >= 0) & (age < duration)
    return a[row] ^ err[row, at] ^ (changed[..., None] & delta[row])


def closer(view, a, b):
    da = (view != a[:, None]).sum((1, 2))
    db = (view != b[:, None]).sum((1, 2))
    return db < da


def recent(x, at, width):
    # Sadece var olan pencerede hesaplanmış kararlar kullanılabilir.
    return x[np.arange(len(x))[:, None], np.minimum(at, T-1)[:, None] - np.arange(width)]


def decide(x, a, fire, sensors):
    """Yalnız gözlem geçmişi ve ilk alarm. Aynı seçim tüm kollara uygulanır."""
    early, late = fire+8, fire+24
    rows = np.flatnonzero(early < T)
    times = early[rows, None] - np.arange(3)
    assert np.all(times >= fire[rows, None]+6)
    # Son sekiz oylamadan geçici öneri. Fark yoksa A kopyası açılmaz.
    candidate = a.copy()
    bit = (recent(x, early, 8) != a[:, None]).sum(1) > 4
    candidate[rows] ^= bit[rows]
    raw = np.packbits(np.stack((a, candidate), axis=1), axis=2)
    assert raw.nbytes == len(a)*16
    a0, b = np.unpackbits(raw, axis=2).astype(bool).transpose(1, 0, 2)
    assert np.array_equal(a, a0) and np.array_equal(candidate, b)
    proposed = (a0 != b).any(1) & (early < T)
    keep = (late < T) & closer(recent(x, late, 4), a0, b)
    out = {}
    for name in MODES:
        ok = proposed.copy()
        charge = np.zeros(len(a), int)
        if name != 'tek':
            extra = sensors(name, rows[:, None], times)
            ok[rows] &= closer(extra, a0[rows], b[rows])
            if name != 'kopya':
                charge[rows] = 3
        assert np.all(charge <= 3)
        entry = np.where(ok, early, T)
        commit = np.where(ok & keep, late, T)
        assert np.all(commit >= entry)
        out[name] = (entry, commit, b, charge)
    return out


def state(a, entry, commit, b, at):
    """Süresi dolan geçici iz ancak onay aldıysa erişilebilir kalır."""
    live = (entry <= at) & ((at < entry+16) | (commit <= at))
    return np.where(live[:, None], b, a)


def read(x, a, entry, commit, b, at, gold):
    alt = state(a, entry, commit, b, at)
    view = recent(x, at, 4)
    da = (view != a[:, None]).sum((1, 2))
    db = (view != alt[:, None]).sum((1, 2))
    reject = (da == db) & (a != alt).any(1)
    value = np.where((db < da)[:, None], alt, a)
    hit = (value == gold).all(1) & ~reject
    wrong = ~hit & ~reject
    return hit, [int(v.sum()) for v in (hit, wrong, reject)]


def blocks(x):
    return [int(y.sum()) for y in np.split(x, len(SEEDS))]


def assess(x, scene, choices, is_real):
    a, start, delta, _ = scene
    result = {}
    for source, (entry, delayed, b, cost) in choices.items():
        summary = {'ek_okuma':int(cost.sum()), 'aday':int((entry < T).sum()),
                   'ek_okuma_ust':int(cost.max())}
        for label, activate, commit in [('hemen',entry,entry), ('gecici',entry,delayed),
                                        ('bekle',delayed,delayed)]:
            assert np.all((commit == T) | (a != b).any(1))
            row = dict(yazma=int((commit < T).sum()), yazma_tohum=blocks(commit < T))
            if is_real:
                hits = {}
                for n, key in ((16,'B16'), (32,'B32'), (33,'A1'), (40,'A8')):
                    gold = a ^ delta if n <= 32 else a
                    hits[key], row[key] = read(x, a, activate, commit, b, start+n-1, gold)
                exact = ((b == (a ^ delta)).all(1) & (commit >= start) & (commit < start+32))
                pair = hits['B32'] & hits['A8']
                row.update(cift=int(pair.sum()), cift_tohum=blocks(pair),
                           b_zamaninda_tam_kayit=int(exact.sum()),
                           kalici_cift=int((pair & exact).sum()),
                           yanlis_veya_zamansiz=int(((commit < T) & ~exact).sum()),
                           tam_kayit_gecikme=round(float((commit-start+1)[exact].mean()),4)
                           if exact.any() else None)
            else:
                _, row['A16'] = read(x, a, activate, commit, b, start+15, a)
            summary[label] = row
        # Beklemek yalnızca görünürlüğü değiştirir, kalıcı yazmayı değiştirmez.
        assert summary['gecici']['yazma'] == summary['bekle']['yazma']
        result[source] = summary
    return result


def verify_prefix(ref, new, start, length, sources):
    edge = start + length
    for mode in sources:
        for m in [0, 1]:
            same = np.minimum(ref[mode][m], edge) == np.minimum(new[mode][m], edge)
            assert same.all()
        used = ref[mode][0] < edge
        assert np.array_equal(ref[mode][2][used], new[mode][2][used])


def replay(x, a, net, threshold, sensor, expected):
    """İlk sonuçlar sonrası bağımsız denetim. Her adımda tek ana ölçüm aç."""
    n = min(64,len(x))
    hist = np.zeros((n,16,64), dtype='u1')
    mem = a[:n].copy()
    initial = np.full(n, T)
    entry = np.full(n, T)
    saved = np.full(n, T)
    cost = np.zeros(n, int)
    y = np.zeros((n,3,64),bool)
    for t in range(T):
        hist[:, t%16] = x[:n,t] ^ a[:n]
        inputs = []
        for w in (1,2,4,8,16):
            counts = hist[:, (t-np.arange(w))%16].sum(1)
            if w == 8:
                choice = counts > 4
            if w == 4:
                last = hist[:, (t-np.arange(w))%16] ^ a[:n,None]
            rank = np.sort(counts,axis=1)
            inputs.extend([counts.sum(1),rank[:,-1],rank[:,-2],(counts*2>w).sum(1)])
        score = np.round(net(np.column_stack(inputs)),10)
        initial[(score>threshold) & (initial==T)] = t
        elapsed = t-initial
        # 88. adımı aşacak eksik pencerede ek istek açılmaz.
        ix = np.flatnonzero((elapsed>=6) & (elapsed<=8) & (initial+8<T))
        if len(ix):
            y[ix,elapsed[ix]-6] = sensor('bagimsiz', ix, np.full(len(ix),t))
            cost[ix] += 1
        at8 = elapsed == 8
        mem[at8] ^= choice[at8]
        entry[at8 & closer(y, a[:n], mem)] = t
        saved[(elapsed==24) & (entry<T) & closer(last, a[:n], mem)] = t
    for current,old in zip((entry,saved,mem,cost),expected):
        assert np.array_equal(current,old[:n])
    return n

def run():
    if not __debug__:
        raise RuntimeError("Denetimler açık olmalı.")
    net = v6.train()['ag']
    fixed = json.loads((OLD/'sonuc.json').read_text())['gelistirme']
    thresholds = {k:fixed[k]['esik'] for k in ('ag','p8')}
    streams = tuple(np.concatenate(chunk) for chunk in zip(*(v6.sample(128, s) for s in SEEDS)))
    secondary = np.random.default_rng(70651).random(streams[-1].shape, dtype=np.float32)
    result = {'tohumlar':SEEDS, 'n':len(streams[0]), 'esikler':thresholds,
              'ikincil_tohum':70651, 'ek_sureler':[28,30], 'okuma':['dogru','yanlis','ret'], 'kosul':{}}
    checked = 0
    for pct in (5,12):
        scene = v6.material(streams, 2, pct/100)
        a, start, delta, _ = scene
        error = secondary < pct/100
        data = result['kosul'][str(pct)] = {}
        base = {}
        for length in (32, 24, 16, 8, 0, 28, 30):
            x, _ = v6.observe(scene, length)
            pts = v6.scores(x, a, {'ag':net})
            if length == 32:
                ref_x, ref_pts = x, pts
            prefix = np.arange(T) < (start+length)[:, None]
            assert np.array_equal(x[prefix], ref_x[prefix])
            for method, threshold in thresholds.items():
                assert np.array_equal(pts[method][prefix], ref_pts[method][prefix])
                fire = v6.first(pts[method], threshold)
                record = data.setdefault(method, {})
                # Aynı x için iki dünya. Ortak hata ve iki duyargada gerçek geçici
                # olayın üretimi aynıdır. İkincil kaynağa yalnızca talep anında bak.
                for real in (True, False):
                    if length == 0 and real:
                        continue
                    key = ('olay_' if real else 'kusur_') + str(length)
                    def sensors(name, row, t):
                        # Simülatörün iç durumu, karar fonksiyonuna verilmez.
                        d = length if real or name == 'ortak' else 0
                        return ask((a,start,delta,error,d), x, row, t, name)
                    choices = decide(x, a, fire, sensors)
                    if method == 'ag' and length in (32,24,0):
                        checked += replay(x, a, net, threshold, sensors, choices['bagimsiz'])
                    if length == 32 and real:
                        base[method] = choices
                    verify_prefix(base[method], choices, start, length,
                                  MODES if real else ('tek','kopya','ortak'))
                    if real:
                        whole = choices
                        for i in range(4):
                            assert np.array_equal(choices['bagimsiz'][i], choices['ortak'][i])
                    elif length > 0:
                        for mode in ('tek','kopya','ortak'):
                            for i in range(4):
                                assert np.array_equal(choices[mode][i], whole[mode][i])
                    record[key] = dict(alarm=int((fire < T).sum()),
                                       **assess(x,scene,choices,real and length == 32))
                if length:
                    assert record[f'olay_{length}']['bagimsiz']['ek_okuma'] == record[f'kusur_{length}']['ortak']['ek_okuma']
    result['denetim'] = dict(adim_adim_dizi=checked,es_on_ek=True, ortak_kusur_olay_ayni=True,
                             bit_sayisi=64, iki_kayit_bayt=16, ek_olcum_siniri=3)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=HERE/'sonuc.json')
    parser.parse_args().output.write_text(json.dumps(run(),indent=2,ensure_ascii=False,sort_keys=True)+'\n')
