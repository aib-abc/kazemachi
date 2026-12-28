"""Per-subframe static and articulated geometry clearance for the matching takes.
Coordinates in m, 0 is the lens centre. Includes ship rig and the pitching skiff.
"""
from landfall import *
import clearance,sys,argparse
from clearance import cKDTree
def near(sc,freq=60,threshold=1.89,start=0.,end=60.,save=False,wanted=(),skip=()):
    stats=metrics(sc); print(stats,flush=True)
    ts=np.arange(round(start*freq),round(end*freq)+1,dtype='f8')/freq
    pos=V([view(sc,t)[0] for t in ts]);tree=cKDTree(pos);rep=[]
    def log(label,d,priority=None):
        if np.min(d)>=threshold-.00001:return
        use=threshold-.00001
        slices=np.where(np.diff(np.r_[False,d<use,False].astype(int))!=0)[0].reshape(-1,2)
        ranges=[]
        for a,b in slices:
            k=a+np.argmin(d[a:b])
            ranges.append([round(ts[a],3),round(ts[k],3),round(ts[b-1],3),round(float(d[k]),5)])
        n=np.argmin(d)
        rep.append(dict(id=label,minimum=round(float(d[n]),6),t=round(ts[n],4),position=pos[n].round(3).tolist(),near=ranges))
        print('%-13s %7.4f @%7.3f'%(label,d[n],ts[n]),pos[n].round(3),str(ranges[:6]),flush=True)
    def sweep(v,f,name,support):
        p,r=zip(*(support(t) for t in ts))
        local=np.einsum('ni,nij->nj',pos-V(p),V(r))
        log(name,clearance.sample(local,cKDTree(local),v[f,:3],threshold))
    for obj in world(sc)['groups']:
        kind=obj['kind'];key=obj['key']
        if wanted and key not in wanted or key in skip or kind=='surf':continue
        if kind=='boat':
            prm=obj['params'];base=V([prm[0],prm[1],0.]);vel=prm[5]*V([cos(prm[2]),sin(prm[2]),0.])
            if np.min(np.linalg.norm(pos-base-ts[:,None]*vel,axis=1))>prm[3]*1.8+threshold:continue
            v,f=geom(sc,obj)
            sweep(v,f,key,lambda t:sailpose(prm,t))
        elif key in MOVES:
            v,f=geom(sc,obj)
            sweep(v,f,key,lambda t:mount(key,t))
        else:
            if not np.any(np.all((pos+threshold+2.5>V(obj['low']))&(pos-threshold-2.5<V(obj['high'])),axis=1)):continue
            v,f=geom(sc,obj)
            if kind=='laundry':d=clearance.sample(pos,tree,v[f],threshold,ts)
            else:d=clearance.sample(pos,tree,v[f,:3],threshold)
            log(key,d)
        del v,f
    if sc==1 and not wanted:
        import campana
        for j,(v,f) in enumerate(campana.ironwork()):
            sweep(v,f,'toll%d'%j,lambda t:(campana.AXLE,campana.pendulum(t)[j]))
    if save:
        assert not wanted and not skip and not start and end==60 and freq>=60
        (ROOT/'work'/f'landfall{sc}.json').write_text(json.dumps(dict(motion=stats,rate=freq,radius=threshold,checks=rep),indent=1,ensure_ascii=False),encoding='utf8')
    return rep
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('scenes',nargs='+',type=int)
    p.add_argument('-a',type=float,default=0.)
    p.add_argument('-b',type=float,default=60.)
    p.add_argument('-r',type=float,default=1.42)
    p.add_argument('-n',type=int,default=24)
    p.add_argument('--only',nargs='+',default=[])
    p.add_argument('--skip',nargs='+',default=[])
    p.add_argument('--save',action='store_true')
    a=p.parse_args()
    for i in a.scenes:near(i,a.n,a.r,a.a,a.b,a.save,a.only,a.skip)
