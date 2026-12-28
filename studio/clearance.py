"""Offline triangle-level camera clearance checks, in metres.
For each primitive: find candidate time samples by its enclosing sphere, then
compute closest point using all three edge segments and the interior.
"""
from surface import *
from ships import sailpose
from trajectory import route,view,stats
from scipy.spatial import cKDTree
def dot(a,b):return np.einsum('ij,ij->i',a,b)
def dist(p,verts):
    a,b,c=verts.transpose(1,0,2)
    e,f=b-a,c-a
    n=np.cross(e,f);q=p-a
    def segment(u,v):
        l=v-u;k=p-u
        num=np.clip(dot(l,k)/np.maximum(1e-20,dot(l,l)),0.,1.)
        d=k-num[:,None]*l
        return dot(d,d)
    s=dot(n,n)
    t=dot(q,n)**2/np.maximum(1.e-18,s)
    bc=dot(np.cross(e,q),n)
    ca=dot(np.cross(q,f),n)
    interior=(bc>=0)&(ca>=0)&((bc+ca)<=s)&(s>1.e-14)
    return np.where(interior,t,np.minimum(segment(a,b),np.minimum(segment(b,c),segment(c,a))))
def deform(tri,ts):
    q=tri[:,:,:3].copy()
    uv=tri[:,:,6:8]
    fx=tri[:,:,12:]
    t=ts[:,None]
    u,v=uv[:,:,0],uv[:,:,1]
    psi=t*3.4+fx[:,:,1]+u*6.99+v*2.56
    curl=.54*np.sin(psi)+.32*np.sin(psi*1.67+v*5.9)+.16*np.cos(psi*2.78+u*3.71)
    env=fx[:,:,0]*(tri[:,:,11]==16.)
    q[:,:,0]+=env*fx[:,:,2]*curl
    q[:,:,1]+=env*fx[:,:,3]*curl
    q[:,:,2]+=env*(.31-.293*np.sin(psi+u*3.))
    return q
def sample(pts,tree,verts,rmax,timed=None):
    margin=2.03 if timed is not None else 0.
    near=np.full(len(pts),float(rmax)**2)
    lower=pts.min(0)-rmax-margin;upper=pts.max(0)+rmax+margin
    for begin in range(0,len(verts),60000):
        v=verts[begin:begin+60000,:,:3]
        broad=((v.min(1)<upper)&(v.max(1)>lower)).all(1)
        v=v[broad]
        if len(v)==0:continue
        pivots=v.mean(1)
        radius=np.linalg.norm(v-pivots[:,None],axis=2).max(1)+rmax+margin
        mind=tree.query(pivots,k=1,distance_upper_bound=radius.max()+.01)[0]
        select=(mind<radius)
        v=v[select]
        if not len(v):continue
        if timed is not None:records=verts[begin:begin+60000][broad][select]
        ptinds=tree.query_ball_point(pivots[select],radius[select])
        count=np.asarray(list(map(len,ptinds)))
        if not np.sum(count):continue
        times=np.concatenate(ptinds).astype(int)
        indices=np.repeat(np.arange(len(v)),count)
        for i in range(0,len(times),160000):
            j=times[i:i+160000]
            idx=indices[i:i+160000]
            d=dist(pts[j],v[idx] if timed is None else deform(records[idx],timed[j]))
            np.minimum.at(near,j,d)
    return np.sqrt(near)
def examine(sc,rate=60,threshold=5.,extra=None,clip=None,report=True):
    cfg=json.loads(Path('work/area%d/world.json'%sc).read_text(encoding='utf8'))
    ts=np.arange(round(rate*60)+1,dtype=float)/rate
    if clip is not None:ts=ts[(ts>=clip[0])&(ts<=clip[1])]
    xyz=np.array([view(sc,t)[0] for t in ts]) if extra is None else extra
    tree=cKDTree(xyz)
    values=[]
    for j,d in enumerate(cfg['groups']):
        if d['kind'] in ('far','surf'):continue
        v,f=load_geo(sc,d)
        if d['kind']=='boat':
            prm=d['params']
            # World broad phase with an intentionally generous sphere for the rig.
            base=V([prm[0],prm[1],0.])
            along=V([cos(prm[2]),sin(prm[2]),0.])*prm[5]
            if np.min(np.linalg.norm(xyz-base-ts[:,None]*along,axis=1))>prm[3]*1.75+threshold:continue
            o,R=zip(*(sailpose(prm,t) for t in ts))
            local=np.einsum('ni,nij->nj',xyz-V(o),V(R))
            distances=sample(local,cKDTree(local),v[f,:3],threshold)
        elif d['kind']=='laundry':distances=sample(xyz,tree,v[f],threshold,ts)
        else:distances=sample(xyz,tree,v[f,:3],threshold)
        if distances.min()>=threshold-.000001:continue
        jmin=distances.argmin()
        mask=distances<min(2.,threshold-.00001)
        ivals=np.where(np.diff(np.r_[False,mask,False].astype(int))!=0)[0].reshape(-1,2)
        critical=[[round(ts[a],3),round(ts[b-1],3),round(float(distances[a:b].min()),3)] for a,b in ivals]
        record=dict(name=d['name'],kind=d['kind'],key=d['key'],min=round(float(distances.min()),4),when=round(float(ts[jmin]),3),close=critical)
        print('%2d %-16s %6.3f at %6.3f'%(j,d['name'],distances[jmin],ts[jmin]),str(critical)[:256],flush=True)
        values.append(record)
    if report:
        name='work/area%d/clearance.json'%sc
        Path(name).write_text(json.dumps(dict(frequency=rate,parts=values),ensure_ascii=False,indent=2),encoding='utf8')
    return values
if __name__=='__main__':
    for i in sys.argv[1:]:
        i=int(i)
        stats(i)
        examine(i)
