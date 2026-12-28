"""Bağlarca BAG-0003, görevli görme ve konuşmacı farkı."""
import os
for key in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[key] = '1'
import argparse
import csv
import json
from pathlib import Path

import numpy as np

import gorme
import ses

DATA = Path(__file__).resolve().parent.parent/'veri'/'fsdd.csv'


def read():
    ids, traces = set(), set()
    split = {'train':[], 'known':[], 'unseen':[]}
    with DATA.open(encoding='utf-8') as fp:
        for name, digest, *values in csv.reader(fp):
            digit, speaker, take = name.removesuffix('.wav').split('_')
            label, index = int(digit), int(take)
            assert digest not in traces and name not in ids and len(values) == 130
            ids.add(name)
            traces.add(digest)
            if speaker in ('lucas','yweweler'):
                assert index in range(5)
                key = 'unseen'
            else:
                assert speaker in ('jackson','nicolas','george','theo') and index in (0,1,5,6,7)
                key = 'train' if index in (5,6,7) else 'known'
            split[key].append((values,label,speaker))
    assert [len(a) for a in split.values()] == [120,80,100]
    return {k:(np.array([v for v, _, _ in a], float), np.array([d for _, d, _ in a]),
               np.array([s for _, _, s in a])) for k,a in split.items()}


def report(y, pred):
    a = pred[ses.PRIMARY] == y
    b = pred[ses.BASELINE] == y
    return {'n':len(y), ses.PRIMARY:int(a.sum()), ses.BASELINE:int(b.sum()),
            'candidate_only':int((a & ~b).sum()), 'control_only':int((~a & b).sum())}


def audio():
    data = read()
    x, y, speakers = data['train']
    idx, counts = ses.select(x, y, speakers)
    selected = ses.GRID[idx]
    result = dict(cv_speaker_order=np.unique(speakers).tolist(), selected_index=idx,
                  choice_order=['mean_fraction', 'projection', 'sd_power', 'penalty'],
                  settings=[dict(config=list(cfg), correct=c.tolist(), n_per_fold=30)
                            for cfg, c in zip(ses.GRID, counts)],
                  packed_bytes=len(ses.pack(ses.train(x, y, speakers, selected))))
    for name in ('known', 'unseen'):
        q, truth, identity = data[name]
        pred = ses.apply(x, y, speakers, q)
        flipped = ses.apply(x, y, speakers, q[::-1])
        for method, cfg in ((ses.PRIMARY, selected), (ses.BASELINE, ses.CONTROL)):
            model = ses.unpack(ses.pack(ses.train(x, y, speakers, cfg)))
            sequential = np.array([ses.predict(model, v[None, :])[0] for v in q])
            assert np.array_equal(pred[method], sequential)
            assert np.array_equal(pred[method], flipped[method][::-1])
        result[name] = report(truth, pred)
        result[name]['per_speaker'] = {
            str(s):report(truth[identity==s], {k:v[identity==s] for k,v in pred.items()})
            for s in np.unique(identity)}
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Python doğrulamalarını açın.')
    out = {'DK3-T03':gorme.run(), 'DK3-T04':audio()}
    args.output.write_text(json.dumps(out, ensure_ascii=False, allow_nan=False, indent=2)+'\n',
                            encoding='utf-8')
