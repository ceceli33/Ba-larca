"""Query worker. Receives only cue bytes, no labels or world generator."""
import sys,numpy as np
from model import Net
net=Net.load('bag8.bin')
raw=np.frombuffer(sys.stdin.buffer.read(),'i1')
if sys.argv[1]=='many':
    for x in raw.reshape(-1,28):
        y=net.many(x)
        sys.stdout.buffer.write(len(y).to_bytes(4,'little')+y.tobytes())
    sys.exit()
if sys.argv[1]=='pair':
    q=raw.reshape(-1,2,28)
    y,a=net.recall(0,q[:,0],q[:,1])
else:
    q=raw.reshape(-1,29)
    y=np.empty((len(q),5,28),'i1');a=np.empty(len(q),bool)
    assert ((q[:,0]>=0)&(q[:,0]<5)).all()
    for c in range(5):
        i=np.flatnonzero(q[:,0]==c)
        if len(i): y[i],a[i]=net.recall(c,q[i,1:])
sys.stdout.buffer.write(y.tobytes()+a.tobytes())
