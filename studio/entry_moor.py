"""Find a nearby safe tack when adding the bay of islands to the new flight.
The final test in entry_navigation checks individual triangles and rigging."""
import sys, numpy as np, math
from landfall import *
from scipy.spatial import cKDTree
from survey import candidates
def choose(sc=5):
    w=world(sc)
    q=w['moorings']
    samples=[]
    sector=set((1,4,5,8,9,12) if sc==5 else (14,))
    for e in w['groups']:
        if e['kind'] in ['boat','surf'] or e['key'] in MOVES:continue
        if e['low'][2]>36. or e['high'][2]<-4.:continue
        if sc==5 and e['high'][1]<170.:continue
        if sc==2 and (e['low'][1]>260. or e['high'][1]<174. or e['low'][0]>-30. or e['high'][0]<-90.):continue
        v,f=geom(sc,e)
        z=v[:,2]
        faces=f[(np.max(z[f],axis=1)>-4.)&(np.min(z[f],axis=1)<39.)]
        if len(faces)==0:continue
        x=np.vstack((v[np.unique(faces),:2],v[faces,:2].mean(1)))
        samples.append(x[::1])
        del v,f,x
    tree=cKDTree(np.concatenate(samples))
    t=np.arange(0,60.001,.5)
    def tack(pm):
        return V(pm[:2])+V([cos(pm[2]),sin(pm[2])])*pm[5]*t[:,None]
    other=[(tack(pm),.59*pm[3]+1.) for j,pm in enumerate(q) if j not in sector]
    other.append((route(sc)(t)[:,:2],3.1))
    if sc==5:
        other.append((np.array([dragon(z)[0][:2] for z in t]),14.1))
    for k in sorted(sector,key=lambda j:-q[j][3]):
        pm=q[k]
        size=.718*pm[3]+1.1
        path=tack(pm)
        for dx in candidates(1.):
            arc=path+dx
            if any(np.linalg.norm(arc-track,axis=1).min()<size+radius for track,radius in other):continue
            gap=tree.query(arc)[0].min()
            if gap>size:
                print(k,np.round(dx,2),np.round(path[0]+dx,1),'gap',round(gap,2),flush=True)
                other.append((arc,.59*pm[3]+1.))
                break
        else:print('MISSED',k,flush=True)
if __name__=='__main__':choose(int(sys.argv[1]))
