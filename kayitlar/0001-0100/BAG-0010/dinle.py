"""BAG-0010. Sabit ağırlıklarla seçilen koşulda sayısal tekrar."""
import argparse
import ortak as m
def run(i,rev,case):
    label='reverse' if rev else 'main'
    results=m.json.loads((m.ROOT/'son'/f'{i}_{label}.json').read_text())
    conf=results['confidence'][case]
    limits=m.json.loads((m.ROOT/'ayar.json').read_text())
    z=m.direct(i,rev,case,m.score_files(),limits)
    saved=results['combined'][case]['independent']
    assert z['first']==conf['learned']['total'] and z['asked']==saved['asked'] and z['passed']==saved['passed']
    assert all(saved['guard'][k]==v for k,v in z['final'].items())
    print('Grup',i,'•','ters' if rev else 'ana','•','hız değişti' if case=='speed' else 'olağan ses')
    for title,s in [('Önceki hız kararı',conf['previous']),('Yalnız yeni güven',conf['same_candidate']),('Yeni sıralama ve güven',conf['learned']),('Seçici doğrulama',z['final'])]:
        print(f"{title:<24} doğru eski {s['right']:3}/240 | yeni hatası {s['false']:2}/240 | yanlış adres {s['wrong']} | toplam {s['total']}/480")
    print('Ek istek',z['asked'],'• geçerli ölçüm',z['passed'])
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--grup',type=int,choices=(6,7),default=6)
    a.add_argument('--ters',action='store_true')
    a.add_argument('--olagan',action='store_true')
    p=a.parse_args()
    run(p.grup,p.ters,'ordinary' if p.olagan else 'speed')
