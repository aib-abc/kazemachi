"""Practical additions beyond the five study views. Under the alternate camera,
the cloisters need outside faces, a roof and a lit rear elevation. In the
grotto, reconnect the upriver reefs and the outer passages to the new mouth.
The study files themselves are never changed.
"""
from surface import *
from landfall import layout,geom,directory,route
from cabinet import get

def cornice(sc):
    from town import joinery,balcony,tiles
    eye=get(sc)['pose'];rng=np.random.default_rng(270911+sc)
    g=Shape('看海阁 · 屋瓦、雨篷与暗廊')
    g.local(eye[:3],-radians(eye[3]))
    h=-1.688 if sc==3 else -1.734
    l,r=(-.519,.738) if sc==3 else (-.576,.592)
    # Offset jamb with one inset shutter. Stone blocks end where the aperture
    # opens through the raised room. The original passage remains unobstructed.
    for sign,x in [(-1,l),(1,r)]:
        side=x+sign*.165
        span=4.98-abs(side)
        xx=side+sign*span*.5
        wall=V([1.042,.946,.788] if sc==3 else [.931,.837,.718])
        g.box([xx,.831,.241],[span,2.214,3.84],WEAR,wall*.981,uvscale=3.653)
        g.box([xx,.832,h-.117],[span+.041,2.355,.256],STONE,wall,uvscale=3.298)
        for j in range(15):
            a=side+.121*sign
            b=side+sign*.36
            tone=rng.uniform(.731,1.096)
            g.box([a,-.215,h+.131+j*.25],[.311,.547,.243],STONE,wall*tone,uvscale=1.123)
            g.box([b,-.336,h+.131+j*.25],[.161,.216,.24],STONE,wall*tone*.915,uvscale=.866)
        # A broad entrance with a running row of terracotta voussoirs.
        g.box([side+sign*.216,-.224,1.462],[.537,.692,.183],STONE,1.07,uvscale=.893)
        g.box([xx,-.283,1.962],[span+.04,.359,.152],STONE,.921,uvscale=1.887)
        g.box([xx,-.283,h+.11],[span+.047,.393,.189],STONE,1.113,uvscale=1.716)
        # Rear-facing corner supports run down to the steps, not into the air.
        for cap in [1.55,3.36,4.72]:
            xp=cap*sign
            for j in range(15):
                g.box([xp,-.037,h-.397-j*.314],[.454,.815,.307],STONE,wall*rng.uniform(.695,.997),uvscale=1.521)
            g.beam([xp,.194,h-2.62],[xp,1.849,h-.139],.165,.186,WOOD,.792)
            g.box([xp,.829,h-.313],[.263,2.79,.145],WOOD,.732)
        for dx in [1.67,3.644]:
            u=dx*sign
            joinery(g,u,-.295,.067,.752,1.578,'65818c' if sc==3 else '817a67',detail=2)
            g.box([u,-.391,-.919],[1.213,.431,.204],STONE,wall,uvscale=1.354)
        if sign==(1 if sc==4 else -1):
            balcony(g,sign*2.666,-.319,h+.051,3.063,.834,rng,2,True)
        else:
            # Iron-mounted, six-pane lantern, brass bead and curled hanging arm.
            u=sign*1.072
            c=V([u,-.86,.153])
            g.beam([u,-.225,.807],[u,-.867,.807],.065,.054,IRON,'3b2a24')
            g.beam([u,-.218,.523],[u,-.756,.807],.046,.041,IRON,'41382f')
            g.tube([c+[0,0,.318],c+[0,0,.689]],.017,IRON,'352722',9)
            g.tube([c-UP*.237,c+UP*.237],[.141,.191],LAMP,[.688,.508,.329],6,up=EAST)
            g.tube([c+UP*.209,c+UP*.38],[.248,.046],IRON,'534639',6,up=EAST)
            for k in range(6):
                d=rotation(TAU*k/6)@EAST
                g.tube([c+d*.144-UP*.239,c+d*.192+UP*.217],.016,IRON,'423839',7)
            for z,rad in [(-.233,.146),(-.07,.17),(.219,.21),(.369,.069)]:
                v=np.linspace(0,TAU,31);p=c+np.c_[np.cos(v)*rad,np.sin(v)*rad,0*v+z]
                g.tube(p,.017,IRON,'413933',7)
            g.ellipse(c-UP*.294,[.054,.056,.079],GOLD,'bc8d5f',N=6)
    for row in range(2):
        for j in range(15):
            g.box([.277*(j-7)+.052*row,-.225,1.681+row*.248],[.271,.649,.241],STONE,.953*rng.uniform(.97,1.11),uvscale=1.21)
    g.box([0,.86,2.19],[10.05,2.497,.163],WOOD,.775,uvscale=2.82)
    g.box([0,-.553,1.524],[2.166,.198,.147],WOOD,.684,uvscale=1.11)
    # Pegged crossbeam, recessed compass rose in the centre.
    for i in range(-7,8):
        g.ellipse([i*.134,-.648,1.527],[.022,.021,.022],GOLD,'b79254',N=6)
    g.ellipse([0,-.567,1.887],[.26,.078,.265],STONE,1.144,N=14)
    for k in range(8):
        a=pi/4*k;u=V([cos(a),0.,sin(a)]);v=V([-sin(a),0.,cos(a)])
        q=V([0.,-.654,1.887])
        g.face([q-v*.036,q+u*(.201 if k%2==0 else .162),q+v*.036],GOLD,'bf9051')
    g.local(V(eye[:3])+V([0,.81,.0]),-radians(eye[3]))
    tiles(g,10.23,2.84,2.348,.792,V([1.072,.943,.83]),2,rng)
    for x in np.arange(-4.947,4.889,.211):
        g.box([x,-1.573,2.141],[.127,.511,.149],WOOD,rng.uniform(.551,.911),uvscale=.671)
    return g

