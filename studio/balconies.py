"""The bay windows, terrace supports and close-flowering climber in the two
additional still views. Parametric botanical details use real folded surfaces."""
from surface import *
from cabinet import get
from town import house,joinery,balcony
from coast import foliage

def arcade(sc):
    # Continue the near rooms on the two sides of the central steps but
    # leave a deep opening underneath at the top of the smaller stair.
    rng=np.random.default_rng(42190+sc)
    p=V(get(sc)['pose'][:3])
    for sign in [-1,1]:
        near=(8.964 if sign<0 else 8.239) if sc==3 else 7.887
        d=(7.672 if sign>0 else 5.613) if sc==3 else (7.06 if sign<0 else 5.891)
        edge=(2.108 if sign>0 else 2.062) if sc==3 else (2.147 if sign<0 else 1.981)
        inner_stairs=sign==(1 if sc==3 else -1)
        h=3.616 if inner_stairs else 2.663
        ground=-2.348 if inner_stairs else -6.981
        base=p+V([sign*(edge+2.152),near+d*.5,ground])
        g=Shape('夹道 · '+('花窗' if sign<0 else '檐廊'))
        angle=-sign*pi*.5
        house(g,base,d,4.3,h-ground,angle,rng,3,2 if inner_stairs else 3,0,True)
        r=rotation(angle)
        g.local(base+r@V([0,-2.15,0]),r)
        if inner_stairs:
            g.box([0.,2.858,-3.56],[d-.085,2.810,7.133],WEAR,1.012,uvscale=2.746)
            # True overhang carried on a sequence of shaped stone brackets.
            for x in np.linspace(-d*.437,d*.437,5):
                g.beam([x,1.552,-1.842],[x,.079,-.132],.235,.249,WOOD,.86)
                g.box([x,.754,-.123],[.328,1.933,.233],WOOD,.761,uvscale=2.299)
                for row in range(14):
                    g.box([x,1.493,-.319-row*.487],[.533,.471,.477],STONE,rng.uniform(.77,1.066),uvscale=1.71)
            g.box([.0,-.087,-.074],[d+.064,.352,.231],STONE,1.073,uvscale=2.32)
        else:
            for j in range(4):
                x=(.183*j-.318)*d
                g.box([x,.009,ground*.114],[.398,.195,2.821],STONE,.793,uvscale=1.81)
        # A drainage channel, cast-iron hangers and a very thin clothesline.
        g.tube([[-d*.503,-.396,h-ground-.015],[d*.503,-.396,h-ground-.155]],.066,IRON,'5f483c',sides=12)
        for x in np.arange(-d*.458,d*.46,.489):
            g.beam([x,-.006,h-ground-.166],[x,-.396,h-ground-.116],.023,.039,IRON,'4c3a32')
        yield g,'prop'
def leaf(g,pos,heading,normal,length,width,tone,flower=False):
    # A midrib and two slightly asymmetric folded halves.
    D=unit(heading)
    across=unit(np.cross(D,normal))
    out=unit(np.cross(across,D))
    pts=V([pos,pos+length*.27*D+width*across,pos+length*.671*D+width*.71*across,
            pos+length*D+out*width*.512,pos+length*.72*D-width*.821*across+width*.108*out,
            pos+length*.366*D-width*across,pos+length*.466*D+out*width*.411])
    normal=unit(out[None]+V([0.,.418,.288,.117,-.362,-.417,0.])[:,None]*across)
    uv=V([[.5,.02],[.97,.28],[.82,.72],[.51,.99],[.14,.72],[.03,.35],[.491,.47]])
    f=np.array([[6,1,0],[6,2,1],[6,3,2],[6,4,3],[6,5,4],[6,0,5]],'i4')
    c=V(tone)*V([.644,.893,1.03,1.08,.947,.891,1.106])[:,None]
    g.push(pts,normal,uv,c,PETAL if flower else SOLID,0.,f)
