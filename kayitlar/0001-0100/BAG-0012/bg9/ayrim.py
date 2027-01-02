"""Eşit kanıtla iki farklı sonucun ayırt edilip edilemediğini sınar."""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
import json
import numpy as np
import data
from koruma import Net


def kontrol(seed):
    # 200 farklı olaydan 100 çift kur. Her çiftin ilk satırı birebir aynı.
    x = data.events(seed)[:200].copy()
    x[1::2, 0] = x[::2, 0]
    assert ((x[1::2, 1:] != x[::2, 1:]).any(axis=(1,2))).all()
    assert len(np.unique(x[:,3], axis=0)) == len(x)
    net = Net()
    for event in x:
        net.learn(event)
    net.sleep()
    q = x[:, 0].copy()
    ans, ok = net.recall(0, q)
    assert not ans[~ok].any()
    y, yes = net.recall(0, q, context=x[:, 3].copy())
    bad, take = net.recall(0, q, context=x[np.arange(len(x)) ^ 1, 3].copy())
    def eslesme(y, k, hedef):
        return int((k & (y[:,[1,2,4]] == hedef[:,[1,2,4]]).all(axis=(1,2))).sum())
    return dict(olay=len(x), ret=int((~ok).sum()), dogru_ek=eslesme(y, yes, x),
                yanlis_ek_asli=eslesme(bad, take, x),
                yanlis_ek_esi=eslesme(bad, take, x[np.arange(len(x)) ^ 1]))


if __name__ == '__main__':
    print(json.dumps({s: kontrol(s) for s in [765301, 136102, 802217]}, indent=2))
