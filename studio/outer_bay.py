"""Move the outer headland as one geological unit with its rooted vegetation.
Positions in the flight scene are left unchanged. The source ranges correspond
to four formations in skeleton_set.cliffs, before the final stratification."""
import json
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,csgraph
import cabinet
from surface import Shape,load_geo
def sections(f,n):
    a,b,c=f.T
    M=coo_matrix((np.ones(2*len(a),'u1'),(np.r_[a,b],np.r_[b,c])),shape=(n,n)).tocsr()
    return csgraph.connected_components(M,directed=False)
def shapes(trace=False):
    base=cabinet.folder(2).parent
    world=json.loads((base/'world.json').read_text(encoding='utf8'))
    clean=np.load(base/'part009.npz')['v']
    assert len(clean)==166028
    kd=cKDTree(clean[:,:3])
    off=np.asarray(cabinet.get(2)['headland'],'f4')
    for j in [10,11,57,58,62]:
        item=world['groups'][j-1]
        v,f=load_geo(2,item)
        n=len(v)
        if j==58:
            # Each sprig belongs to one of the small hand-laid crack faces,
            # even if that face happens to be nearer a second outcrop.
            num,part=sections(f,n)
            _,idx=fissure.query(v[:,:3])
            move=(np.bincount(part,weights=assigned[idx])/np.bincount(part)>.5)[part]
        elif j==11:
            assert n==212054
            move=(np.arange(n)>=140490)&(np.arange(n)<176622)
        else:
            # Keep all faces in a connected component together. At an
            # overlapping rock shelf the majority of exact control points
            # anchors the mesh to the formation it was generated from.
            num,part=sections(f,n)
            _,ids=kd.query(v[:,:3],workers=2)
            match=(ids>=98658)&(ids<129438)
            ratio=np.bincount(part,weights=match)/np.bincount(part)
            move=ratio[part]>.5
            if trace:
                print(j,'parts',num,'split',np.count_nonzero((ratio>0)&(ratio<1)),
                    int(move.sum()),'count',n,'bounds',v[move,:3].min(0),v[move,:3].max(0),flush=True)
        assert not np.diff(move[f],axis=1).any()
        if not np.any(move):raise RuntimeError(j)
        if j==57:fissure=cKDTree(v[:,:3].copy());assigned=move.copy()
        v[move,:3]+=off
        g=Shape('外湾 · '+item['name'])
        g.chunks=[v];g.faces=[f];g.n=n;g.tris=len(f)
        yield g,item['kind']
if __name__=='__main__':
    for shape,kind in shapes(True):print(shape.name,kind,shape.tris,flush=True)
