"""Set one: the approach to the bell tower, through the great fossil arch."""
from surface import *
from coast import *
from ivory import arc
from town import *
from ships import *
def entrance(w):
    rng=np.random.default_rng(73004)
    g=Shape('巨龙椎骨 · 天门')
    arc(g,54.,49.3,1.12,5.63,31,spires=1.138,offset=1.18,detail=1.41)
    w.save(g,'bone')
    g=Shape('双生白垩崖')
    f=Shape('白垩崖 · 石楠')
    for s in [-1.,1.]:
        p=formation(g,[s*65.,-.18],23.7,33.2,28.74+3.2*s,rng,3,count=14)
        scrub(f,p,rng,39,True,.71)
        p=formation(g,[s*82.,11.],24.,39.,31.+4.*s,rng,2,count=9)
        scrub(f,p,rng,29,False,.93)
        for j in range(8):
            y=rng.uniform(-38.,41.)
            x=s*rng.uniform(49.,75.)
            r=rng.uniform(2.1,6.8)
            isle(g,[x,y],r,r*1.13,rng.uniform(3.1,16.4),rng.uniform(.1,11.),32,16,CHALK,False,.583,.169)
        for j in range(16):
            p=V([s*rng.uniform(39.,68.),rng.uniform(-42.,51.),rng.uniform(-.42,.73)])
            r=rng.uniform(.44,2.139)
            g.ellipse(p,[r,r*.749,r*1.615],CHALK,rng.uniform(.79,1.1),N=5,noise=.213,seed=j+s*.6)
    w.save(g,'rock')
    w.save(f,'plant',collision=False)
def coast_port(w):
    rng=np.random.default_rng(3231)
    g=Shape('海湾 · 两侧岬角')
    v=Shape('海湾 · 植被')
    for s in [-1.,1.]:
        for j,(x,y,rx,ry,h) in enumerate([(204,256,131,91,61),(169,159,74,63,43),(178,92,59,83,31),(262,-46,59,86,23),(329,325,106,176,71)]):
            q=formation(g,[x*s+rng.uniform(-9.,9.),y+rng.uniform(-9.,9.)],rx,ry,h*rng.uniform(.71,1.02),rng,level=2,grass=True,count=10)
            scrub(v,q,rng,41,False,1.55)
        p=formation(g,[s*111.,176.],23.,41.,20.,rng,level=2,count=8)
        scrub(v,p,rng,14)
    for j in range(6):
        center=[-348+j*132.,371.+68.*sin(j*.85)]
        p=isle(g,center,121,97,rng.uniform(48,96),j,92,31,CHALK,True,.734,.166,1.38)
        scrub(v,p,rng,55,False,2.03)
    w.save(g,'rock');w.save(v,'plant',collision=False)
