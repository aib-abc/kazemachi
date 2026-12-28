"""Camera and cast intersections in the alternate harbour worlds."""
from landfall import *
import airlife,entry_birds
from trajectory import project
from clearance import sample,cKDTree
import sys
def xyz(sc,k):
    tm,_,_,n,_,half,_=entry_birds.FLOCKS[sc][k]
    times=np.arange(max(0.,tm-half+.18),min(60.,tm+half-.18),1./24.)
    pillars=V([airlife.crosses(sc,k,t) for t in times])
    d=np.linalg.norm(pillars-route(sc)(times)[:,None,:3],axis=2)
    a=np.linalg.norm(pillars[:,:,None]-pillars[:,None,:],axis=-1)+(np.eye(n)*100.)
    v=V([project(p,view(sc,t)) for p,t in zip(pillars,times)])
    visible=((v[:,:,:2]>-.05)&(v[:,:,:2]<1.05)).all(2)&(v[:,:,2]>.1)
    seen=times[visible.any(1)]
    print('%d/%d pilot %.2f group %.2f low %.2f seen %.2f..%.2f'%(sc,k,d.min(),a.min(),pillars[:,:,2].min(),min(seen,default=-1.),max(seen,default=-1.)),flush=True)
    return np.c_[pillars.reshape(-1,3),np.repeat(times,n),visible.ravel(),np.full(len(times)*n,k)]
def ships(sc,key,data,v,f,anim,radius):
    pos,r=zip(*(anim(t) for t in data[:,3]))
    q=np.einsum('ni,nij->nj',data[:,:3]-V(pos),V(r))
    return sample(q,cKDTree(q),v[f,:3],radius)
def survey(sc,wing=False):
    radius=1.075 if not wing else 10.875
    cfg=world(sc)
    if not wing:
        data=np.vstack([xyz(sc,k) for k in range(len(entry_birds.FLOCKS[sc]))])
    else:
        assert sc==5
        times=np.arange(15.,60.001,1./30.)
        pts=V([dragon(t)[0] for t in times])
        dist=np.linalg.norm(pts-route(sc)(times)[:,:3],axis=1)
        print('Dragon-pilot',round(dist.min(),3),'at',times[dist.argmin()],flush=True)
        data=np.c_[pts,times,0.*times+1.,0.*times]
    xyz0=np.ascontiguousarray(data[:,:3]);tree=cKDTree(xyz0)
    for d in cfg['groups']:
        if d['kind']=='surf':continue
        key=d['key']
        if d['kind']=='boat':
            p=d['params']
            delta=xyz0-V([p[0],p[1],0])-V([cos(p[2]),sin(p[2]),0])*p[5]*data[:,3:4]
            good=np.linalg.norm(delta,axis=1)<p[3]*1.59+radius
            if not np.any(good):continue
            v,f=geom(sc,d)
            dd=np.full(len(data),radius)
            dd[good]=ships(sc,key,data[good],v,f,lambda t:sailpose(p,t),radius)
        elif key in MOVES:
            v,f=geom(sc,d)
            dd=ships(sc,key,data,v,f,lambda t:mount(key,t),radius)
        else:
            active=np.all((xyz0>V(d['low'])-radius)&(xyz0<V(d['high'])+radius),1)
            if not active.any():continue
            v,f=geom(sc,d)
            # In a single broad scene, prefilter the large radius for the dragon.
            if wing:
                ids=np.where(tree.query(v[:,:3],distance_upper_bound=radius+18.)[0]<radius+17.95)[0]
                if not len(ids):continue
                near=np.zeros(len(v),bool);near[ids]=True
                f=f[near[f].any(1)]
            dd=sample(xyz0,tree,v[f,:3],radius)
        for k in np.unique(data[dd<radius-.001,5]).astype(int):
            near=(dd<radius-.001)&(data[:,5]==k)
            who=(sc,k,key)
            print('near',who,round(dd[near].min(),3),np.round(data[near,3].min(),3),np.round(data[near,3].max(),3),'seen',int(data[near,4].sum()),flush=True)
        del v,f
def walkers(sc):
    import residents
    t=np.arange(0.,60.,.02)
    eye=route(sc)(t)[:,:3]
    for j,person in enumerate(residents.WALKERS[sc]):
        p=V([residents.procession(person[0],sc,j,tt)[0] for tt in t])
        delta=eye-p
        delta[:,2]-=np.clip(delta[:,2],0.,1.782)
        d=np.linalg.norm(delta,axis=1)
        print('Walkers',sc,j,round(d.min(),3),round(t[d.argmin()],2),flush=True)
if __name__=='__main__':
    entry_birds.mount()
    for s in sys.argv[1:] or ['1','2','3','4','5','wing']:
        if s=='wing':survey(5,True);continue
        sc=int(s)
        survey(sc)
        if sc in (3,4):walkers(sc)
