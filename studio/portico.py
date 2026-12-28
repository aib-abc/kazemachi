"""High district: cliff gardens and the carved entrance above the square."""
from highstreet import *
from gardens import planter
from town import arch_trim,tiles
from furnish import stair
def arched(g,o,r,h,depth,rng):
    # A projecting frame of cut voussoirs around a recessed oak door.
    o=V(o)
    for b in [-1.,1.]:
        p=o+EAST*b*(r+.214)
        g.box(p+UP*h*.5,[.433,depth,h],STONE,1.016,uvscale=2.182)
        g.box(p+UP*.183,[.596,depth+.13,.392],STUCCO,1.09)
        g.box(p+UP*(h-.141),[.632,depth+.176,.286],STUCCO,1.032)
    arch_trim(g,o,EAST,r,h,depth,.47,STONE,32,1.086)
    arch_trim(g,o-NORTH*.09,EAST,r+.426,h,depth,.084,STUCCO,32,1.094)
    for j in range(19):
        p=(j+.5)/19*2.-1.
        q=V(o)+EAST*p*r+NORTH*.246
        H=h+r*sqrt(max(.03,1.-p*p))
        g.box(q+UP*H*.5,[r*.108,.214,H],WOOD,V([.653,.859,.817])*rng.uniform(.726,1.071),uvscale=1.777)
    for i,a in enumerate([.19,.76,.972]):
        for b in [-1.,1.]:
            p=o+EAST*b*r*.574+UP*h*a+NORTH*.111
            g.box(p,[r*.862,.082,.117],IRON,'3a3128')
            for j in (-1,0,1):
                x=p+EAST*r*.334*j-NORTH*.051
                g.ellipse(x,[.044]*3,GOLD,'d79c59',N=4)
    for b in [-1.,1.]:
        p=o+EAST*b*r*.193+UP*1.296+NORTH*.092
        g.ellipse(p,[.101,.076,.129],GOLD,'ba8448',N=5)
        circ=np.linspace(0,TAU,14)[:,None]
        g.tube(p-NORTH*.069-UP*.163+.168*(EAST*np.cos(circ)+UP*np.sin(circ)),.033,IRON,'635343',7,up=NORTH)
    g.box(o+UP*(h+r+.237),[.364,depth+.179,.691],STUCCO,1.225)
