"""Swept wing clearance at 60 Hz and halfway through each shutter interval.
Use a conservative support test for the entire animated convex hull against the
nearest point on each world triangle. The hull contains every articulated plate.
The sparse dynamic deck tests take place in ship-local space.
"""
import sys,os,math,json
import numpy as np
from pathlib import Path
from scipy.spatial import cKDTree,ConvexHull
from functools import lru_cache
from landfall import ROOT,V,world,geom,dragon,route
from ships import sailpose
from clearance import dot

def closest(p,v):
    a,b,c=v.transpose(1,0,2)
    u=b-a;w=c-a;r=p-a
    q=np.cross(u,w)
    def segment(x,y):
        z=y-x
        dp=p-x
        s=np.clip(dot(z,dp)/np.maximum(dot(z,z),1.e-20),0.,1.)
        return dp-z*s[:,None]
    minimum=segment(a,b)
    for d in [segment(b,c),segment(c,a)]:
        take=dot(d,d)<dot(minimum,minimum)
        minimum[take]=d[take]
    s=dot(q,q)
    i=dot(np.cross(u,r),q);j=dot(np.cross(r,w),q)
    on=(i>=0.)&(j>=0.)&(i+j<=s)&(s>1.e-14)
    minimum[on]=q[on]*(dot(q[on],r[on])/s[on])[:,None]
    return minimum

def mission(freq=120):
    cache=Path(os.getenv('TIDE_CACHE',str(ROOT/'work')))/'motion5'
    local=np.load(cache/'dragon_local.npy',mmap_mode='r')
    assert len(local)==2701 and freq==120
    major=max(np.linalg.norm(x,axis=1).max() for x in local)
    t=np.arange(15*freq,60*freq+1,dtype='f8')/freq
    xyz,r=map(np.asarray,zip(*(dragon(s) for s in t)))
    @lru_cache(1500)
    def shape(k):
        a=local[k//2]
        p=V((a+local[k//2+1])*.5 if k%2 else a)
        hull=ConvexHull(p)
        return p[hull.vertices]
    def segment(frame,faces,center,axes):
        # Each facet chooses its own normal, from its closest point to the
        # creature origin. Project the hull onto that separating direction.
        vec=closest(center,faces)
        d=np.linalg.norm(vec,axis=1)
        taken=d<limit
        if not taken.any(): return limit
        vec=vec[taken];d=d[taken];frame=frame[taken]
        norm=vec/np.maximum(1.e-10,d[:,None])
        turn=np.einsum('ij,ijk->ik',norm,axes[taken])
        bound=limit
        for j in np.unique(frame):
            mask=frame==j
            far=np.min(turn[mask]@shape(int(j)).T,axis=1)
            trial=float(np.min(d[mask]+far))
            if trial<bound:
                bound=trial
                if trial<record[0]:
                    record[:]=[trial,float(t[j])]
        return bound
    stats={}
    margin=2.35
    limit=major+margin
    report={'shapes':len(local),'frequency':freq,'radius':float(major),'threshold':margin,'groups':stats}
    print('Conservative radius',major,'frames',len(t),flush=True)
    for ob in world(5)['groups']:
        k=ob['key']
        if ob['kind']=='surf':continue
        if ob['kind']=='boat':
            prm=ob['params']
            track=V([prm[0],prm[1],0.])+t[:,None]*V([math.cos(prm[2]),math.sin(prm[2]),0])*prm[5]
            if np.linalg.norm(xyz-track,axis=1).min()>limit+prm[3]*1.79:continue
            offset,m=map(np.asarray,zip(*(sailpose(prm,sec) for sec in t)))
            p=np.einsum('ij,ijk->ik',xyz-offset,m)
            axes=np.einsum('nji,njk->nik',m,r)
        else:
            p=xyz;axes=r
            if not np.any(np.all((p>V(ob['low'])-limit)&(p<V(ob['high'])+limit),1)):continue
        v,f=geom(5,ob);v=v[:,:3]
        tree=cKDTree(p)
        record=[limit,None]
        for start in range(0,len(f),48000):
            tri=v[f[start:start+48000]].astype('f8')
            c=tri.mean(axis=1)
            radius=np.linalg.norm(tri-c[:,None,:],axis=2).max(axis=1)+limit+.0001
            ix=tree.query(c,distance_upper_bound=radius.max())[0]<radius
            if not ix.any():continue
            tri,c,radius=tri[ix],c[ix],radius[ix]
            for first in range(0,len(tri),1360):
                sub=slice(first,first+1360)
                targets=tree.query_ball_point(c[sub],radius[sub])
                indices=np.repeat(np.arange(len(targets)),[len(u) for u in targets])
                if len(indices)==0:continue
                q=np.concatenate(targets).astype(int)
                for a in range(0,len(q),19000):
                    z=slice(a,a+19000)
                    segment(q[z],tri[sub][indices[z]],p[q[z]],axes[q[z]])
        if record[1] is not None:
            print(k,record,flush=True)
            stats[k]=record
    print('Hull support',shape.cache_info(),flush=True)
    (ROOT/'work/wing_room.json').write_text(json.dumps(report,indent=1),encoding='utf8')
if __name__=='__main__':mission()
