"""Sea gardens and limestone fracture faces, sampled on the built slopes."""
from highstreet import *
def planter(g,v,root,rng,scale,kind):
    p=V(root)
    g.tube([p+UP*z*scale for z in [-.179,.072,.118,.49,.711,.769,.831,.853,.867]],[a*scale for a in (.211,.216,.271,.382,.314,.335,.366,.289,.281)],TILES,rng.uniform(.678,1.212),13,up=EAST)
    g.ellipse(p+UP*.82*scale,V([.286,.286,.075])*scale,WOOD,.407,N=6)
    for i in range(6):
        a=1.073*i;d=V([cos(a),sin(a),rng.uniform(.14,.73)])
        loc=p+(.73*UP+d*.384)*scale
        g.tube([p+UP*.76*scale,loc+UP*.327*scale],.012*scale,WOOD,.719,5)
        foliage(v,loc,scale*.751,scale*.714,OLIVE,.98,a,3)
        if i%3!=2:foliage(v,loc+.21*UP*scale,.64*scale,.83*scale,kind,rng.uniform(.86,1.09),a+.23,3)
def bench(g,pt,angle):
    g.local(pt,angle)
    for s in [-1.,1.]:
        g.box([s*.823,.0,.133],[.34,.549,.422],STONE,1.072)
        g.box([s*.823,.0,.342],[.464,.653,.104],STUCCO,1.018)
        g.box([s*.823,.294,.691],[.074,.061,.641],IRON,'433c37')
        g.beam([s*.823,.25,.792],[s*.823,-.19,.463],.042,.042,IRON,'433c37')
    for j in range(4):g.box([.0,-.213+.14*j,.437],[2.392,.134,.079],WOOD,1.193)
    for j in range(2):g.box([.0,.31,.777+.146*j],[2.392,.049,.112],WOOD,1.167)
    g.local()
def parish(g,v,rng):
    from furnish import stall
    # A quiet bookend to the arcade on the high steps.
    for x,y,z,a in [(-4.67,264.978,31.497,.04),(6.78,264.847,31.497,-.1),(-2.3,278.,33.725,.0),(3.53,278.051,33.725,.0),(-5.432,271.21,33.722,pi*.5)]:
        bench(g,[x,y,z],a)
        for s in [-1.,1.]:
            p=V([x,y,z])+s*1.914*(rotation(a)@EAST)
            if 278.5>y>277. and s*x<0.:continue
            if abs(x)<5. and y<267. and s>0.:continue
            planter(g,v,p,rng,rng.uniform(.872,1.39),PINK if s>0. else LILAC)
    stall(g,[8.151,262.471,31.477],1.543,'497572',8291,rng)
    for p in [[-5.622,266.8,33.722],[6.334,266.751,33.722],[-2.76,280.49,35.913],[1.17,282.63,35.913]]:
        planter(g,v,p,rng,1.467,PINK)
def fissure(g,anchor,normal,t,rng,width,deep,height,s):
    # An asymmetric sedimentary slab, slanted with depth and split on one edge.
    side=unit(np.cross(UP,normal))
    along=unit(np.cross(normal,side))
    m=11
    a=coords(m+1,9)
    v=a[...,1]
    theta=a[...,0]*TAU
    slant=rng.uniform(-.34,.36)
    fx=np.cos(theta);fy=np.sin(theta)
    wx=np.sign(fx)*np.power(abs(fx),.628)
    wy=np.sign(fy)*np.power(abs(fy),.613)
    bulge=np.interp(v,[.0,.117,.24,.483,.688,.844,.945,1.],[.017,.68,.899,.973,.941,1.,.792,.013])
    h0=rng.uniform(-.166,.099)
    n=wobbly(3.671*fx+.771*fy+v*.72,v*5.112,s,3)
    bulge*=1.+.133*n
    w=(width*wx*bulge+height*(v-.5)*slant)
    outward=(deep*(wy*bulge-.156+.118*n)+width*.147*wx*bulge)
    z=(v-.5)*height+.092*n*width+width*h0*wx
    p=anchor+side*w[...,None]+normal*outward[...,None]+along*z[...,None]
    p[:,-1]=p[:,0]
    p[0]=p[0].mean(0)
    p[-1]=p[-1].mean(0)
    ink=np.interp(v,[.0,.211,.491,.562,.913,1.],[.69,.817,.94,.851,1.014,.937])
    ink=(ink+.082*n)*rng.uniform(.809,1.117)
    g.patch(p,CHALK,ink[...,None]*V([1.037,1.01,.994]),a*V([2.,height*.18]),smooth_norm=.312)
    return p[6,3]
