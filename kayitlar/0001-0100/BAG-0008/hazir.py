"""Hazır öğrenci ile tek ölçüm. Ayrık kodlamalar ayrı ayrı çalışır."""
from pathlib import Path
import argparse,importlib.util,json,hashlib
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('peak8',ROOT/'tepe'/'deney.py')
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
import numpy as np
m=p.m
def load_weights(narrow):
    p.NARROW=narrow
    name='dar' if narrow else 'ogrenci'
    meta=json.loads((ROOT/'tepe'/('dar.json' if narrow else 'ayar.json')).read_text())
    blob=(ROOT/'tepe'/(name+'.bin')).read_bytes()
    assert hashlib.sha256(blob).hexdigest()==meta['sha256']
    nets,trust,t=p.restore(blob)
    assert t==meta['calibration']['neural']['threshold']
    return nets,trust,{k:s['threshold'] for k,s in meta['calibration'].items()}
def show_group(i,rev,narrow,display=False):
    nets,conf,cuts=load_weights(narrow)
    parts=p.poses(i,nets,rev)
    results=p.evaluate(parts,conf,cuts)
    if display:
        group='Ayrılan grup' if i==4 else 'İlk grup'
        form='Dar alt bantlar' if narrow else 'Eşit bantlar'
        print(group,'•',form,'•','ters' if rev else 'ana')
        for case,label in zip(['noise','ends','middle','white','clean','voice','hard_white'],
                               ['Üç gürültü','İki uç','Orta','Beyaz','Temiz','Başka ses','Beyaz −5 dB']):
            a=results['neural'][case]
            print(f"{label:14} eski {a['right']:3}/{a['old']}    yanlış yeni {a['false']:2}/{a['new']}    yanlış adres {a['wrong']:2}    doğru {a['total']}/{a['old']+a['new']}")
    return results
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--ters',action='store_true')
    parser.add_argument('--dar',action='store_true')
    parser.add_argument('--ilk',action='store_true')
    a=parser.parse_args()
    r=show_group(3 if a.ilk else 4,a.ters,a.dar,True)
    expected=ROOT/'tepe'/'sonuc.json'
    if expected.exists():
        key='first' if a.ilk else 'hold'
        ref=json.loads(expected.read_text())[key]['reverse' if a.ters else 'main']['narrow' if a.dar else 'equal']
        assert all(v==ref[k] for k,v in r.items())
if __name__=='__main__':main()
