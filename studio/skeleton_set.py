"""Set two. A dragon fossil lying on the sea bed, with fused but hollow skull.
Local coordinates of skull: muzzle in +X, orbital canal along +Y, up is +Z.
"""
from surface import *
from coast import *
from town import *
from ships import *
from ivory import tooth, ribrow
CRANIUM=V([22.,278.,0.])
def fossil_skull(world):
    from skimage.measure import marching_cubes
    from scipy.ndimage import zoom,gaussian_filter
    rng=np.random.default_rng(1159)
    s=.409
    x=np.arange(-39.,63.,s,dtype='f4')[:,None,None]
    y=np.arange(-26.,26.,s,dtype='f4')[None,:,None]
    z=np.arange(-9.,41.,s,dtype='f4')[None,None,:]
    t0=time.time()
    print('Carving the orbital passages',x.size,y.size,z.size,flush=True)
    def el(a,b,c,rx,ry,rz,bend=0.,slope=0.):
        u=x-a;v=y-b
        w=z-c+u*bend+v*slope
        return (np.sqrt((u/rx)**2+(v/ry)**2+(w/rz)**2)-1)*min(rx,ry,rz)
    def capsule(p,q,r,oval=1.):
        a=x-p[0];b=y-p[1];c=z-p[2]
        d=V(q)-V(p)
        u=(d[0]*a+d[1]*b+d[2]*c)/float(d@d)
        u=np.clip(u,0.,1.)
        return np.sqrt((a-u*d[0])**2+(b-u*d[1])**2+((c-u*d[2])/oval)**2)-r
    def union(a,b,k=1.34):
        h=np.maximum(0.,k-abs(a-b))
        return np.minimum(a,b)-h*h*(.25/k)
    def carve(a,b,k=1.12):return -union(-a,b,k)
    density=el(-6.8,0.,17.46,23.63,20.41,17.91,-.017)
    # Frontal bone, nasal bridge and hooked premaxilla.
    for spec in [(12.,0,20.,20.,16.14,10.131,.321),(29,0,14.4,22.,11.37,6.98,.212),(42.,0,12.,12.8,8.81,6.22,.281),(49.,0,8.5,6.62,6.87,6.43,.54),(-18.,0,13.,11.,14.,15.94,-.086),(-4.,0,7.92,17.91,16.31,10.74,.172)]:
        density=union(density,el(*spec),2.17)
    for side in (-1,1):
        # Thick cheek bone, brow ridge, paired laminated lower jaws.
        b=side
        for a,c,r,oval in [
            ((-20,14*b,11.),(13,15*b,11.6),4.48,1.021),
            ((8.,15*b,10.),(28.,9*b,11.),3.57,.86),
            ((-13,13*b,9.),(-4.,16*b,24.),4.83,1.1),
            ((-7.,16*b,29.),(13.,13.5*b,27.3),4.24,1.079),
            ((15.,12.*b,21.),(37.,7.*b,15.),3.22,.817),
            ((-16.,13*b,3.8),(9.5,12.27*b,1.7),5.01,1.18),
            ((8.,12*b,1.45),(41.,5.7*b,1.14),3.37,1.02),
            ((39.,5.9*b,.74),(50.,2.3*b,1.46),3.33,1.04),
            ((-24.,10*b,16.),(-17.,14.*b,27.),3.69,1.08)]:
            density=union(density,capsule(a,c,r,oval),1.71)
    # Hollow the inside and cut the connected eye sockets from side to side.
    density=carve(density,el(-4.73,0.,19.21,19.6,11.09,12.73,-.013),1.94)
    eyes=el(6.62,0.,20.614,7.49,62.44,6.709,.116)
    density=carve(density,eyes,1.61)
    density=carve(density,el(-13.42,0.,22.418,4.61,49.,5.93,.28),1.12)
    density=carve(density,el(37.64,0.,15.04,4.57,46.7,2.56,.153),1.135)
    density=carve(density,el(21.73,0.,15.65,4.49,45.1,2.86,.48),1.138)
    density=carve(density,el(31.5,0.,6.493,30.92,75.,2.357,.021),.96)
    density=carve(density,el(-23.,0.,7.19,6.281,29.04,3.926,-.542),1.439)
    # Eroded laminae in mineralised bone, fused directly into the volume.
    for zoom0,strength in [(8.,.291),(3.,.124),(1.6,.049)]:
        sh=density.shape
        src=rng.normal(size=tuple(np.ceil(V(sh)/zoom0).astype(int))).astype('f4')
        val=zoom(src,np.asarray(sh)/np.asarray(src.shape),order=1,prefilter=False)
        density+=val*strength
    density+=.159*np.sin(x*1.082+np.sin(y*.769+z*.132)+z*.93)*np.sin(z*.813-y*.307)
    vertices,faces,norm,value=marching_cubes(density,0.,spacing=(s,s,s),allow_degenerate=False)
    print('Skull surface',len(vertices),'time',round(time.time()-t0,2),flush=True)
    vertices+=V([x.min(),y.min(),z.min()])
    # The interior of the vault acquires warm shadow tint.
    rad=(vertices[:,0]/21.)**2+(vertices[:,1]/13.5)**2+((vertices[:,2]-17.)/14.)**2
    shade=.773+.238*smooth(.637,1.22,rad)
    uv=np.stack([.07*vertices[:,0]+.037*vertices[:,1],-.091*vertices[:,2]],1)
    g=Shape('潮穴 · 头骨与贯通眼眶').local(CRANIUM)
    g.push(vertices,-norm,uv,shade[:,None]*V([1.037,1.014,.986]),BONE,0,faces)
    world.save(g,'skull')
    del density,vertices,faces,value,g
    crest=Shape('头冠 · 龙角、颧弓与齿列').local(CRANIUM)
    for b in [-1,1]:
        tooth(crest,[-6,14.*b,29.3],[11.,20.6*b,44.6],[37.63,19.*b,36.518],4.36,seed=.91+b,sides=26,rings=23,organ=.061,oval=.83)
        tooth(crest,[13.29,10.1*b,22.4],[27.,14.21*b,31.39],[47.34,12.9*b,27.14],2.37,seed=.17+b,sides=23,rings=20,organ=.074,oval=.871)
        tooth(crest,[-9.3,11.2*b,29.],[-26.,18.4*b,36.21],[-37.72,22.3*b,46.37],4.34,sides=24,seed=2.,organ=.076,c0=1.02)
        for k in range(5):
            j=k/4.
            p=V([-16.2-2.52*sin(j*pi),b*(9.+7.61*j),30.41-17.1*j])
            d=V([-14.8+3.2*j,b*(3.29+j*6.24),9.22-12.44*j])
            tooth(crest,p,p+d*.6+UP*rng.uniform(-1.6,2.36),p+d*rng.uniform(.75,1.34),rng.uniform(2.82,4.712),sides=16,rings=14,seed=k*1.91)
        # Orbital rim wrapping the side of the open channel.
        a=np.linspace(-.043*pi,.96*pi,26)
        pts=np.stack([6.6+8.49*np.cos(a),b*(15.4-1.51*np.cos(a)+.48*np.sin(a)),19.81+7.677*np.sin(a)],1)
        crest.tube(pts,1.171+.652*np.sin(a),BONE,.989,13,uvlen=3.7,up=NORTH,rough=.111)
        for i in range(13):
            x0=9.4+i*3.1+rng.uniform(-.25,.25)
            y0=b*(14.241-.171*x0)+rng.uniform(-.316,.34)
            z0=9.272- .0325*(x0-12.)
            l=2.77+rng.uniform(-.371,.479)+(1.374 if i in (2,7,11) else .0)
            tooth(crest,[x0,y0,z0+.494],[x0+.43,y0+.21*b,z0-l*.49],[x0-.38,y0,z0-l],.89,seed=i,c0=1.117)
            if i<11:
                tooth(crest,[x0+1.24,y0-b,3.23],[x0+1.35,y0-b,4.16],[x0+1.19,y0-b,5.34],.552,sides=9,rings=8,seed=i*2.,c0=1.09)
    for j in range(6):
        a=-17.+4.62*j
        p=V([a,0.,31.21+2.14*sin(j*.728)])
        tooth(crest,p,p+[-4.,1.38,4.39],p+[-10.+j*.49,1.04,10.31-j*1.15],3.38-j*.318,sides=18,rings=14,seed=j+.53,oval=.73)
    world.save(crest,'bone')
