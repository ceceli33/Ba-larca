"""DK4-T07. Sabit bir kavram altında olay adresi, teyit ve eskiye dönüş.
Bağımsız yapay durum makinesi. QHM veya AVUL kodu ya da ağırlığı içermez.
"""
import argparse
import json
import random
import struct
from collections import Counter, defaultdict
from pathlib import Path

# Bir kavram, bir etkin olay, iki geçmiş olay, tek geçici aday.
WORD = struct.Struct('<H')
SLOT = struct.Struct('<HHB')  # duyusal bağlam, ayrıntı, kaynak + sunumun alt bitleri
EMPTY = (0, 65535, 0)
NBYTE = WORD.size + 4 * SLOT.size
MODES = ('kavram', 'hemen', 'iki_tekrar', 'paket', 'kaynak',
         'paket_tumu', 'kaynak_tumu', 'donuk')
SEEDS = tuple(range(40700, 40708))
CLEAN = 64
MIXED = 512


class Memory:
    def __init__(self, concept, mode):
        self.mode = mode
        self.buf = bytearray(WORD.pack(concept) + SLOT.pack(*EMPTY) * 4)

    def get(self, i):
        return SLOT.unpack_from(self.buf, WORD.size + SLOT.size * i)

    def put(self, i, row):
        SLOT.pack_into(self.buf, WORD.size + SLOT.size * i, *row)

    def bank(self):
        return [self.get(i) for i in range(3)]

    def read(self, concept, context=None):
        """Sorgu yanıtı kalıcı bankadan gelir. Geçici aday görünmez."""
        if WORD.unpack_from(self.buf)[0] != concept:
            return None
        for key, value, _ in self.bank():
            if value != EMPTY[1] and (context is None or self.mode == 'kavram' or key == context):
                return key, value
        return None

    def observe(self, concept, key, value, source, residual):
        """Verilen tek paket dışında gerçek durum, senaryo ya da geçiş etiketi almaz."""
        if self.mode == 'donuk' or WORD.unpack_from(self.buf)[0] != concept:
            return False
        item = (key, value, (source << 4) | residual)
        pair = item[:2]
        bank = self.bank()
        if bank[0][:2] == pair:
            self.put(3, EMPTY)
            return False
        old = any(x[:2] == pair for x in bank[1:])
        trial = self.get(3)
        accept = self.mode in ('hemen', 'kavram') or (old and self.mode in ('paket', 'kaynak'))
        if trial[:2] == pair:
            if self.mode == 'iki_tekrar':
                accept = True
            elif self.mode.startswith('paket'):
                accept |= (trial[2] & 15) != residual
            elif self.mode.startswith('kaynak'):
                accept |= (trial[2] >> 4) != source
        if not accept:
            self.put(3, item)
            return False
        # Tam eşleşen eski izi öne al. Farklı sürüm ayrı yer kaplar.
        cells = [item] + [x for x in bank if x[:2] != pair]
        for i, row in enumerate(cells[:3]):
            self.put(i, row)
        self.put(3, EMPTY)
        return True


def quantize(channels):
    return sum((x > 0) << i for i, x in enumerate(channels))


def make_scene(rng):
    # Etiket yerine 16 kanalın işaretleri. Bir sınır geçildiğinde yakın olay oluşur.
    def context():
        return [rng.uniform(-1, 1) for _ in range(16)]
    while True:
        a, b, c = context(), context(), context()
        near = c.copy()
        near[min(range(16), key=lambda i: abs(c[i]))] *= -1
        keys = list(map(quantize, (a, b, c, near, context())))
        if len(set(keys)) == len(keys):
            break
    details = rng.sample(range(4096), 6)
    events = list(zip(keys, details))
    return rng.randrange(65536), events[:3], events[3], (keys[2], details[5]), keys[4]


def warm(concept, history):
    m = Memory(concept, 'kaynak_tumu')
    for pair in history:
        for src in (0, 1):
            m.observe(concept, *pair, src, src)
    assert [r[:2] for r in m.bank()] == history[::-1]
    assert len(m.buf) == NBYTE
    return bytes(m.buf)