def cluster(sc,root,g,v,occ,rng,routeTest):
    path=root/('part%03d.npz'%coastKeys[sc])
    arr=np.load(path);raw=arr['v'];tris=arr['f']
    xyz=raw[:,:3][tris].astype('f8')
    pos=xyz.mean(1)
    norm=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    area=len3(norm).ravel()*.5
    n=unit(norm)
    front=V([None,[3.,233.,44.],[-28.,115.,15.],[.0,20.,26.],[18.,-.5,34.]][sc])
    diff=front-pos
    align=(unit(diff)*n).sum(1)
    ok=(area>.041)&(pos[:,2]>6.73)&(n[:,2]>-.486)&(n[:,2]<.721)&(align>.385)
    ok&=(raw[:,11][tris[:,0]]==CHALK)
    ok&=(len3(diff).ravel()<302.)
    ids=np.nonzero(ok)[0]
    ok[ids]&=(routeTest.query(pos[ids])[0]>16.3)&(occ.query(pos[ids])[0]>8.012)
    ids=np.nonzero(ok)[0]
    odds=area[ids]*(.29+align[ids])/(4621.+np.sum(diff[ids]**2,1))
    ids=rng.choice(ids,size=min(1373,len(ids)),p=odds/odds.sum(),replace=False)
    picked=[]
    for ix in ids:
        if len(picked)>=(186 if sc==1 else 138):break
        a,b=rng.uniform(size=2)
        if a+b>1.:a=1.-a;b=1.-b
        p=xyz[ix,0]*a+xyz[ix,1]*b+xyz[ix,2]*(1.-a-b)
        if picked and len3(V(picked)-p).min()<rng.uniform(5.4,8.3):continue
        picked.append(p)
        F=n[ix]
        T=unit(np.cross(UP,F))
        scale=rng.uniform(.61,1.49)
        colour=rng.choice([PINK,LILAC,OLIVE,OLIVE,OLIVE])
        for j in range(rng.integers(2,5)):
            w=rng.uniform(.716,2.211)*scale;deep=rng.uniform(.453,1.367)*scale
            h=rng.uniform(2.17,7.331)*scale
            # Slabs move slightly along the slope but always bury their heel.
            a=p-T*j*.67*scale-UP*rng.uniform(-.98,.713)*scale-F*.117*scale
            end=fissure(g,a,F,T,rng,w,deep,h,float(j)+p[0])
            if j==0 or rng.random()<.191:
                foliage(v,end-.326*UP*scale,3.14*scale,1.77*scale,OLIVE,rng.uniform(.696,1.085),rng.random()*pi,3)
                if colour!=OLIVE:
                    for k in range(3):
                        z=end+T*(k-1)*w*.659-UP*(.63+.63*k)*scale+F*.134*k
                        foliage(v,z,1.76*scale,1.51*scale,colour,.939,rng.random()*pi,3)
