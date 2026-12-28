from clearance import *
from residents import *
def check(sc,diag=False):
    cfg=json.loads(Path('work/area%d/world.json'%sc).read_text(encoding='utf8'))
    ts=np.arange(0.,60.00001,1/30.)
    points=np.array([view(sc,t)[0] for t in ts])
    for j,who in enumerate(WALKERS[sc]):
        placed=np.asarray([procession(who[0],sc,j,x)[0] for x in ts])
        vec=points-placed
        d=np.linalg.norm(vec-UP*np.clip(vec[:,2],0.,1.83)[:,None],axis=1)
        sel=np.nonzero(d<3.)[0]
        closest=[]
        for i in sel:
            xyz,R,phase=procession(who[0],sc,j,ts[i])
            v,f=motion(who[0],phase,sc)
            p=vec[i:i+1].repeat(len(f),0)
            closest.append(float(np.sqrt(dist(p,v[f,:3]).min())))
        print(sc,j,'eyes',min(closest) if closest else '>3','t',ts[d.argmin()],'p',np.round(placed[d.argmin()],3))
        t=ts[::10]
        field=placed[::10]
        probes=[field+UP*z for z in [.29,.77,1.09,1.471,1.688]]
        if who[0]==1:probes+=[field+V([.429,.191,.663])]
        samplepts=np.stack(probes,1).reshape(-1,3)
        tree=cKDTree(samplepts)
        for g in cfg['groups']:
            if g['kind'] not in ('street','town','bridge','prop','plant','laundry'):continue
            if g['kind']=='street':continue
            if g['low'][0]>samplepts[:,0].max()+1. or g['high'][0]<samplepts[:,0].min()-1.:continue
            v,f=load_geo(sc,g)
            near=sample(samplepts,tree,v[f,:3],.72).reshape(len(t),-1).min(1)
            if near.min()<.411:
                jmin=near.argmin()
                print(g['name'],round(t[jmin],2),np.round(field[jmin],2),round(near.min(),3),'yrange',np.round([field[near<.411,1].min(),field[near<.411,1].max()],2))
if __name__=='__main__':
    for sc in [3,4]:check(sc)
