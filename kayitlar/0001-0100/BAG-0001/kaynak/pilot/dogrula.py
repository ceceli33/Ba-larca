"""Deneyleri geçici bir klasöre al, kaydedilmiş adetleri yeniden üret."""
import subprocess,sys,tempfile,shutil,json
from pathlib import Path
root=Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_text(encoding='utf-8'))
def check():
    with tempfile.TemporaryDirectory() as temp:
        tmp=Path(temp)
        for folder,prog,dest in [('piksel','pilot','sonuc'),('piksel','negatif','negatif'),
             ('piksel','iz','iz'),('piksel','ani','ani'),('zaman_piksel','zaman','sonuc')]:
            out=tmp/folder
            out.mkdir(exist_ok=True)
            for f in (root/folder).glob('*.py'):
                shutil.copyfile(f,out/f.name)
            fname=dest+'.json'
            ref=read(root/folder/fname)
            p=out/fname
            if p.exists(): p.unlink()
            subprocess.run([sys.executable,'-B',prog+'.py'],cwd=out,check=True,stdout=subprocess.DEVNULL)
            obs=read(p)
            if dest=='sonuc' and folder=='zaman_piksel':
                for key in ref:
                    if isinstance(ref[key],(list,dict)) and obs[key]!=ref[key]:
                        raise ValueError((prog,key,'Ayrıntılarda fark var, NumPy sürümünü denetleyin'))
                if obs==ref:
                    print(prog,'tüm JSON aynı')
                else:
                    print(prog,'ayrıntılar aynı, üst bilgi farkı', [k for k in ref if obs[k]!=ref[k]])
            else:
                if ref['counts']!=obs['counts']:
                    raise ValueError((prog,'sayımlar farklı'))
                print(prog,'toplam sayımlar aynı')
if __name__=='__main__':
    check()