def gallery(g,v,rng):
    z=37.819
    # The approach to the outer arch starts beside the olive grove.
    g.local([10.11,284.71,0.],-pi*.5)
    stair(g,0.,.21,35.911,z+.141,2.5)
    g.local()
    g.box([11.67,284.834,z-.828],[3.496,4.071,1.96],STONE,1.097,uvscale=3.782)
    stair0=12.152
    count=44
    finish=stair0+count*.311
    upper=z+.165+count*.178
    for j in range(count):
        x=stair0+(j+.5)*.311
        h=(j+1)*.178
        p=V([x,284.795,z+.165])
        g.box(p+UP*(h*.5-.12),[.317,2.831,h+.244],STONE,.858+.148*sin(j*.74),uvscale=3.471)
        g.box(p+UP*(h-.015),[.338,2.938,.117],STUCCO,1.113)
        g.box(p+NORTH*1.571+UP*h*.5,[.318,.441,h+1.53],STONE,1.,uvscale=1.917)
        g.box(p-NORTH*1.292+UP*(h+.323),[.343,.283,.628],STONE,1.154)
        g.box(p-NORTH*1.292+UP*(h+.742),[.347,.379,.216],STUCCO,1.188)
        if j%9==0 or j==count-1:
            t=p-NORTH*1.267+UP*h
            g.box(t+UP*.377,[.419,.483,1.261],STONE,1.084,uvscale=2.78)
            g.ellipse(t+UP*1.071,[.179,.179,.236],GOLD,'aa8459',N=7)
    for x,r,h in [(18.76,.718,1.423),(21.36,.987,2.187),(24.439,1.068,3.317)]:
        arched(g,[x,283.027,z],r,h,.627,rng)
    base=V([28.281,285.019,z])
    g.box(base+UP*(upper-z-.26)*.5,[5.092,4.625,upper-z+.451],STONE,.94,uvscale=4.559)
    for h in [1.141,upper-z-.344,upper-z-.019]:
        g.box(base+UP*h,[5.21,4.793,.217],STUCCO,1.127,uvscale=2.46)
    arched(g,[28.279,282.299,z],1.347,3.226,.741,rng)
    # A loggia cut into the escarpment, with a roof whose ridge joins the stone.
    axis=V([28.217,289.477,upper])
    g.local(axis)
    g.box([0.,3.917,-.721],[6.476,13.708,12.08],STONE,1.058,uvscale=4.699)
    g.box([0.,1.281,4.737],[6.729,9.751,.253],STUCCO,1.077,uvscale=2.773)
    g.box([0.,1.866,5.057],[6.989,10.704,.32],STONE,1.062,uvscale=2.96)
    g.local(axis-NORTH*.451)
    tiles(g,6.728,6.361,5.226,1.382,V([.836,.791,.731]),2,rng)
    g.local()
    arched(g,axis-NORTH*3.329,1.404,2.541,.704,rng)
    for s in [-1.,1.]:
        p=axis+EAST*s*2.614-NORTH*3.096
        for j in range(9):
            g.box(p+UP*((j+.5)*.532),[.711 if j%2 else .873,.441,.529],STONE,rng.uniform(.823,1.139),uvscale=1.614)
        g.box(p+UP*4.573,[.933,.693,.288],STUCCO,1.224)
        planter(g,v,p-NORTH*.926,rng,1.032,LILAC)
        petalshelf(v,p+UP*1.237-NORTH*.181,rng.uniform(2.46,3.18),rng,PINK,9)
    for j in range(14):
        p=V([25.911+.359*j,282.753,upper])
        g.box(p+UP*.509,[.103,.097,1.054],IRON,'443632')
    g.box([28.204,282.743,upper+1.041],[5.099,.111,.092],WOOD,1.147)
    for x,y in [(10.894,286.137),(11.631,283.226),(17.311,282.247),(30.348,281.866)]:
        planter(g,v,[x,y,z+.211 if x<13. else z],rng,1.281,PINK)
    # Dwarf figs and climbing roses follow the real breaks on the cliff face.
    # Each shoot is anchored by the first surface seen along a horizontal ray.
    old=np.random.default_rng(48594)
    field=Terrain(Path('work/area1'),[3],axes=(0,2,1))
    for x,zz,L,m in [(-21.4,51.31,3.4,OLIVE),(-9.6,54.72,4.61,LILAC),
                     (-2.46,56.91,3.52,OLIVE),(5.464,59.978,6.744,OLIVE),
                     (9.318,56.231,4.45,PINK),(15.21,60.223,3.61,LILAC),
                     (18.1,59.491,5.982,OLIVE),(21.872,56.513,3.137,OLIVE),
                     (32.81,52.463,4.71,PINK),(41.536,46.387,4.13,OLIVE),
                     (52.912,42.771,4.981,LILAC),(66.37,56.834,3.391,PINK)]:
        y=float(field.at([x,zz],empty=700.,highest=False))
        if not 249.<y<325.:continue
        w0=old.uniform(1.624,3.473)
        p=V([x,y+.43,zz-.84])
        g.ellipse(p,[w0,1.994,1.978],CHALK,old.uniform(.813,1.113),N=10,noise=.341,seed=zz)
        for j in range(6):
            dx=(j-2.5)*w0*.32
            org=p+EAST*dx+UP*(1.077-.326*abs(dx/w0))-NORTH*.944
            if j%2==0:
                tree(v,org,rng,old.uniform(2.136,4.926),1,1)
            else:
                foliage(v,org,2.722,1.741,OLIVE,.79,old.uniform(.0,pi),3)
            trail=org+UP*.07
            n=old.integers(5,10)
            xx=np.linspace(.0,1.,n)
            u=org[0]+old.uniform(-.61,.631)*xx+np.sin(8.723*xx+j)*.161
            h=org[2]-L*(.53+.51*old.random())*xx
            front=field.at(np.column_stack([u,h]),empty=701.,highest=False)
            for k in range(n):
                if abs(front[k]-y)>3.298:break
                a=min(front[k]-.41,y-(.987+.451*sin(pi*xx[k]))*(1.-smooth(.13,.83,xx[k])))
                tip=V([u[k],a,h[k]])
                g.tube([trail,tip],.034,WOOD,.798,5,up=EAST)
                a=old.uniform(.0,pi)
                r=(1.57-xx[k]*.822)
                foliage(v,tip-UP*.517*r,r,r*.923,OLIVE,.87,a,3)
                if m!=OLIVE and rng.random()<.499:
                    foliage(v,tip-UP*.391*r-NORTH*.285,.923*r,.94*r,m,1.03,a+.541,3)
                trail=tip
    for x,y,z,h in [(4.436,292.63,39.,10.1),(8.347,289.511,38.,7.843),(35.179,283.174,37.47,6.43),(32.372,284.63,37.68,7.368),(6.934,292.397,38.21,11.251)]:
        tree(v,V([x,y,z])-UP*.513,rng,h,0)
