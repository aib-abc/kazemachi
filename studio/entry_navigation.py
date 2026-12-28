"""Read-only swept-envelope audit on the companion flights.
Project the moving hull's complete mesh including rope, sailcloth and yardarm
onto oblique planes. A rigid surface is separated if any plane places all
three of its vertices outside. False alarms are checked group by group."""
import numpy as np, math, sys,json
from scipy.spatial import ConvexHull
from itertools import product
from landfall import ROOT, MOVES,RIGS,DISTANT,world,geom,mount,sailpose,skiff,reach
from functools import lru_cache
from types import SimpleNamespace
from pathlib import Path
from surface import V
def reduced(v):
    pts=np.ascontiguousarray(v[:,:3],dtype='f8')
    return pts[ConvexHull(pts,qhull_options='QJ').vertices]
def wave(sc):
    cfg=world(sc)
    alg=[o for o in cfg['groups'] if o['kind']=='boat']
    linked={o['key']:o for o in cfg['groups'] if o['key'] in MOVES}
    from landfall import anchor
    for j,e in enumerate(alg):
        data=[reduced(geom(sc,e)[0])]
        for key,idx in RIGS.items():
            if sc==2 and idx==j and key in linked:
                p,r=anchor(key)
                data.append((reduced(geom(sc,linked[key])[0])-p)@r)
        yield SimpleNamespace(ident=j,pts=reduced(np.concatenate(data)),at=lambda t,e=e:sailpose(e['params'],t))
    if sc==1:
        yield SimpleNamespace(ident='ship',pts=reduced(geom(sc,linked['view1_1'])[0])-anchor('view1_1')[0],at=skiff)
    if sc==2:
        for key,j in DISTANT.items():
            p,r=anchor(key)
            yield SimpleNamespace(ident=key,pts=(reduced(geom(sc,linked[key])[0])-p)@r,at=lambda t,j=j:reach(j,t))
def normals():
    n=[]
    for a in np.linspace(0.,np.pi,12,endpoint=False):
        for b in np.linspace(-.444*np.pi,.444*np.pi,9):
            n.append([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)])
    return V([[1,0,0],[0,1,0],[0,0,1],*n])
def audit(sc):
    cfg=world(sc)
    boats=list(wave(sc))
    report={'sc':sc,'hulls':len(boats),'coast':{},'pair':[]}
    nt=normals()
    t=np.linspace(0.,60.,601)
    tol=.18
    for b in boats:
        c,a=map(np.array,zip(*(b.at(k) for k in t)))
        hull=b.pts@a.transpose(0,2,1)+c[:,None,:]
        b.center=c;b.axes=a
        b.low=hull.min(1);b.high=hull.max(1)
        b.lo=b.low.min(0)-tol;b.hi=b.high.max(0)+tol
        p=reduced(hull[::4].reshape(-1,3))
        v=(p@nt.T)
        b.plane=(v.min(0)-.29,v.max(0)+.29)
        print('VESSEL',b.ident,len(b.pts),'limits',np.round(b.lo,1),np.round(b.hi,1),flush=True)
        del hull,p,v
    def intersects(lo,hi,x,y):return np.all((hi>=x)&(lo<=y),axis=-1)
    def test(b,tri,depth=.18):
        close=[]
        for i in range(0,len(tri),1024):
            f=tri[i:i+1024]
            x=f@nt.T
            q=np.all((x.max(1)>b.plane[0])&(x.min(1)<b.plane[1]),axis=1)
            if q.any():close.append(f[q])
        if not close:return
        subset=np.concatenate(close)
        low=subset.min(1);high=subset.max(1)
        for j in range(len(t)):
            mask=intersects(low,high,b.low[j]-depth,b.high[j]+depth)
            if not mask.any():continue
            local=(subset[mask]-b.center[j])@b.axes[j]
            plane=b.pts@nt.T
            lo=plane.min(0)-depth;hi=plane.max(0)+depth
            for k in range(0,len(local),2048):
                f=local[k:k+2048]
                proj=f@nt.T
                take=np.all((proj.max(1)>lo)&(proj.min(1)<hi),axis=1)
                if take.any():return (t[j],take.sum(),((f[take][0].mean(0)@b.axes[j].T)+b.center[j]).round(3).tolist())
    for i,b in enumerate(boats):
        for c in boats[:i]:
            mask=intersects(c.low,c.high,b.low-tol,b.high+tol)
            if not np.any(mask):continue
            closest=100.
            at=-1
            for j in np.nonzero(mask)[0]:
                bpts=b.pts@b.axes[j].T+b.center[j]
                cpts=c.pts@c.axes[j].T+c.center[j]
                nt2=np.vstack([nt,nt@b.axes[j].T,nt@c.axes[j].T])
                pb=bpts@nt2.T;pc=cpts@nt2.T
                gap=max((pb.min(0)-pc.max(0)).max(),(pc.min(0)-pb.max(0)).max())
                if gap<closest:closest=gap;at=t[j]
            if closest<.6:
                print('Pair',b.ident,c.ident,round(closest,3),at,flush=True)
                report['pair'].append([b.ident,c.ident,round(float(closest),4),float(at)])
    for e in cfg['groups']:
        if e['kind'] in ('surf','boat') or e['key'] in MOVES:continue
        possible=[b for b in boats if intersects(np.array(e['low']),np.array(e['high']),b.lo,b.hi)]
        if not possible:continue
        v,f=geom(sc,e)
        for start in range(0,len(f),280000):
            tri=v[:,:3][f[start:start+280000]]
            lo=tri.min(1);hi=tri.max(1)
            for b in possible:
                good=intersects(lo,hi,b.lo,b.hi)
                if not good.any():continue
                q=tri[good]
                hit=test(b,q)
                if hit is not None:
                    print('Risk',sc,b.ident,e['key'],e['name'],hit,flush=True)
                    key=str(b.ident)+'-'+e['key']
                    report['coast'][key]=[float(hit[0]),int(hit[1]),hit[2]]
            del tri,lo,hi
        del v,f
    print('Audited',report,flush=True)
    (ROOT/'work'/f'entry_navigation{sc}.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':
    for i in list(map(int,sys.argv[1:])) or range(1,6):audit(i)
