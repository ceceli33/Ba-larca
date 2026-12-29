"""Bağlarca • FSDD kayıtlarından başlayarak bütün gerekli modelleri geçici dizinde oluştur."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib, os, shutil, subprocess, sys, tempfile

HERE = Path(__file__).resolve().parent
N = 10
EXPECTED = {7: {'ortak/eylem': 'fa69c5f097f6ade34fb8cd6b96038f47d2327dd8aff3f2e94d213d6ea7fc1802',
     'ortak/ogrenci': 'caaab1a3c2ced45d66c02e7d43b5c68811e8c671d3ccb99ae88a7ba667881ea5'},
 8: {'tepe/dar': '19a86f6c189c11d83dca65847d522f494cb7142927a5185c3d629818d944ac42',
     'tepe/ogrenci': 'ce0bcbe16219ca9bba0ccb0f65787f06e0ba4024f936af2a8f400c7867cfd609'},
 9: {'beyaz/agirlik': '456872f209650f55e8264b9f68d7be80adae6e33dd616107c17325f301e1d04f',
     'hiz/agirlik': 'e280970f4d60b46f2d9043c8d98deb1390283ec1e92335764ff25ead28898ddf'},
 10: {'guven/agirlik': '350ffc9d3b3415e394b39a41adade851ceb950c30208a087f2dbaaa47aa5cc9f',
      'kanit/agirlik': '4df10225b6bc5e9f47f26ca73fa9a7e7e60d24d63cc3d6d2403a1a5bfa0951c5'}}
PLANS = {
 7: [('ortak/ek.py','ortak/ek','ortak/ogrenci'),('dinle.py','ortak/dinle','ortak/eylem')],
 8: [('tepe/deney.py --narrow','tepe/dar','tepe/dar'),('tepe/deney.py','tepe/ayar','tepe/ogrenci'),
     ('ortak/deney.py','ortak/sonuc','ortak/ogrenci'),('ortak/ek.py','ortak/ayar','ortak/ek')],
 9: [('hiz/deney.py','hiz/sonuc','hiz/agirlik'),('beyaz/deney.py','beyaz/sonuc','beyaz/agirlik'),
     ('sinir/deney.py','sinir/sonuc','sinir/agirlik'),('beyaz/birlikte.py','beyaz/ek','beyaz/ek')],
 10: [('guven/deney.py','guven/sonuc','guven/agirlik'),('kanit/deney.py','kanit/sonuc','kanit/agirlik')]
}
TESTS = {
 8: [('sinama.py','tepe/sonuc'),('hiz.py','tepe/hiz'),('bellek/deney.py','bellek/sonuc'),
     ('seviye/deney.py','seviye/sonuc'),('akis/denetle.py','akis/denetim'),('akis/deney.py','akis/sonuc')],
 9: [('bellek/deney.py','bellek/sonuc'),('beyaz/teyit.py','beyaz/teyit')]+[
     ('sinama.py '+x,'son/'+x) for x in ['motion','motion_reverse','main','reverse','past']],
 10: [('ani/deney.py','ani/sonuc'),('ortak.py tune','ayar'),('cift.py','cift'),('ortak.py past','son/past'),
      ('veri/ara.py','son/ara')]+[('final_test.py '+str(i)+(' --reverse' if r else ''),f'son/{i}_'+('reverse' if r else 'main'))
      for i in (5,6,7) for r in ([False] if i==5 else [False,True])]
}
READS = {8:['onceki/dinle.py','dinle.py --dar','dinle.py --dar --ters'],
         9:['dinle.py','dinle.py --ters','dinle.py --ogrenilen','dinle.py --ters --ogrenilen'],
         10:['dinle.py']}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def version_dir(root,v):
    """Önceki deney modüllerinin bu kayıt içindeki konumu."""
    return root / ('onceki/'*(N-v) if v>=7 else 'onceki/'*(N-7)+'kaynak')

def array_digest(file):
    """ZIP sıkıştırmasından bağımsız olarak ad, tür, boyut ve değerleri denetle."""
    import numpy as np
    h=hashlib.sha256()
    with np.load(file,allow_pickle=False) as z:
        for key in sorted(z.files):
            value=z[key]
            h.update(repr((key,value.dtype.str,value.shape)).encode('utf-8')+b'\n')
            h.update(value.tobytes(order='C'))
    return h.hexdigest()

def compare_data(root):
    import json
    expected=json.loads((HERE/'olcum_ozetleri.json').read_text(encoding='utf-8'))
    generated={p.relative_to(root).as_posix() for p in root.rglob('*.npz')}
    assert generated==set(expected),generated.symmetric_difference(expected)
    for key,value in expected.items():
        assert array_digest(root/key)==value,key+' ölçü farkı'
    for file in HERE.rglob('*.csv'):
        if file.name=='fsdd_kaynak.csv':continue
        assert file.read_bytes()==(root/file.relative_to(HERE)).read_bytes(),file.name
    if N>=9:
        assert (version_dir(root,9)/'veri/ton.json').read_bytes()==(version_dir(HERE,9)/'veri/ton.json').read_bytes()
    print(f'{len(expected)} ölçüm tablosu ve kaynak listeleri doğrulandı.',flush=True)

def prepare(root,wav,call):
    # Kaynak dizini yalnız okunur. Geçici kopyadaki kaynak CSV’lerini sıfırdan üret.
    for item in root.rglob('*.csv'):
        if (item.name.startswith('grup') or item.name=='kaynak.csv'):
            item.unlink()
    f6=version_dir(root,6)
    print('BAG-0006 • frekans ve enerji ölçümleri',flush=True)
    call(f6,['frekans/hazirla.py',wav,'--output','frekans/olcum.npz'])
    call(f6,['karar/hazirla.py',wav,'karar'])
    call(f6,['aktarim/hazirla_ek.py',wav,'--output','aktarim/ek.npz'])
    call(f6,['veri/kontrol.py'])
    f8=version_dir(root,8)
    print('BAG-0008 • tepe adresleri ve hız değişimi',flush=True)
    call(f8,['tepe/hazirla.py',wav,'--out','veri'])
    call(f8,['tepe/hiz_veri.py',wav,'--out','veri/hiz.npz'])
    call(f8,['veri/kontrol.py'])
    if N>=9:
        f9=version_dir(root,9)
        print('BAG-0009 • ek ölçümler ve dönüşümler',flush=True)
        call(f9,['veri/hazirla.py',wav,'--out','veri'])
        call(f9,['veri/ek.py',wav,'--out','veri'])
    if N>=10:
        print('BAG-0010 • ortak parazit ve tekrar ölçümleri',flush=True)
        call(root,['veri/kaynak.py',wav,'--out','veri'])
        call(root,['veri/tekrar.py',wav,'--out','veri'])


def run(workers,quick):
    if not __debug__:
        raise RuntimeError('Python doğrulamaları açık olmalı.')
    manifest=HERE/'SHA256SUMS'
    if manifest.exists():
        for line in manifest.read_text().splitlines():
            h,name=line.split('  ',1)
            path=(HERE/name).resolve()
            assert path.is_relative_to(HERE) and digest(path)==h,name
        print('Dosya özetleri doğrulandı.',flush=True)
    from fsdd import recordings
    wav=recordings().resolve()
    for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
        os.environ[name]='1'
    env=os.environ.copy()
    with tempfile.TemporaryDirectory() as temp, ThreadPoolExecutor(max_workers=workers) as pool:
        root=Path(temp)/'deney'
        shutil.copytree(HERE,root,ignore=shutil.ignore_patterns('*.bin','*.npz','*.wav','__pycache__','.git','recordings'))
        def call(folder,command):
            subprocess.run([sys.executable,'-B',*command],cwd=folder,env=env,check=True,stdout=subprocess.DEVNULL)
        prepare(root,wav,call)
        def execute(job):
            v,cmd,out,model=job
            wd=version_dir(root,v)
            target=Path(temp)/(str(v)+'-'+out.replace('/','-')+'.json')
            args=[*cmd.split(),'--output',str(target)]
            if model:
                path=wd/(model+'.bin')
                args.extend(['--train-to' if model=='ortak/eylem' else '--weights',str(path)])
            call(wd,args)
            assert target.read_bytes()==(wd/(out+'.json')).read_bytes(),(v,out)
            if model:
                assert digest(path)==EXPECTED[v][model],(v,model)
            print(f'BAG-{v:04d} • {out}.json aynı'+(' • model doğrulandı' if model else ''),flush=True)
        # Bir sonraki aşama yalnız doğrulanmış modelleri kullanır.
        for v in range(7,N+1):
            tasks=[(v,*p) for p in PLANS[v] if p[2] in EXPECTED[v]]
            if v==7:
                for task in tasks:execute(task)
            elif v==9 and len(tasks)==4:
                list(pool.map(execute,tasks[:3]))
                execute(tasks[3])
            else:
                list(pool.map(execute,tasks))
        # Bu sorguların sırası, öğrenilmiş seçimlerden sonra belli olur.
        for v,cmd,out in [(9,'beyaz/teyit.py','beyaz/teyit'),(10,'veri/ara.py','son/ara')]:
            if v<=N:
                target=Path(temp)/f'ozel{v}.json'
                call(version_dir(root,v),[cmd,'--wav',wav,'--output',target])
                assert target.read_bytes()==(version_dir(root,v)/(out+'.json')).read_bytes(),out
        compare_data(root)
        if N>=9:
            call(root,['veri/kontrol.py'])
        for cmd in READS[N]:
            call(root,cmd.split())
        print('Veri ve örnek okumalar doğrulandı.',flush=True)
        if quick:return
        list(pool.map(execute,[(N,cmd,out,None) for cmd,out in TESTS[N]]))
        print(f'BAG-{N:04d} • {len(TESTS[N])+len(EXPECTED[N])} sonuç ve gerekli {sum(map(len,EXPECTED.values()))} model doğrulandı.',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--is',dest='workers',type=int,default=2)
    parser.add_argument('--hizli',action='store_true')
    args=parser.parse_args()
    if args.workers<1:parser.error('İş sayısı pozitif olmalı.')
    run(args.workers,args.hizli)