def savepatch(g,v,f):
    g.chunks=[v];g.faces=[f];g.n=len(v);g.tris=len(f)
    return g

def bight():
    sc=5
    # Staggered outcrop. The arch is relocated behind the flower-covered
    # western headland. The ship's open horizon survives the move.
    for key,name,kind in [
        ('part005','潮线内侧 · 钟乳石','cave'),('strata006','潮线内侧 · 暗礁','rock'),
        ('strata009','西岬拱 · 石梁与岩台','rock'),('part010','西岬拱 · 海柏与藤花','plant'),
        ('strata011','东侧列岛 · 潮痕','rock'),('part012','东侧列岛 · 风剪灌木','plant')]:
        g=Shape(name)
        v,f=load_geo(sc,dict(key=key))
        if key in ('part005','strata006'):
            f=f[v[f,1].max(1)<-6.23]
            use,ix=np.unique(f,return_inverse=True)
            v,f=v[use],ix.reshape(-1,3).astype('i4')
        elif key in ('strata009','part010'):
            center=V([-54.7,430.1,0])
            mat=rotation(-.548)
            # Longer western haunch gives a full stroke of clearance to the
            # outer wing. The two buttresses still meet the same island shelf.
            scale=np.zeros_like(v[:,:3],dtype='f8')
            scale[:,0]=.714+.117*smooth(-54.7,-68.17,v[:,0])
            scale[:,1]=.65;scale[:,2]=.781
            v[:,:3]=(v[:,:3]-center)*scale@mat.T+V([-82.12,346.91,0])
            v[:,3:6]=unit(v[:,3:6]/scale@mat.T)
        else:
            # The reef in the new camera's lane is above sea level and so has
            # to be avoided by the ship. Keep the skerries to starboard.
            west=v[:,0]<-34.
            far=v[:,1]>464.
            v[:,0]+=np.where(west,-33.,np.where(far,73.,28.))
            v[:,1]+=np.where(west,-4.,np.where(far,9.,16.))
        yield savepatch(g,v,f),kind

