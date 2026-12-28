"""Hazır örnek dosyadaki sorguları Python RelativeRing ve derlenen C okuyucuyla karşılaştır."""
import sys
sys.dont_write_bytecode=True
import importlib.util, pathlib, struct, subprocess, tempfile, zlib, hashlib
import numpy as np
P=pathlib.Path
reader=P(__file__).resolve().with_name('oku.c')
example=P(sys.argv[1])
module=P(sys.argv[2]) if len(sys.argv)>2 else example.resolve().parent.parent/'bellek.py'
spec=importlib.util.spec_from_file_location('bellek',module)
b=importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
data=example.read_bytes()
bank=b.RelativeRing.load(data)
assert bank.b==4
print("Örnek SHA-256",hashlib.sha256(data).hexdigest())
def check(exe,f,sense,q,expected,code=0):
    result=subprocess.run([str(exe),str(f),sense,q],capture_output=True,text=True)
    if result.returncode!=code or result.stdout.strip()!=expected:
        raise ValueError((result,expected,code))
def checksum(buf):
    return buf[:60]+struct.pack('<I',zlib.crc32(buf[:60]+buf[64:]))+buf[64:]
with tempfile.TemporaryDirectory() as d:
    exe=P(d)/'oku'
    f=P(d)/'kontrol.avb'
    subprocess.run(['cc','-std=c99','-Os','-Wall','-Wextra','-Werror','-pedantic',str(reader),'-o',str(exe)],check=True)
    r=np.random.default_rng(803041)
    times,flags,features=bank.rows()
    for i,sense in enumerate(['image','audio']):
        x=features[:,24:] if i else features[:,:24]
        # Bütün kayıtlar, bozulmuş kopyaları ve hazırlanan yeni ipuçları.
        qlist=np.concatenate((x,x+r.normal(0,.12,x.shape).astype('f'),r.uniform(-1,1,x.shape).astype('f')),axis=0)
        rejected=0
        for q in qlist:
            ret=bank.recall(q,sense)
            if ret is None:
                expected="RET";rejected+=1
            else:
                tick,other=ret
                expected=str(tick)+' '+b.encode(other,4).hex()
            check(exe,example,sense,b.encode(q,4).hex(),expected)
        print(sense,len(qlist),"eşleşti, ret",rejected)
    n=0
    def verify(buf,expected='RET',status=0):
        global n
        f.write_bytes(buf)
        check(exe,f,'image','00'*12,expected,status)
        n+=1
    # Bozuk CRC, eksik ve fazla bayt, semantik olarak geçersiz ama CRC'si doğru başlıklar.
    for j in [20,62,127,len(data)-1]:
        v=bytearray(data);v[j]^=1
        verify(v,'',2)
    verify(data[:-1],'',2);verify(data+b'\0','',2)
    for j,v in [(0,0),(4,1),(5,3),(6,33),(8,0),(16,1),(28,0),(32,1),(36,1),(64,4)]:
        buf=bytearray(data);buf[j]=v
        verify(checksum(buf),'',2)
    for val in [float("nan"),float("inf"),-.01,1.01]:
        buf=bytearray(data);struct.pack_into('<f',buf,20,val)
        verify(checksum(buf),'',2)
    for sense,hexstr in [('vision','00'*12),('image','gg'*12),('audio','00'*12)]:
        check(exe,example,sense,hexstr,'',1);n+=1
    invalid=n
    m=b.RelativeRing(4,3,(np.float32(1/3),.9))
    a=bytes.fromhex('10'+'00'*11+'ab'*16)
    c=bytes.fromhex('11'+'10'+'00'*10+'ff'*16)
    verify(m.dump())
    m.raw_put(a,77);verify(m.dump())
    m.raw_put(c,83,1);verify(m.dump())
    m.raw_put(c,99);verify(m.dump()) # 1/3 eşikle aynı
    m.thresholds=(np.nextafter(np.float32(1/3),np.float32(1)),.9)
    verify(m.dump(),'77 '+'ab'*16)
    m.raw_put(a,2**24-1);verify(m.dump(),str(2**24-1)+' '+'ab'*16)
    m.raw_put(a,4);verify(m.dump()) # eşit iki uzaklık
    m.raw_put(bytes(28),1);m.raw_put(bytes(28),2);verify(m.dump())
    print("Hatalı dosya veya komut",invalid,"reddedildi. Ek sınır kontrolleri",n-invalid,"geçti.")
