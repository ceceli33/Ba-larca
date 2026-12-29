"""BAG-0009 hazır öğrenci. Ham ses veya ağ bağlantısı gerekmez."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import json,argparse,hashlib
ROOT=Path(__file__).resolve().parent
def run(rev=False,joint=False):
    name='birlikte' if joint else 'deney'
    key='joint' if joint else 'repeat'
    spec=spec_from_file_location('player',ROOT/'beyaz'/(name+'.py'))
    obj=module_from_spec(spec);spec.loader.exec_module(obj)
    engine=obj.d if joint else obj
    wt='beyaz/ek.bin' if joint else 'beyaz/agirlik.bin'
    blob=(ROOT/wt).read_bytes()
    assert hashlib.sha256(blob).hexdigest()==json.loads((ROOT/'kilit.json').read_text())[wt]
    d,n=engine.online(5,rev,blob,engine.query(5))
    ref=json.loads((ROOT/'son'/('reverse.json' if rev else 'main.json')).read_text())[key]
    assert n==ref['learned']['noise']['asked'] and all(d[k]==ref['learned']['noise'][k] for k in d)
    print('Öğrenilen aralıklar' if joint else 'BAG-0008 dar alt aralıklar','•','ters' if rev else 'ana')
    print('Sabit ilk ölçüm',ref['frozen']['noise']['total'],'/ 480')
    print('Ek dinleme',n,'• doğru eski',d['right'],'• eski ret',d['reject'],'• yanlış adres',d['wrong'])
    print('Yeni sorgu hatası',d['false'],'/ 240 • toplam',d['total'],'/ 480')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--ters',action='store_true')
    p.add_argument('--ogrenilen',action='store_true')
    o=p.parse_args();run(o.ters,o.ogrenilen)