def terrace(w):
    rng=np.random.default_rng(2511)
    base=Shape('码头 · 驳岸与系船柱')
    g=Shape('依山港镇 · 下街')
    plants=Shape('海岸柏与橄榄树')
    for j in range(13):
        if j==6:
            w.save(g,'town')
            g=Shape('依山港镇 · 山顶集市')
        y=162.+j*12.67
        altitude=1.38+j*4.45 if j<8 else 32.53+(j-7)*2.3
        y0=y
        # Each shelf is staggered, with a street winding to the top.
        for k in range(-5,6):
            x=k*21.+1.8*sin(j*.911+k*.641)
            y=y0+.00104*x*x+sin(.084*x+1.391+j*.357)*2.319
            z=altitude*.892+min(0.,(60.-abs(x))*.161) + 1.47*sin(.101*x+j*.659) - .00051*x*x*smooth(1.,8.,j)
            z=max(.81,z)+abs(sin(k*.747+j*.316))*2.37
            town_walls(base,[x,y,0.],23.34,15.79,-4.,z,STONE,.863+rng.uniform(.0,.131))
            if j==0:
                for i in [-.35,.12,.42]:
                    base.box([x+i*21.,y-7.46,z+.497],[.387,.389,1.51],STONE,.941)
                for q in [-1.,1.]:
                    if k%2==1 and q==1:
                        sx=x+3.78; sy=y-15.
                        base.box([sx,sy,.847],[2.59,17.71,.231],WOOD,.773,uvscale=5.1)
                        for a in [.15,.36,.72,.97]:
                            for b in [-1.,1.]:base.box([sx+b*1.221,y-7.46-15.42*a,.39],[.223,.223,2.037],WOOD,.81)
            if j==5 and k==0:continue
            # The high tower's plaza and the far side of its window stay open.
            for side in [-1,1]:
                if j in [4,5,6,7] and k==0:continue
                if rng.random()<.132 or (j>7 and k==0):
                    p=V([x+side*5.,y,z])
                    for l in range(rng.integers(2,5)):
                        q=p+rng.uniform([-3.,-3.,0],[3.,3.,0])
                        if k==0 and j>=8 and -3.32<q[0]<4.31:q[0]=(-4.52 if side<0 else 5.12)+.206*q[0]
                        tree(plants,q,rng,rng.uniform(4.8,10.5),rng.integers(0,2),detail=1)
                    continue
                px=x+side*(5.082+rng.uniform(-.86,.86))
                py=y+rng.uniform(-1.08,1.41)+(1.27 if j==0 else .0)
                rot=rng.uniform(-.239,.239) + rng.choice([0.,0.,0.,0.,0.,pi*.5,-pi*.5,0.])
                lev=1 if (j<=5 and abs(x)<63 or (abs(x)>13 and j<9 and rng.random()<.148)) else 0
                story=int(rng.choice([1,2,2,2,2,2,3,3,3,3,4]))
                h=story*rng.uniform(2.68,3.47)
                if j>=7 and abs(px)<37:h*=.82
                if -55.<px<-24. and 145.<py<181.:h=min(8.12,h)
                house(g,[px,py,z+.106],rng.uniform(6.271,9.792),rng.uniform(6.49,10.101),h,rot,rng,lev,story)
                if lev and rng.random()<.497:
                    foliage(plants,[px+rng.uniform(-3,3),py-5.316,z+1.27],rng.uniform(2.,4.21),rng.uniform(2.,4.21),PINK,1.,rng.uniform(0.,pi))
    w.save(g,'town');w.save(base,'pier');w.save(plants,'plant',collision=False)
    g=Shape('圣潮钟楼 · 钟室与双向拱洞')
    town_walls(g,[0.,223.,0.],21.4,19.02,11.6,26.74)
    center=tower(g,[0.,223.],26.74,36.4)
    w.save(g,'tower')
    return center
def boats(w):
    moor(w,[-15.,-34.],1.31,7.1,0,.28,534)
    moor(w,[17.,4.],1.934,11.8,3,.15,21)
    moor(w,[21.,58.],2.901,11.2,1,.421,82)
    moor(w,[-25.,73.],.25,13.2,1,.491,54)
    moor(w,[28.,99.],2.74,9.63,1,.175,41)
    moor(w,[-34.2,111.],1.57,12.34,3,.0,4)
    for j,x in enumerate([-88,-73,-62,-47,-24,-7,12,26,40,56,73,84]):
        y=130.+x*x*.001+sin(j*1.728)*4.851
        moor(w,[x,y],radians(63.+sin(j*.61)*36.),(22.21 if j==2 else 6.21+4.37*(.5+.5*cos(j*2.87))),[3,0,2,3,1,0,3,0,1,3,0,3][j],0.,j,0 if j not in (2,3,4,6) else 1)
    for j in range(9):
        moor(w,[-287.+j*81.,-203.-(j%3)*47.],.84+j*1.61,13.+sin(j)*1.66,1,.72,11+j,0)
def build():
    w=World(1)
    entrance(w)
    coast_port(w)
    center=terrace(w)
    boats(w)
    backdrop(w,729,intervals=((-77,-14),(-11,82),(112,163),(191,255)),dist=905.)
    w.write(sun=[.738,.31,.596],sky=-.093,shadow=[0.,113.,431.],near=[0.,201.,161.],seaBox=[0.,74.,679.],bell=center.tolist(),height=56.)
if __name__=='__main__':build()
