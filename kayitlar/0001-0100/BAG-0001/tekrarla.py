"""10 oturumu geçici çalışma kopyalarında tekrarla. Sonuç içerikleri karşılaştırılır, zamanlar değişebilir."""
import sys,shutil,json,tempfile,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
P=Path(__file__).resolve().parent
def command(work,name,*args):
    print('Çalışıyor',name,flush=True)
    proc=subprocess.run([sys.executable,'-B',*map(str,args)],cwd=work,capture_output=True,text=True)
    if proc.returncode!=0:raise RuntimeError(name+' '+proc.stdout[-1000:]+proc.stderr)
    print('Bitti',name,flush=True)
    return proc.stdout
def j(p):return json.loads(p.read_text(encoding='utf-8'))
def equal(x,y):
    if x!=y:raise ValueError('Eşitlik sağlanmadı')
def check(a):
    if not a:raise ValueError('Kontrol başarısız')
def legacy(tmp):
    src=P/'kaynak'/'pilot'
    command(src,'DK-T01 • beş pilot','dogrula.py')
    for f in ('gurultu','ikili'):
        out=tmp/(f+'.json')
        command(P,'DK-T01 • '+f,'denetim/'+f+'.py',out)
        equal(j(out)['counts'], j(P/'denetim'/(f+'.json'))['counts'])
def small(tmp):
    command(P,'DK-T02 • T100 duyuları','duyu/kodla.py','--output',tmp/'duyu.json')
    equal(j(tmp/'duyu.json')['summary'],j(P/'duyu/sonuc.json')['summary'])
    command(P,'DK-T03 • sinir ağı ve ayrıntı','karma.py',tmp/'karma.json')
    equal(j(tmp/'karma.json'),j(P/'sonuc/karma.json'))
    for f,res in [('izler','sonuc'),('hizalama','hizalama')]:
        command(P,'DK-T04 • '+f,'aykiri/'+f+'.py','--save',tmp/(f+'.json'))
        equal(j(tmp/(f+'.json')),j(P/('aykiri/'+res+'.json')))
def base(tmp):
    out=tmp/'sonuc'
    for key in ['test','tekrar']:
        command(P,'DK-T05–08 • '+key,'akis.py',out,key)
        original=j(P/('sonuc/'+key+'.json'))['summary']
        got=j(out/(key+'.json'))['summary']
        equal(got['methods'],original['methods'])
    equal(j(out/'kontrol.json'),j(P/'sonuc/kontrol.json'))
    equal((out/'ornek_4096.avb').read_bytes(),(P/'sonuc/ornek_4096.avb').read_bytes())
    equal(j(out/'esik.json'),j(P/'sonuc/esik.json'))
def alt(tmp):
    out=tmp/'alternatif';out.mkdir();shutil.copyfile(P/'sonuc/esik.json',out/'esik.json')
    command(P,'DK-T10 • ek aday ve karşılaştırmalar','oran.py',out)
    for tag in ('1000','1100','1200','esik'):
        name='oran_'+tag+'.json'
        equal(j(out/name),j(P/'sonuc'/name))
    for name in ['oran_3189.avb','oran_4096.avb']:equal((out/name).read_bytes(),(P/'sonuc'/name).read_bytes())
    command(P,'DK-T09 • tek geçişte yazma','akistan.py',out)
    x=j(out/'akis_tek.json');check(x['stream_equals_batch'] and x['corrupt_rejected']==4096)
    if shutil.which('cc'):
        outc=command(P,'DK-T09 • C okuyucu','okuyucu/karsilastir.py',out/'oran_4096.avb',P/'bellek.py')
        print(outc)
    else:print('C derleyicisi bulunamadı. C uyumu bu tekrarda ölçülmedi.')
    command(P,'DK-T10 • yazma izni','koruma.py',out)
    equal(j(out/'koruma.json'),j(P/'sonuc/koruma.json'))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Doğrulamaları atlayan -O kullanılmamalı.')
    with tempfile.TemporaryDirectory() as td:
        with ThreadPoolExecutor(max_workers=3 if '--parallel' in sys.argv else 1) as ex:
            futures=[ex.submit(fn,Path(td)) for fn in (base,alt,legacy,small)]
            for ft in futures:ft.result()
    print('On oturumun kayıtlı karşılaştırmaları tamamlandı. Eşitlik, araştırma kabulü anlamına gelmez.')