def pinewood(w):
    from grove import sapling
    from scipy.spatial import cKDTree
    g=Shape('西岬拱 · 金松、矮橄榄与石楠')
    rng=np.random.default_rng(821439)
    a=[];b=[]
    for d in w.groups:
        if d['kind']!='rock' or d['high'][2]<18.: continue
        v,f=geom(5,d)
        ids=(v[:,11]==GRASS)&(v[:,5]>.59)&(v[:,2]>6.81)
        if np.any(ids):a.append(v[ids,:3])
        b.append(v[(v[:,2]>5.)&(v[:,5]>.0),:3])
    pts=np.vstack(a);scan=np.vstack(b)
    tree=cKDTree(scan[:,:2])
    mask=scan[tree.query(pts[:,:2],k=8)[1],2].max(1)-pts[:,2]<1.
    pts=pts[mask]
    keep=cKDTree(route(5)(np.linspace(0,60,430))[:,:3]).query(pts)[0]>17.
    from landfall import dragon
    keep&=cKDTree(V([dragon(t)[0] for t in np.linspace(15.,60.,309)])).query(pts)[0]>18.
    # Keep the flowering cliff in the foreground clear, as in the original
    # study. All growth sits on the correct rock layer and has a real trunk.
    pts=pts[keep&(pts[:,1]>224.)]
    bank=[sapling(rng,int(j)) for j in np.repeat([0,1,2,3],9)]
    taken=set()
    for p in pts[rng.permutation(len(pts))]:
        tile=tuple(np.floor(p[:2]/5.762).astype(int))
        if tile in taken:continue
        taken.add(tile)
        k=int(rng.choice([0,0,1,1,2,2,2,3,3]))
        h=rng.uniform(2.15,6.71) if k<3 else rng.uniform(1.47,4.1)
        if k==0:h*=1.27
        g.copy(bank[k*9+rng.integers(9)],p-[0,0,.097],rotation(rng.random()*TAU),h,rng.uniform(.79,1.14,3))
        if len(taken)==1096:break
    print('Second unit planting',len(taken),flush=True)
    return g

def bake(sc):
    import spindrift
    from landfall import world
    w=World(sc);w.root=directory(sc)
    w.root.mkdir(parents=True,exist_ok=True)
    w.groups=list(layout(sc)['groups'])
    n=len(w.groups)
    if sc in (3,4):w.save(cornice(sc),'prop',key='entryhouse')
    if sc==5:
        for j,(g,k) in enumerate(bight()):
            w.save(g,k,key=f'entrybay{j}')
        w.save(pinewood(w),'plant',key='entrypine')
    # Recompute splash points on the actual contact contour for this take.
    # Original shots in the adjacent directory are untouched.
    oldride,oldload=spindrift.route,spindrift.load_geo
    original=w.save
    try:
        w.save=lambda g,kind,**kw:original(g,kind,key='entryfoam',cast=False,collision=False)
        spindrift.load_geo=geom
        spindrift.route=route
        spindrift.addSurf(w)
    finally:
        spindrift.load_geo=oldload;spindrift.route=oldride;w.save=original
    extra=w.groups[n:]
    assert all(d['key'].startswith('entry') for d in extra)
    index=w.root/'inventory.json'
    index.write_text(json.dumps(dict(props=extra),ensure_ascii=False,indent=1),encoding='utf8')
    world.cache_clear()
    group=world(sc)['groups']
    print('SET',sc,'Groups',len(group),'Static',sum(d['triangles'] for d in group if d['kind']!='surf'),'Spray',sum(d['triangles']for d in group if d['kind']=='surf'),flush=True)
if __name__=='__main__':
    for i in list(map(int,sys.argv[1:])) or range(1,6):bake(i)