def cases(history, near, change):
    _, b, c = history
    # (gerçek son olay, iki gözlem, ayrı olay mı). Gözlem = (bağ, kaynak, alt bitler).
    same = [(change, 0, 4), (change, 0, 8)]
    both = [(change, 0, 4), (change, 1, 8)]
    return {
        'sabit': (c, [(c, 0, 4), (c, 1, 8)], False),
        'tek_hata': (c, [(change, 0, 4), (c, 1, 8)], False),
        'birebir_kopya': (c, [(change, 0, 4)] * 2, False),
        'tek_kaynak_yanlis': (c, same, False),
        'tek_kaynak_dogru': (change, same, False),
        'iki_kaynak_dogru': (change, both, False),
        'iki_kaynak_ortak_hata': (c, both, False),
        'eski_sahte': (c, [(b, 0, 4), (b, 0, 8)], False),
        'eski_gercek': (b, [(b, 0, 4), (b, 1, 8)], False),
        'celiski': (c, [(change, 0, 4), (near, 1, 8)], False),
        'yakin_yeni': (near, [(near, 0, 4), (near, 1, 8)], True),
        'adres_cakismasi': (change, both, True),
    }


def stream(rng, history, near, change):
    _, b, c = history
    truth = rng.choice([c, b, near, change])
    first = second = truth
    if truth == c:
        first = rng.choice([b, change, near])
        if rng.random() < .5:
            second = first
    src = rng.randrange(2)
    other = src ^ (rng.random() < .8)
    packets = []
    for (key, detail), source in [(first, src), (second, other)]:
        if rng.random() < .05:
            key ^= 1 << rng.randrange(16)
        if rng.random() < .05:
            detail ^= 1 << rng.randrange(12)
        packets.append(((key, detail), source, rng.randrange(16)))
    return truth, packets, truth == near


def mark(cnt, name, answer, truth):
    cnt[name + ('_ret' if answer is None else '_dogru' if answer == truth else '_yanlis')] += 1


def check(m, concept, history, truth, packets, independent, unknown, cnt):
    before = history[-1]
    changed = before != truth
    known = history.copy()
    if independent:
        known.append(truth)
    elif truth not in known:
        assert truth[0] == before[0]
        known[-1] = truth
    valid = set(history + [truth])  # Eski sürüm geçerli tarihsel iz olarak sayılır.
    cnt['n'] += 1
    cnt['degisim'] += int(changed)
    if changed:
        cnt['donus' if truth in history else 'yeni'] += 1
    for idx, (pair, source, residue) in enumerate(packets, 1):
        wrote = m.observe(concept, *pair, source, residue)
        current = m.read(concept)
        mark(cnt, f'etkin{idx}', current, truth)
        cnt[f'aday{idx}'] += int(m.get(3) != EMPTY)
        cnt['yazma'] += int(wrote)
        cnt['yanlis_yazma'] += int(wrote and current != truth)
        if idx == 1:
            cnt['ilk_gecikme'] += int(changed and current != truth)
            cnt['ilk_bozma'] += int(not changed and current != truth)
    # İlk sonuçlardan sonra eklenen iki salt okunur karşılaştırma.
    # Önizleme son adayı geçici gösterir. İkinci politika teyitsizse susar.
    trial = m.get(3)
    preview = current if trial == EMPTY else trial[:2]
    if m.mode != 'donuk':
        assert preview == packets[-1][0]
    if m.mode == 'hemen':
        assert current == packets[-1][0]
    mark(cnt, 'onizleme', preview, truth)
    mark(cnt, 'askida_ret', current if trial == EMPTY else None, truth)
    cnt['kacan_degisim'] += int(changed and current != truth)
    cnt['bozulan_sabit'] += int(not changed and current != truth)
    cnt['gecersiz_izli_banka'] += int(any(q[:2] not in valid for q in m.bank()))
    cnt['eski_c_korundu'] += int(before in [q[:2] for q in m.bank()])
    cnt['ek_olay'] += int(independent)
    for key, detail in known:
        r = m.read(concept, key)
        mark(cnt, 'ayrinti', None if r is None else r[1], detail)
    # Bilinmeyen anahtar için verilen her cevap yanlış anıdır.
    cnt['yeni_yanlis_ani'] += int(m.read(concept, unknown) is not None)
    cnt['yeni_ret'] += int(m.read(concept, unknown) is None)
    cnt['a_kaybi'] += int(history[0] not in [q[:2] for q in m.bank()])
    assert m.read(concept ^ 1) is None


