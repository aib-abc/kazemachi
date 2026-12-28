"""Clear the world-space bird corridors against ships, cliffs and the pilot."""
from clearance import *
from airlife import crosses,FLOCKS
from trajectory import project
def check(sc):
    cfg=json.loads(Path('work/area%d/world.json'%sc).read_text(encoding='utf8'))
    sets=[]
    for i,(tm,_,_,n,_,half,_) in enumerate(FLOCKS[sc]):
        t=np.arange(max(0.,tm-half+.11),min(60.,tm+half-.11),1./20.)
        pos=np.array([crosses(sc,i,x) for x in t])
        vis=np.array([project(p,view(sc,x))for x,p in zip(t,pos)])
        seen=((vis[:,:,:2]>-.045)&(vis[:,:,:2]<1.045)).all(2)&(vis[:,:,2]>.0)
        shown=t[seen.any(1)]
        closest=np.linalg.norm(pos-route(sc)(t)[:,None,:3],axis=2).min()
        gap=np.linalg.norm(pos[:,:,None]-pos[:,None,:],axis=-1)+np.eye(n)*100.
        print('%d.%d alt %.1f pilot %.1f spread %.1f visible %.2f..%.2f window %.2f..%.2f'%(sc,i,pos[:,:,2].min(),closest,gap.min(),min(shown) if len(shown) else -1,max(shown) if len(shown) else -1,t.min(),t.max()))
        sets.append(np.c_[pos.reshape(-1,3),np.repeat(t,n),seen.flatten(),np.full(pos.shape[0]*n,i),np.tile(np.arange(n),len(t))])
    data=np.vstack(sets)
    tree=cKDTree(data[:,:3])
    for d in cfg['groups']:
        if d['kind']=='far':continue
        if d['kind']=='boat':
            x,y,yaw,L,style,speed,seed=d['params']
            delta=data[:,:3]-V([x,y,0.])-V([cos(yaw),sin(yaw),0.])*speed*data[:,3:4]
            test=np.linalg.norm(delta,axis=1)<1.39*L
            if not np.any(test):continue
            v,f=load_geo(sc,d)
            ts=data[test,3]
            pos,ori=zip(*(sailpose(d['params'],t) for t in ts))
            local=np.einsum('ni,nij->nj',data[test,:3]-V(pos),V(ori))
            dist=np.ones(len(data))*4.
            dist[test]=sample(local,cKDTree(local),v[f,:3],1.35)
        else:
            valid=np.all((data[:,:3]>V(d['low'])-2.)&(data[:,:3]<V(d['high'])+2.),1)
            if not valid.any():continue
            v,f=load_geo(sc,d)
            dist=sample(data[:,:3],tree,v[f,:3],1.35)
        for j in np.unique(data[dist<1.34,5]).astype(int):
            a=(dist<1.34)&(data[:,5]==j)
            print('near',sc,j,d['name'],np.round(dist[a].min(),2),'interval',np.round(data[a,3].min(),2),np.round(data[a,3].max(),2),'seen',int(data[a,4].sum()))
if __name__=='__main__':
    for k in sys.argv[1:]:check(int(k))
