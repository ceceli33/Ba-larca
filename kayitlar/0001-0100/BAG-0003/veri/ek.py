"""Yeni ses kayıtları için özellikleri çıkar. Ham sesleri yeniden yayımlamaz."""
from pathlib import Path
from olcum import KNOWN,NEW,features
import csv,wave,hashlib,sys,numpy as np
def convert(root,out,final=False):
    with open(out,'w',encoding='utf8',newline='') as fh:
        writer=csv.writer(fh,lineterminator='\n')
        for speaker in (NEW if final else KNOWN+NEW):
            for y in range(10):
                for n in ((11,12,13,14) if final else (8,9,10)):
                    name=f'{y}_{speaker}_{n}.wav'
                    with wave.open(str(root/name)) as f:
                        assert (f.getnchannels(),f.getsampwidth(),f.getframerate())==(1,2,8000)
                        data=f.readframes(f.getnframes())
                    writer.writerow([name,hashlib.sha256(data).hexdigest(),*features(np.frombuffer(data,'<i2'))])
if __name__=='__main__':convert(Path(sys.argv[1]),sys.argv[2], '--son' in sys.argv)
