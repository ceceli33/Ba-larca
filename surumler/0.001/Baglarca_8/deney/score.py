"""Bağlarca 8 için sınav ölçümleri. Modelden bağımsız çalışır."""
import numpy as np


def _blocks(rows):
    """Dört kanalın 112 baytını, sırasını koruyarak tek kayda dönüştür."""
    return np.ascontiguousarray(rows).reshape(-1, 112).view("V112").ravel()


def stats(x, y, ok, ch):
    """y[olay, verilen kanal, çıkış kanalı, bayt] için tam eşleşme sayıları.

    exact ve one_raw kabulden bağımsızdır. all5_accepted beş yönde de
    doğru kabul edilen olay sayısıdır. Yarılar olay sırasını izler.
    """
    x, y, ok, ch = map(np.asarray, (x, y, ok, ch))
    if x.ndim != 3 or x.shape[1:] != (5, 28):
        raise ValueError("x biçimi (N, 5, 28) olmalı")
    n = len(x)
    if y.shape != (n, 5, 5, 28) or ok.shape != (n, 5) or ch.shape != (n,):
        raise ValueError("y, ok ve ch biçimleri (N, 5, 5, 28), (N, 5) ve (N,) olmalı")
    if x.dtype != np.int8 or y.dtype != np.int8 or ok.dtype != np.bool_:
        raise TypeError("x ve y int8, ok bool olmalı")
    if ch.dtype.kind not in "iu" or np.any((ch < 0) | (ch >= 5)):
        raise ValueError("ch 0 ile 4 arasında tamsayılar içermeli")

    same = (y == x[:, None]).all(axis=-1)
    accepted_full = ok & same.all(axis=-1)
    channels = np.arange(5)
    same[:, channels, channels] = True  # Verilen satır 112 baytın dışında.
    exact = same.all(axis=-1)
    correct = ok & exact
    wrong = ok & ~exact
    selected = (np.arange(n), ch)
    one = correct[selected]

    # Yanlış kabulün dört satırı aynı başka olaya aitse bir kez say.
    mixed = 0
    for c in channels:
        bad = wrong[:, c]
        if bad.any():
            missing = channels != c
            guesses = _blocks(y[bad, c][:, missing])
            targets = _blocks(x[:, missing])
            mixed += int(np.isin(guesses, targets).sum())

    return dict(
        n=5 * n,
        exact=int(exact.sum()),
        accepted_exact=int(correct.sum()),
        false_accept=int(wrong.sum()),
        rejected=int((~ok).sum()),
        accepted_full140=int(accepted_full.sum()),
        all5_accepted=int(correct.all(axis=1).sum()),
        one_accepted_exact=int(one.sum()),
        one_raw=int(exact[selected].sum()),
        one_false_accept=int(wrong[selected].sum()),
        first_half=int(one[:n // 2].sum()),
        last_half=int(one[n // 2:].sum()),
        by_channel=correct.sum(axis=0).tolist(),
        mixed=mixed,
    )


if __name__ == "__main__":
    import json

    x = np.arange(4 * 140, dtype=np.int16).astype(np.int8).reshape(4, 5, 28)
    y = np.repeat(x[:, None], 5, axis=1)
    ok = np.ones((4, 5), dtype=bool)
    ch = np.arange(4)
    clean = stats(x, y, ok, ch)
    assert clean["accepted_exact"] == clean["accepted_full140"] == 20
    assert clean["false_accept"] == clean["mixed"] == 0
    assert stats(x, y, ~ok, ch)["rejected"] == 20
    y[0, 0, 1, 27] ^= 1        # Tek bayt hatası
    y[1, 1, 1, 0] ^= 1         # Yalnızca verilen satır hatalı
    y[2, 2] = x[3]              # Başka olayın dört satırı
    ok[3, 4] = False            # Reddedilmiş doğru tahmin
    damaged = stats(x, y, ok, ch)
    assert damaged == dict(
        n=20, exact=18, accepted_exact=17, false_accept=2, rejected=1,
        accepted_full140=16, all5_accepted=1, one_accepted_exact=2,
        one_raw=2, one_false_accept=2, first_half=1, last_half=1,
        by_channel=[3, 4, 3, 4, 3], mixed=1,
    )
    print(json.dumps(dict(clean=clean, damaged=damaged), indent=2))
