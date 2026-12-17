"""Compact list of candidate events in a tracked video: hand landings and kick peaks, with the facing."""
import json,sys,numpy as np
d=json.load(open(sys.argv[1])); fr=[f for f in d['frames'] if f['ok']]
t=np.array([f['t'] for f in fr]); W=np.array([f['world'] for f in fr])[:,:,:3]
def sm(x,k=7): return np.convolve(np.pad(x,k//2,mode='edge'),np.ones(k)/k,mode='valid')
dt=np.median(np.diff(t)); thr=float(sys.argv[2]) if len(sys.argv)>2 else 1.8
dv=W[:,23]-W[:,24]; yaw=np.degrees(np.unwrap(np.arctan2(dv[:,2],dv[:,0])))
ev=[]
for s,(sh,w) in (('L',(11,15)),('R',(12,16))):
    rel=np.stack([sm(W[:,w,c]-(W[:,11,c]+W[:,12,c])/2) for c in range(3)],1)
    v=sm(np.linalg.norm(np.gradient(rel,axis=0),axis=1)/dt)
    for i in range(2,len(t)-2):
        if v[i]>thr and v[i]==v[max(0,i-20):i+21].max():
            j=i
            while j<len(t)-1 and v[j]>0.3*v[i]: j+=1
            ev.append((t[j],'%s hand lands (speed %.1f) reach %.2f height %+.2f'%(s,v[i],np.linalg.norm(W[j,w]-W[j,sh]),-(W[j,w,1]-W[j,sh,1])),yaw[j]))
for s,(hp,an) in (('L',(23,27)),('R',(24,28))):
    h=sm(-(W[:,an,1]-W[:,hp,1]),9)       # ankle height relative to its hip (negative = below)
    base=np.median(h)
    for i in range(10,len(t)-10):
        if h[i]>base+0.22 and h[i]==h[max(0,i-25):i+26].max():
            ev.append((t[i],'%s FOOT KICK peak, foot %.2f above standing'%(s,h[i]-base),yaw[i]))
for e in sorted(ev): print('%6.2f  yaw %5.0f  %s'%(e[0],e[2],e[1]))