def blossom(g,point,d,rng,scale,pink):
    e=unit(np.cross(d,V([.052,.426,1.])))
    n=np.cross(e,d)
    a=rng.uniform(0,TAU)
    pigment=rgb(rng.choice(['ed458c','bd206c','e239a1','f266a7','ae1859','da347a']) if pink else
                rng.choice(['b865d0','9443aa','b853c0','8754ac','da87d4','993a97']))
    for j in range(3):
        az=a+j*TAU/3.+rng.uniform(-.16,.16)
        ax=e*cos(az)+n*sin(az)
        ray=unit(d*rng.uniform(.24,.94)+ax)
        tip=point+scale*(d*.016+ax*.012)
        leaf(g,point,ray,d-.543*ax,scale*rng.uniform(.054,.089),scale*rng.uniform(.016,.039),pigment*rng.uniform(.68,1.091),True)
        if j==0 or rng.random()<.41:
            g.tube([point,tip+scale*d*.016],[.0032*scale,.0023*scale],SOLID,'e7b876',sides=4)
            g.ellipse(tip+scale*d*.016,V([.0054,.0054,.0078])*scale,PETAL,'fff0c4',N=3)
def blossom_wall(sc):
    rng=np.random.default_rng(23813+sc)
    eye=V(get(sc)['pose'][:3])
    g=Shape('三角梅 · 木质藤与三瓣苞片')
    g.local(eye)
    # Woody stems rooted in the mortar joints. Longer canes seek the sun,
    # shorter stems cascade back down the stone face.
    y=8.14 if sc==3 else 8.818
    z0=-.732 if sc==3 else -1.465
    reach=1.219 if sc==3 else .952
    depth=-5.91 if sc==3 else -3.438
    trunk=V([[-1.986,y+.296,depth],[-1.918,y+.168,depth*.719],[-1.833,y,depth*.491],
                [-1.792,y+.063,z0-.297],[-1.693,y-.071,z0+.179]])
    g.tube(trunk,[.066,.071,.049,.037,.019],WOOD,.731,11,rough=.111)
    for i in range(16):
        a=trunk[2+(i%2)]
        height=z0+(.358 if sc==3 else .241)+rng.uniform(-1.274,.437)
        span=reach*rng.uniform(.179,1.034)
        if i in (0,5,8):
            span=reach*(.933+.047*(i==0));height=z0-.423*rng.random()
        end=V([-1.672+span,y+rng.uniform(-1.193,1.047),height])
        rise=rng.uniform(.126,.763)
        def point(t):return blend(a,end,t)+UP*(rise*math.sin(t*pi))+NORTH*.083*math.sin(2.*pi*t)
        stem=V([point(t) for t in np.linspace(0.,1.,10)])
        g.tube(stem,np.linspace(.023,.005,10),WOOD,rng.uniform(.51,.921),6)
        for j in range(11):
            fr=rng.uniform(.173,1.)
            p=point(fr)
            delta=unit(rng.normal(size=3)*V([.477,.699,.584])+[.218,-.119,.083])
            tip=p+delta*rng.uniform(.134,.429)
            g.tube([p,(p+tip)*.5+UP*.028,tip],[.009,.0058,.0023],WOOD,.711,5)
            for k in range(6):
                loc=blend(p,tip,rng.uniform(.142,1.))
                bearing=unit(rng.normal(size=3)+[.101,-.116,.169])
                normal=unit(rng.normal(size=3)+[.347,-.632,.683])
                leaf(g,loc,bearing,normal,rng.uniform(.087,.179),rng.uniform(.032,.062),rgb(rng.choice(['43612d','284729','566629','637433','475128']))*rng.uniform(.66,1.146))
            if j%4==0:
                foliage(g,tip,.497,.555,OLIVE,.86,rng.uniform(0,pi),3)
            if fr>.28:
                if j%3==0:foliage(g,tip,.427,.437,PINK if sc==3 else LILAC,rng.uniform(.811,1.02),rng.uniform(0,pi),3)
                for k in range(rng.integers(2,6)):
                    off=unit(rng.normal(size=3)+delta*[.42,.21,.77])
                    bud=tip+off*rng.uniform(.009,.076)
                    g.tube([tip,bud],[.0038,.0022],WOOD,.788,4)
                    blossom(g,bud,off,rng,rng.uniform(.682,1.265),sc==3)
    yield g,'plant'
