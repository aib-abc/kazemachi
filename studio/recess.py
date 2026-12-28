"""Elevation and setback survey for the coastal districts. Units in metres."""
from surface import *
from collections import defaultdict,Counter
from crowns import sites
class Terrain:
    def __init__(self,root,source,axes=(0,1,2),pitch=7.97):
        self.pitch=pitch
        chunks=[]
        for k in source:
            q=np.load(root/(('part%03d'%k if isinstance(k,int) else k)+'.npz'))
            v=q['v'][:,list(axes)]; f=q['f'].reshape(-1,3)
            chunks.append(v[f])
        a,b,c=np.vstack(chunks).transpose((1,0,2)).astype('f8')
        b=b-a;c=c-a
        det=b[:,0]*c[:,1]-b[:,1]*c[:,0]
        mask=np.abs(det)>1.e-7
        a=a[mask];b=b[mask];c=c[mask];det=det[mask]
        mi=a+np.minimum(0.,np.minimum(b,c));ma=a+np.maximum(0.,np.maximum(b,c))
        low=np.floor(mi[:,:2]/pitch).astype('i4')
        high=np.floor(ma[:,:2]/pitch).astype('i4')
        width=high+1-low
        width0=width[:,0]
        n=width0*width[:,1]
        idx=np.repeat(np.arange(len(n),dtype='i4'),n)
        shift=np.arange(len(idx))-np.repeat(np.cumsum(n)-n,n)
        key=(low[idx,0]+shift%width0[idx])*65536+(low[idx,1]+shift//width0[idx])
        order=np.argsort(key)
        ids=idx[order];key=key[order]
        bins,begin=np.unique(key,return_index=True)
        self.sectors={k:ids[i:j] for k,i,j in zip(bins,begin,np.r_[begin[1:],len(ids)])}
        self.a,self.b,self.c,self.det=a,b,c,det
    def at(self,xy,empty=-555.,highest=True):
        xy=V(xy)
        out=np.zeros(xy.shape[:-1]).ravel()+empty
        p=xy.reshape(-1,2)
        k=np.floor(p/self.pitch).astype('i4')
        k=k[:,0]*65536+k[:,1]
        order=np.argsort(k)
        bins,i=np.unique(k[order],return_index=True)
        a,b,c,denom=self.a,self.b,self.c,self.det
        for key,start,end in zip(bins,i,np.r_[i[1:],len(k)]):
            ix=self.sectors.get(key)
            if ix is None:continue
            stride=max(32,200000//len(ix))
            for j in range(start,end,stride):
                sl=order[j:min(j+stride,end)]
                x=p[sl,0,None]-a[ix,0]
                y=p[sl,1,None]-a[ix,1]
                u=(x*c[ix,1]-y*c[ix,0])/denom[ix]
                v=(y*b[ix,0]-x*b[ix,1])/denom[ix]
                hit=(u>=-1.e-7)&(v>=-1.e-7)&(u+v<=1.0000001)
                val=a[ix,2]+u*b[ix,2]+v*c[ix,2]
                if highest:out[sl]=np.where(hit,val,empty).max(1)
                else:out[sl]=np.where(hit,val,empty).min(1)
        return out.reshape(xy.shape[:-1])
coastKeys=[None,3,9,18,29]
def lotgrid(lots,n=11):
    patch=[]
    uv=coords(n,n)-.5
    for house in lots:
        xy=uv*V([house['w']+.61,house['d']+.61])
        patch.append(xy@rotation(house['a'])[:2,:2].T+V(house['p'][:2]))
    return V(patch)
def whence(sc,root=None,rocks=None,save=True):
    root=root or Path('work/area%d'%sc)
    hs=json.loads((root/'parcels.json').read_text(encoding='utf8'))
    zmap=Terrain(root,[coastKeys[sc]] if rocks is None else rocks)
    p=lotgrid(hs,15);zb=zmap.at(p)
    q=np.array([d['p'][2] for d in hs])[:,None,None]
    span=V([d['h'] for d in hs])[:,None,None]
    roof=q+span
    partial=zb-(roof-.031)
    behind=zb-q
    hidden=(partial>=.0).mean((1,2))
    dirt=(behind>.05).mean((1,2))
    # Run the four separating axes of each house against the clock towers.
    for i,h in enumerate(hs):
        h.update(through=round(float(hidden[i]),5),floor=round(float(dirt[i]),5),
                  depth=round(float(partial[i].max()),3))
        h['tower']=0.
        for x,y,z,k,a,f,s in sites(sc):
            one=rotation(a)[:2,:2]
            two=rotation(h['a'])[:2,:2]
            basis=np.column_stack([one,two])
            distance=abs((V([x,y])-V(h['p'][:2]))@basis)
            allows=np.sum(np.abs(one.T@basis)*5.69+np.abs(two.T@basis)*(.5*V([h['w']+.32,h['d']+.32])[:,None]),0)
            h['tower']=round(float(max(h['tower'],min(allows-distance))),3)
    print(sc,len(hs),'lots, ground touched',sum(dirt>0),'roof touched',sum(hidden>0),'roof fully covered',sum(hidden>=.999),'towers',sum(h['tower']>.0 for h in hs))
    print('  pierced by district:',Counter((h['key'],int(h['through']>=.99)) for h in hs if h['through']>0))
    if save:(root/'setback.json').write_text(json.dumps(hs,ensure_ascii=False),encoding='utf8')
    return hs
if __name__=='__main__':
    for i in map(int,sys.argv[1:] or range(1,5)):whence(i)