def chain(w):
    g=Shape('海上长廊 · 二十对肋骨')
    ribrow(g)
    w.save(g,'bone')
    g=Shape('龙颈 · 环椎与枢椎')
    for j in range(6):
        a=j/5.
        p=V([2.-3.*sin(a*pi),255.+19.66*a,7.132+.21*j])
        g.ellipse(p,[5.941+a,3.83,5.061],BONE,.897,N=12,noise=.103,seed=j*.71)
        tooth(g,p+UP*2.,p+UP*7.-NORTH*1.39,p+UP*13.2-NORTH*4.76,3.31,sides=19,seed=j*2.)
        for b in (-1,1):
            tooth(g,p+EAST*b*2.6,p+EAST*b*7.9+UP*4.,p+EAST*b*11.42-NORTH*4.88+UP*1.74,2.612,seed=j*.78)
    for j in range(8):
        a=j/7
        p=V([a*11.38,-2.-5.*j,2.133-3.*a])
        g.ellipse(p,[(1.-a*.6)*3.781,3.69,3.37*(1.-a*.491)],BONE,.899,N=8,noise=.117,seed=j*.66)
        tooth(g,p,p+UP*5.3,p+UP*(1.-a*.68)*9.673+NORTH*2.64,2.337*(1.-a*.629),sides=13)
    w.save(g,'bone')