def run():
    total = defaultdict(lambda: defaultdict(Counter))
    roots = {}
    for seed in SEEDS:
        rng = random.Random(seed)
        origin = random.Random(seed + 50000)
        local = defaultdict(Counter)
        for i in range(CLEAN + MIXED):
            concept, hist, near, change, unknown = make_scene(rng)
            buf = warm(concept, hist)
            if i < CLEAN:
                tasks = cases(hist, near, change)
                assert tasks['tek_kaynak_dogru'][1] == tasks['tek_kaynak_yanlis'][1]
                assert tasks['iki_kaynak_dogru'][1] == tasks['iki_kaynak_ortak_hata'][1]
                assert tasks['adres_cakismasi'][1] == tasks['iki_kaynak_dogru'][1]
            else:
                truth, packets, new = stream(rng, hist, near, change)
                shuffled = [(p, origin.randrange(2), residual) for p, _, residual in packets]
                tasks = {'karma': (truth, packets, new),
                         'karma_kaynak_rastgele': (truth, shuffled, new)}
            for name, (truth, packets, new) in tasks.items():
                for mode in MODES:
                    mem = Memory(concept, mode)
                    mem.buf[:] = buf
                    cnt = Counter()
                    check(mem, concept, hist, truth, packets, new, unknown, cnt)
                    total[name][mode].update(cnt)
                    if name == 'karma':
                        local[mode].update(cnt)
        roots[seed] = {k: dict(v) for k, v in local.items()}
    for name, results in total.items():
        for mode, row in results.items():
            for step in ('etkin1', 'etkin2', 'onizleme', 'askida_ret'):
                assert sum(row[step + t] for t in ('_dogru', '_yanlis', '_ret')) == row['n']
            assert row['yeni_yanlis_ani'] + row['yeni_ret'] == row['n']
            assert row['bozulan_sabit'] + row['kacan_degisim'] == row['etkin2_yanlis']
            assert sum(row['ayrinti' + t] for t in ('_dogru', '_yanlis', '_ret')) == 3 * row['n'] + row['ek_olay']
            for step in ('etkin1', 'etkin2', 'ayrinti', 'onizleme', 'askida_ret'):
                for t in ('_dogru', '_yanlis', '_ret'):
                    row.setdefault(step + t, 0)
    for mode in MODES:
        for s1, s2 in [('tek_kaynak_dogru', 'tek_kaynak_yanlis'),
                       ('iki_kaynak_dogru', 'iki_kaynak_ortak_hata')]:
            assert total[s1][mode]['etkin2_dogru'] + total[s2][mode]['etkin2_dogru'] == CLEAN * len(SEEDS)
        if mode != 'donuk':
            for task in total.values():
                # Önizleme son gözlemi aynen izlediğinden anında kabulü kopyalar.
                for suffix in ('_dogru', '_yanlis', '_ret'):
                    assert task[mode]['onizleme' + suffix] == task['hemen']['etkin2' + suffix]
        if not mode.startswith('kaynak'):
            assert total['karma'][mode] == total['karma_kaynak_rastgele'][mode]
    return {'deney': 'DK4-T07', 'temiz_kok_basina': CLEAN, 'karma_kok_basina': MIXED,
            'tohumlar': list(SEEDS), 'kalici_ve_aday_bayt': NBYTE,
            'kosullar': total, 'karma_kokler': roots}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--output', required=True, type=Path)
    opt = cli.parse_args()
    opt.output.write_text(json.dumps(run(), ensure_ascii=False, indent=2, sort_keys=True) + '\n', encoding='utf-8')