def drapes(sc,root,g,v,rng,records):
    # Vines and moss root at the actual footprint of each top-of-cliff building,
    # and hang only on the side with the steepest drop into the bay.
    hill=[p for p in records if p['result']=='hillside']
    rocks=Terrain(root,[coastKeys[sc]])
    locations=V([p['xy_h'] for p in records])
    for h in hill:
        pos=V(h['xy_h'])
        w,d=h['size']
        vec=rotation(h['rz'])
        for j in range(4):
            rot=vec@rotation(j*pi*.5)
            out=-(rot@NORTH)
            side=rot@EAST
            radius=(w if j%2 else d)*.5+.671
            length=(d if j%2 else w)*.5+.174
            start=pos+out*radius
            P=start+np.linspace(-length,length,7)[:,None]*side
            z=rocks.at((P+out*1.11)[:,:2])
            drop=P[:,2]-z
            if np.max(drop)<1.19:continue
            for k in range(7):
                a=P[k]
                if drop[k]<.98 or rng.random()<.37:continue
                under=min(rng.uniform(.967,3.917),drop[k]+.181)
                kind=rng.choice([OLIVE,OLIVE,OLIVE,LILAC,PINK])
                base=a-.226*out
                sweep=V([base+UP*.231,base+out*.317+UP*.122,base+out*.416-UP*.237,base+out*.57-UP*(under*.761)])
                g.tube(sweep,[.037,.032,.026,.019],WOOD,.754,5,up=side)
                for l in range(4):
                    x=l*.293
                    p=base+side*(.22*sin(l*1.671))+out*(.461+.277*x)-UP*x*under
                    foliage(v,p-UP*.382,1.622-x*.662,1.399-x*.447,OLIVE,rng.uniform(.714,1.038),rng.random()*pi,3)
                    if kind!=OLIVE and l<3:
                        foliage(v,p+out*.383-UP*.293,1.311-x*.553,1.106-x*.268,kind,rng.uniform(.786,1.107),rng.random()*pi,3)
                if rng.random()<.427 and .0<drop[k]<3.97:
                    xy=(a+out*1.672)[:2]
                    height=rocks.at(xy)
                    root0=V([*xy,float(height)-.216])
                    if abs(pos[2]-height)<4.912 and min(len3(locations-root0))>5.44:
                        tree(v,root0,rng,rng.uniform(3.413,6.52),int(rng.integers(0,2)))
def citygate(sc):
    w=World(sc);f=w.root/'world.json'
    cfg=json.loads(f.read_text(encoding='utf8'))
    w.groups=[d for d in cfg['groups'] if not d['key'].startswith('rise')]
    rng=np.random.default_rng(25652+sc*1937)
    homes=json.loads((w.root/'buildings.json').read_text(encoding='utf8'))
    g=Shape('城垣 · 石阶、拱门和花架');v=Shape('垂蔓 · 开花的崖壁')
    if sc==1:gallery(g,v,rng)
    drapes(sc,w.root,g,v,rng,homes)
    w.save(g,'prop',key='rise00')
    w.save(v,'plant',key='rise01',collision=False)
    cfg['groups']=w.groups
    tmp=f.with_suffix('.tmp.json')
    tmp.write_text(json.dumps(cfg,indent=2,ensure_ascii=False),encoding='utf8')
    tmp.replace(f)
if __name__=='__main__':
    for sc in map(int,sys.argv[1:] or range(1,5)):citygate(sc)