def villages(w):
    rng=np.random.default_rng(40987)
    foundations=Shape('西岸 · 码头与城墙')
    green=Shape('港镇庭院 · 花木')
    town=Shape('龙骨港 · 晒网街')
    for j in range(24):
        y=-59.+j*13.213
        xedge=-64.6-2.61*sin(j*.659)+13.1*(1.-smooth(0.,8.,j))+5.*smooth(16.,23.,j)
        for band in range(5):
            x=xedge-6.5-13.7*band
            yy=y+sin(j*.68+band*.83)*.766
            z=max(1.03,1.61+5.3*band+.691*sin(.132*y+2.191*band)+.74*cos(x*.39))
            z+=smooth(1.,8.,band)*4.6*cos(j*.46)
            town_walls(foundations,[x,yy,0.],15.35,14.52,-4.31,z,STONE,.934)
            if rng.random()<.117 or (band==0 and j in [1,7,15,16,21]):
                for _ in range(rng.integers(2,6)):
                    tree(green,V([x,yy,z])+V([rng.uniform(-3.,3.),rng.uniform(-3.6,3.6),.162]),rng,rng.uniform(4.5,11.5),rng.integers(0,2),0)
                continue
            detail=1 if j<6 or band==0 or rng.random()<.213 else 0
            side=rng.choice([1,1,1,1,2,0])
            w0=rng.uniform(8.461,12.4);d=rng.uniform(8.39,11.92)
            rot=.5*pi*side+rng.uniform(-.153,.17)
            storey=int(rng.choice([1,2,2,2,3,3,4]))
            h=rng.uniform(2.871,3.45)*storey
            house(town,[x+.974*sin(j*1.69+band*d),yy+rng.uniform(-.91,.911),z+.1],w0,d,h,rot,rng,detail,storey)
            if band<2 and rng.random()<.58:
                foliage(green,[x+d*.49,yy-3.19,z+.043],3.514,4.056,rng.choice([PINK,LILAC]),.853,rng.uniform(.0,pi))
        if j in (4,13):
            w.save(town,'town')
            town=Shape('龙骨港 · 钓鲸街' if j==4 else '龙骨港 · 黑松街')
        if j%3==1:
            a=xedge+3.;b=yy-1.61
            foundations.box([a,b,1.35],[9.96,2.36,.287],WOOD,.91,uvscale=6.)
            for k in range(4):
                for sign in (-1,1):foundations.box([a-4.+k*2.79,b+sign*1.09,.741],[.231,.24,2.12],WOOD,.964)
    # A separate stepped headland and a lookout frame the initial roof-skimming pass.
    for j in range(5):
        for b in range(6):
            x=-58.72+10.52*b+1.2*cos(.77*j)
            y=-62.1+10.73*j+.83*sin(b)
            if y>-28.1 and x>-23.:continue
            z=1.49+max(0.,3.71*(4.-j)-1.831*b)
            town_walls(foundations,[x,y,0.],11.65,11.64,-4.,z,STONE,.896)
            if b==4 and j==1:
                # Slender arcaded turret on the right edge of the view.
                tower(town,[x,y],z+.12,27.8,.154,267)
                continue
            h=rng.uniform(5.21,10.13)
            house(town,[x,y+.81,z+.15],rng.uniform(7.963,9.88),rng.uniform(6.77,9.451),h,rng.uniform(-.42,.41),rng,1,2 if h<7.5 else 3)
            if rng.random()<.43:tree(green,[x-5.61,y+3.,z],rng,10.57,0,0)
    w.save(town,'town');w.save(foundations,'pier');w.save(green,'plant',collision=False)
