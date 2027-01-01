"""Bağlarca 8 • 2.000 olaydan ilkini tek bir ses ipucuyla geri çağır."""
import os
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from deney import data
from model import M, D, Net, R


def run(output=None):
    events = data.events(765301)
    with TemporaryDirectory() as folder:
        state = Path(folder)/"bag8.bin"
        Net().save(state)
        for block in events.reshape(100, 20, 5, 28):
            net = Net.load(state)
            for event in block:
                region = net.learn(event.copy())
                if net.g.trace(axis1=1, axis2=2).sum() == 4:
                    cells = np.flatnonzero(net.g[region].diagonal())
                    proj = event.ravel() @ R / 270
                    order = cells[np.argsort(-proj[M:M+D][cells])]
                    print("İlk dört izdüşüm", proj[:4].round(4))
                    print("Bölge", region, "Hücreler", order, "İşaretler", net.bias[region, order]//100)
            net.save(state)
        net = Net.load(state)
        print("Sıfırlanan yanal çift", net.sleep())
        net.save(state)
        raw = state.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        print("Kalıcı durum", len(raw), "bayt", digest)
        expected = Path(__file__).with_name("kanit")/"ozetler.json"
        if digest != json.loads(expected.read_text())["main_765301/bag8.bin"]:
            raise RuntimeError("Ana deney durumuyla uyuşmadı")
        net = Net.load(state)
        if output is not None:
            with output.open("xb") as f:
                f.write(raw)

    cue = events[0:1, 0].copy()
    # Tahmin için sadece kanal numarası ile 28 değer verilir.
    answer, ok = net.recall(0, cue)
    print("Ses", cue[0].tolist())
    for name, row in zip(("Görüntü", "Metin", "Mekân", "Duygu"), answer[0, 1:]):
        print(name, row.tolist())
    matches = int(np.sum(answer[0, 1:] == events[0, 1:]))
    print("Kabul", bool(ok[0]), "Gizli bayt", matches, "/ 112")
    if not ok[0] or matches != 112:
        raise RuntimeError("İlk olay geri çağrılamadı")

    # Seçimin sayısal açıklaması. Bu bölüm karara veya eğitime girmiyor.
    u, h, s, d = net.compete([0], cue[:, None], 40)
    j = d[0].argmin()
    region, cells, signs = u[0, j], h[0, j], s[0, j]
    other = (u[0] != region) | (np.sort(h[0], axis=1) != np.sort(cells)).any(1)
    _, z, b = net.layers()
    prediction = (z[region, cells] * signs[:, None, None]).sum(0)
    print("Kare hata", float(d[0, j]), "Sınır", 42*np.count_nonzero(cue))
    print("Aday farkı", float(d[0, other].min() - d[0, j]))
    print("Sabit giriş", float(b[region, cells] @ signs))
    print("En büyük yuvarlama farkı", float(np.abs(prediction - np.rint(prediction)).max()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kaydet", type=Path, help="Durumu yeni bir dosyaya yazar")
    run(parser.parse_args().kaydet)
