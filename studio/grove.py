"""Olives and the scattered crowns of umbrella pines on the outer watershed.
The same branch geometry is used for near and far trees. Root positions come
from the top of the visible chalk cap, with exclusions around buildings and actors.
"""
from highstreet import *
from airlife import FLOCKS,crosses
def sapling(rng,typ):
    g=Shape()
    if typ<2:
        tree(g,V([0.,0.,-.07]),rng,1.071,typ,1)
        return g.finish()
    if typ==2:
        # Umbrella pine. A crooked bare shaft, five boughs and a windward crown.
        angle=rng.random()*pi
        a=NORTH*rng.uniform(-.078,.142)+UP*.343
        b=EAST*rng.uniform(.052,.187)+UP*.611
        g.tube([-UP*.137,a,b],[.044,.023,.013],WOOD,.796,7)
        for j in range(5):
            d=rotation(angle+j*TAU/5.)@EAST
            end=b+d*rng.uniform(.163,.327)+UP*rng.uniform(.081,.306)
            g.tube([b-UP*.147,b+d*.084,end],[.014,.011,.008],WOOD,.67,5)
            foliage(g,end-UP*.131,.552,.324,OLIVE,rng.uniform(.467,.867),rng.random()*pi,3)
        g.ellipse(b+UP*.216,[.297,.271,.167],GRASS,V([.496,.651,.68]),N=4,noise=.283,seed=angle)
        foliage(g,b+UP*.114,.636,.374,OLIVE,.793,angle,3)
    else:
        g.ellipse(UP*.184,[.458,.377,.34],GRASS,V([.81,.859,.929]),N=4,noise=.224,seed=rng.uniform(0.,16.))
        for j in range(3):
            p=rotation(2.094*j)@(EAST*rng.uniform(.076,.236))
            foliage(g,p,.661,rng.uniform(.517,.856),OLIVE,rng.uniform(.686,1.109),rng.random()*pi,3)
    return g.finish()
def occupied(sc,root):
    pts=[route(sc)(np.arange(.0,60.,.09))[:,:3]]
    if sc==5:
        from beasts import dragon_path
        pts.append(V([dragon_path(t)[0]for t in np.arange(14.9,60.,.092)]))
    for k,(tm,_,_,n,_,half,_) in enumerate(FLOCKS.get(sc,[]) if hasattr(FLOCKS,'get') else (FLOCKS[sc] if sc<len(FLOCKS) else [])):
        pts.append(V([crosses(sc,k,t) for t in np.arange(max(0.,tm-half),min(60.,tm+half),.173)]).reshape(-1,3))
    return cKDTree(np.concatenate(pts))
def woodland(sc,g,rng):
    root=Path('work/area%d'%sc)
    rk=[coastKeys[sc]] if sc!=5 else [7,9,11]
    surface=Terrain(root,rk)
    points=[]
    for index in rk:
        ds=np.load(root/('part%03d.npz'%index))
        v=ds['v'];f=ds['f']
        use=np.nonzero((v[:,11]==GRASS)&(v[:,5]>.61)&(v[:,2]>6.17))[0]
        points.append(v[use,:3])
    p=np.vstack(points)
    eyes=occupied(sc,root)
    a=p[eyes.query(p)[0]>(29.1 if sc==5 else 17.3)]
    if sc!=5:
        bs=json.loads((root/'buildings.json').read_text(encoding='utf8'))
        positions=V([q['xy_h'] for q in bs]+[[x,y,z] for x,y,z,*_ in sites(sc)])
        grove=cKDTree(positions)
        a=a[grove.query(a)[0]>8.267]
    # Select groves from bare hilltops, never the grass hidden inside adjacent rock.
    z=surface.at(a[:,:2])
    a=a[z-a[:,2]<.191]
    group=wobbly(a[:,0]*.0271,a[:,1]*.0238,sc*.7682)
    a=a[group>-.27]
    items=[sapling(rng,int(t)) for t in np.repeat([0,1,2,3],8)]
    cap=(0,1127,879,1217,1387,891)[sc]
    n=0; quant=set()
    weight=1./(1.+smooth(255.,497.,eyes.query(a)[0])*1.8)
    for index in rng.choice(len(a),len(a),replace=False,p=weight/weight.sum()):
        pt=a[index]
        key=tuple(np.floor(pt[:2]/6.43).astype(int))
        if key in quant:continue
        quant.add(key)
        t=int(rng.choice([0,1,1,2,2,2,3,3]))
        h=rng.uniform(3.42,8.53) if t<3 else rng.uniform(2.019,5.78)
        if t==0:h*=1.39
        if sc==5:h*=.77
        mod=V([rng.uniform(.78,1.162),rng.uniform(.874,1.146),rng.uniform(.836,1.067)])
        g.copy(items[8*t+int(rng.integers(0,8))],pt,rotation(rng.random()*TAU),h,mod)
        n+=1
        if n>=cap:break
    print(sc,n,'trees / brush clusters rooted',flush=True)
def freeflowers(g,v):
    # The raised shrubs on the uphill frontage have earth and a supporting urn.
    # A set-back plot can leave a flowerbed open to the air. Retain the plant
    # and tie it to its new stone terrace with seven low branches.
    root=Path('work/area1')
    a=np.load(root/'part008.npz')['v']
    q=a[a[:,11]==PINK,:3].reshape(-1,16,3)
    floor=Terrain(root,[7])
    for i,p in enumerate(q[:,[0,1,4,5,8,9]].mean(1)):
        z=float(floor.at(p[:2]))
        if not .266<p[-1]-z<3.871:continue
        base=V([*p[:2],z]);stem=p-base
        g.tube([base+UP*h for h in [-.177,.093,.273,.54,.59,.744,.782,.816]],[.338,.366,.407,.594,.552,.526,.616,.521],TILES,.853,13,up=EAST)
        g.ellipse(base+UP*.806,[.542,.541,.067],WOOD,.66,N=6)
        for j in range(7):
            u=rotation(.897*j)@EAST
            a=base+UP*.738+u*.221
            b=p+u*(.471+j*.047)+UP*(.517+.326*sin(i*1.47+j))
            g.tube([a,(a+b)*.5+u*.087,b],[.074,.039,.017],WOOD,.627,6)
            foliage(v,b-UP*.733,1.351,1.743,OLIVE,.79,j*.897,2)
def reforest(sc):
    w=World(sc);f=w.root/'world.json'
    cfg=json.loads(f.read_text(encoding='utf8'))
    w.groups=[a for a in cfg['groups'] if not a['key'].startswith('pine')]
    rng=np.random.default_rng(43861*sc+837)
    g=Shape('海岸林 · 橄榄树、石松、柏树与灌丛')
    woodland(sc,g,rng)
    if sc==1:
        u=Shape('旧城的陶瓮和花圃')
        freeflowers(u,g)
        w.save(u,'prop',key='pine01')
    w.save(g,'plant',key='pine00',collision=False)
    cfg['groups']=w.groups
    tmp=f.with_suffix('.tmp.json')
    tmp.write_text(json.dumps(cfg,indent=2,ensure_ascii=False),encoding='utf8')
    tmp.replace(f)
if __name__=='__main__':
    for sc in map(int,sys.argv[1:] or range(1,6)):reforest(sc)