def cliffs(w):
    rng=np.random.default_rng(9321)
    g=Shape('风化层 · 岩壁和泥灰质海崖')
    v=Shape('海崖 · 地中海柏')
    for j in range(8):
        p=formation(g,[-216.+rng.uniform(-24.,12.),-91.+j*68.],96.,81.,rng.uniform(51.,83.),rng,level=2,grass=True,count=6)
        scrub(v,p,rng,67,False,1.6)
    for x,y,a,b,h in [(-79.,-102.,31.,28.,23.93),(-16.,-38.,23.,25.,3.41),(-49.,-89.,21.,21.,12.34),(-74.,271.,44.,37.,19.),(-126.,319.,69.,59.,64.),(-73.,391.,68.,49.,49.),(10.,451.,67.,46.,39.),(105.,508.,109.,67.,49.),(193.,473.,51.,37.,32.),(249.,466.,21.,26.,17.),(-204.,-189.,66.,67.,43.),(-107.,-129.,29.,36.,21.),(257.,-56.,64.,51.,39.),(384.,164.,51.,48.,26.)]:
        p=formation(g,[x,y],a,b,h,rng,level=2,grass=True,count=8)
        scrub(v,p,rng,51 if h>12. else 14,False,1.536)
    # The beach is a sand bar, curving from the base of the cliffs to the neck.
    p=isle(g,[-36.,294.],53.,35.,1.16,5.,84,17,CHALK,False,.72,.067,.37,[1.237,1.203,1.126])
    p=isle(g,[-51.,318.],62.,37.,1.17,.13,79,15,CHALK,False,.72,.109,.43,[1.253,1.22,1.076])
    for i in range(25):
        p=V([-32.-rng.uniform(-32.,41.),340.+rng.uniform(-2.,11.),.236])
        r=rng.uniform(1.,4.79)
        g.ellipse(p,[r*1.268,r*.91,r*rng.uniform(.7,2.46)],CHALK,rng.uniform(.821,1.112),7,noise=.208,seed=i)
    w.save(g,'rock');w.save(v,'plant',collision=False)
    backdrop(w,255,intervals=((-82,5),(42,74),(119,145),(172,228)),dist=1063.)
def vessels(w):
    for j,y in enumerate([6.,18.,34.,45.,59.,78.,89.,108.,126.,144.,152.,173.,196.,217.,232.]):
        moor(w,[-40.-7.29*(1.+sin(1.53*j)),y],.372+.81*sin(.81*j),9.54+3.72*sin(.812*j),[3,0,3,0][j%4],0.,j*.92,0)
    for j,xy in enumerate([[-18.,25.],[-32.,103.],[-18.,173.],[-39.,247.]]):
        moor(w,xy,2.327-j*.65,12.2+sin(j),3,.0,j*1.82)
    # A solitary white triangle appears in the far opening of the eye.
    moor(w,[48.7,352.3],2.97,21.53,1,.43,741)
    moor(w,[82.,268.7],2.81,8.02,0,.07,903)
    for j,(x,y,L) in enumerate([(81.,95.,15.),(149.,163.,13.),(113.,192.,19.),(204.,206.,15.),(180.,314.,23.),(268.,301.,12.),(246.,408.,9.),(118.,432.,19.),(181.,401.,23.),(267.,539.,15.),(13.,-111.,11.),(124.,-98.,17.),(73.,-71.,9.),(85.,11.,17.)]):
        moor(w,[x,y],.53+j*.87,L,1,.491+.27*cos(1.192*j),j*1.613,0)
def build():
    w=World(2)
    chain(w)
    fossil_skull(w)
    villages(w);cliffs(w);vessels(w)
    w.write(sun=[.894,-.174,.677],sky=.039,shadow=[-21.,129.,586.],near=[24.,234.,181.],seaBox=[0.,135.,719.],skull=CRANIUM.tolist())
if __name__=='__main__':build()