def pathwalk(sc,root,g,v,records,rng,rocks,nearest):
    upper=V([p['xy_h'] for p in records if p['result']=='hillside'])
    indices=cKDTree(upper).query(upper,k=4)[1]
    used=set()
    for j,P in enumerate(upper):
        for k in indices[j,1:]:
            if (k,j) in used:continue
            Q=upper[k]
            if np.linalg.norm(Q[:2]-P[:2])>27.46:continue
            d=unit((Q-P)*V([1.,1.,0.]))
            T=unit(np.cross(d,UP))
            n=round(np.linalg.norm(Q[:2]-P[:2])/.614)
            path=np.linspace(P[:2],Q[:2],n+1)
            h=rocks.at(path)
            if (abs(np.diff(h))>.674).any():continue
            used.add((j,k))
            for i in range(6,n-5):
                loc=V([*path[i],h[i]])
                a=atan2(d[1],d[0])
                if nearest.query(loc)[0]<4.514:continue
                g.box(loc-UP*.149,[.711,1.262,.431],STONE,rng.uniform(.873,1.187),a,uvscale=1.973)
                if i%4==0:
                    q=loc+T*.764
                    g.box(q+UP*.12,[.681,.287,.572],STONE,1.069,a)
                if i==(n//2):
                    q=loc+T*rng.uniform(1.84,2.697)
                    q[2]=rocks.at(q[:2])-.327
                    if abs(q[2]-loc[2])<1.29 and nearest.query(q)[0]>7.461:
                        tree(v,q,rng,rng.uniform(3.416,7.136),0,1)
            break
def bloom(sc):
    w=World(sc);f=w.root/'world.json'
    cfg=json.loads(f.read_text(encoding='utf8'))
    w.groups=[d for d in cfg['groups'] if not d['key'].startswith('garden')]
    rng=np.random.default_rng(sc*7283+90649)
    homes=json.loads((w.root/'buildings.json').read_text(encoding='utf8'))
    g=Shape('白崖 · 裂隙与沉积层');v=Shape('山麓 · 悬花和橄榄树')
    r=Shape('石巷 · 铺装、长椅和花盆')
    centers=V([p['xy_h'] for p in homes]+[[x,y,z]for x,y,z,*_ in sites(sc)])
    pilot=cKDTree(route(sc)(np.arange(0.,60.,.096))[:,:3])
    nearest=cKDTree(centers)
    occ=cKDTree(np.vstack([centers+UP*i for i in np.arange(0.,16.,5.)]))
    cluster(sc,w.root,g,v,occ,rng,pilot)
    if sc==1:parish(r,v,rng)
    rocks=Terrain(w.root,[coastKeys[sc]])
    pathwalk(sc,w.root,r,v,homes,rng,rocks,nearest)
    town=Terrain(w.root,floorKeys[sc])
    for h in homes:
        if h['result']!='hillside':continue
        xy=V(h['old'][:2])
        pts=xy+rng.uniform(-3.63,3.63,(14,2))
        z=town.at(pts)
        rocks0=rocks.at(pts)
        d=nearest.query(np.column_stack([pts,z]))[0]
        close=pilot.query(np.column_stack([pts,z+4.318]))[0]
        ids=np.flatnonzero((z>1.)&(z+.22>rocks0)&(d>7.96)&(close>11.13))
        if len(ids)==0:continue
        for i in ids[:2]:
            p=V([*pts[i],z[i]-.161])
            tree(v,p,rng,rng.uniform(3.747,7.677),int(rng.integers(0,2)))
            if rng.uniform()<.51:petalshelf(v,p,rng.uniform(1.498,3.474),rng,rng.choice([PINK,LILAC]),4)
    w.save(g,'rock',key='garden00')
    w.save(v,'plant',key='garden01',collision=False)
    w.save(r,'prop',key='garden02')
    cfg['groups']=w.groups
    tmp=f.with_suffix('.tmp.json')
    tmp.write_text(json.dumps(cfg,indent=2,ensure_ascii=False),encoding='utf8')
    tmp.replace(f)
if __name__=='__main__':
    for sc in map(int,sys.argv[1:] or range(1,5)):bloom(sc)
