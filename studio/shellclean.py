"""Remove tiny, physically unsupported isolated components left by isosurfacing."""
from surface import *
def prune(v,f):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n=len(v)
    graph=coo_matrix((np.ones(2*len(f),'u1'),(f[:,:2].ravel(),f[:,1:].ravel())),shape=(n,n))
    k,labels=connected_components(graph,directed=False)
    if k<2:return v,f,np.ones(n,bool)
    keep=np.bincount(labels)[labels]>120
    remap=np.cumsum(keep,dtype='i4')-1
    return v[keep],remap[f[keep[f[:,0]]]],keep
if __name__=='__main__':
    a=Path('work/area5')
    for file in ['shell.json','world.json']:
        cfg=json.loads((a/file).read_text(encoding='utf8'))
        for g in cfg['groups'][:5]:
            v,f=load_geo(5,g)
            v,f,k=prune(v,f)
            if not k.all():
                print(g['key'],'isolated vertices removed',sum(~k))
                np.savez(a/(g['key']+'.npz'),v=v,f=f)
            g.update(count=len(v),triangles=len(f),low=v[:,:3].min(0).tolist(),high=v[:,:3].max(0).tolist())
        (a/file).write_text(json.dumps(cfg,indent=2,ensure_ascii=False),encoding='utf8')
