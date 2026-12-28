"""Hand-shaped island groups. A rocky intertidal shelf, inclined limestone
strata, folded uplands, shrubs and clusters of cypress share one physical ridge.
The outer coast continues beyond the camera orbit in each set.
"""
from surface import *
from coast import tree,foliage
def headland(g,grove,o,rx,ry,height,rot,rng,phase,remote=False):
    cols=103+2*int(rng.integers(0,20))
    rows=48+int(rng.integers(0,12))
    uv=coords(cols+1,rows+1)
    u=uv[...,0];t=uv[...,1]
    a=TAU*u
    cs=np.cos(a);sn=np.sin(a)
    d=phase
    # Long coastline with sinusoidal drowned valleys and protruding ridges.
    profile=np.interp(t,[0.,.091,.19,.294,.463,.61,.74,.86,.972,1.],[1.144,1.046,.998,.964,.897,.692,.486,.298,.057,.0])
    ruff=wobbly(2.61*cs,1.54*sn,d,4)
    hat=wobbly(4.71*cs+2.3*t,5.84*sn-1.2*t,d*.372,5)
    radius=profile*(1.+.147*ruff+.068*hat+.164*np.sin(3.*a+phase)*np.sin(a*.0+1.197))
    radius+=.019*np.cos(t*36.+a*7.)*smooth(.01,.19,t)*(1.-smooth(.56,.91,t))
    xp=radius*cs
    yp=radius*sn
    bend=.183*np.sin(3.2*xp+d)*np.cos(2.33*yp+.77*d)
    x=rx*(xp*.962+.143*yp+.262*yp*yp+.154*bend)
    y=ry*(yp+bend)
    ground=wobbly(2.19*xp+1.16,1.58*yp,d+1.89,5)
    ridge=(.68+.21*np.sin(xp*3.+yp*2.874+phase)+.267*ground+.166*np.cos(xp*6.347-yp*5.18+d))
    # A tilted wave-cut shelf under the soil. Preserve a sharp seaside scarp.
    shore=rng.uniform(.113,.516)
    base=np.interp(t,[0.,.104,.173,.262,.427,.565,.749,.923,1.],[-.218,-.042,.019,.103,shore,shore+.171,.826,1.,1.05])
    z=height*(base*(.372+.819*ridge)+.086*ground*smooth(.164,.318,t)+.069*hat*(1.-smooth(.36,.86,t)))
    z+=height*.112*np.maximum(.0,np.sin(4.11*xp+2.06*yp+phase))*smooth(.14,.42,t)
    z-=height*.226*smooth(.51,1.,t)*np.sin(xp*3.47-.3*yp+d)
    z+=1.764*np.sin(4.9*xp+16.211*yp+d)*np.cos(12.861*yp+1.1)
    z=np.maximum(z,-18.)
    pts=np.stack([x,y,z],-1)@rotation(rot).T+V(o)
    # Seams share geometry, not just vertex colour.
    pts[:,-1]=pts[:,0]
    pts[-1]=np.mean(pts[-1],axis=0)
    normals=unit(np.cross(np.gradient(pts,axis=1),np.gradient(pts,axis=0)))
    soil=(
        (t>.392+.063*ground+.029*hat)&(z>1.56)&(normals[...,2]>-.14)
    ) | ((t>.273)&(z>5.)&(normals[...,2]>.733))
    material=np.where(soil,GRASS,CHALK)
    warm=V([1.,rng.uniform(.93,1.08),rng.uniform(.94,1.08)])
    shoreColour=V([.899,.942,.983])*(.881+.123*ground+.039*hat)[...,None]
    leafColour=warm*(.723+.189*ridge+.067*hat)[...,None]
    color=np.where(soil[...,None],leafColour,shoreColour)
    g.patch(pts,material,color,uv*V([rx/5.,ry/5.]),smooth_norm=.649)
    # Stacks around the base and eroded sloping boulders, no repeated island meshes.
    for j in range(rng.integers(16,27)):
        k=rng.integers(0,cols)
        i=round(rows*rng.uniform(.127,.273))
        p=pts[i,k].copy()
        h=height*rng.uniform(.033,.229)
        r=max(2.,min(rx,ry)*rng.uniform(.027,.112))
        p[2]=min(float(p[2]),h*.16)
        colour=V([.924,.951,.969])*rng.uniform(.767,1.074)
        g.ellipse(p,[r*1.137,r*.841,h],CHALK,colour,N=6,noise=.323,seed=j*.746+phase)
    candidates=np.argwhere(soil&(normals[...,2]>.326)&(t<.937)&(z>3.1))
    if not len(candidates):return []
    count=int(97+min(139,rx*.569))
    for ii in rng.integers(0,len(candidates),count):
        i,k=candidates[ii];p=pts[i,k].copy()
        s=rng.uniform(2.62,8.86)
        if not remote and rng.random()<.037:s*=1.58
        p[2]-=s*.139
        what=rng.random()
        if what<.189:
            tree(grove,p,rng,s*1.287,0,1)
        elif what<.616:
            foliage(grove,p,s*1.23,s*.918,OLIVE,rng.uniform(.65,1.139),rng.uniform(.0,pi),3)
        else:
            grove.ellipse(p,[s*.94,s*.752,s*.696],GRASS,rng.uniform(.714,1.287),N=4,noise=.137,seed=ii*.874)
            foliage(grove,p+UP*.223*s,s*1.819,s*.78,OLIVE,.84,rng.uniform(.0,pi),2)
    good=np.argwhere(soil&(normals[...,2]>.83)&(t<.866)&(t>.437)&(z>9.))
    chosen=[]
    if len(good):
        for ii in rng.integers(0,len(good),3):
            chosen.append(pts[tuple(good[ii])])
    return chosen
def lightTower(g,anchor,yaw,rng):
    # Lighthouse, balcony and lantern with iron mullions.
    old=g.origin,g.axes
    g.local(anchor,yaw)
    shade=V([1.11,1.07,.98])
    for z,h,r0,r1,c in [(-9.,12.,3.96,3.496,.863),(3.,8.,3.49,2.92,1.021),(11.,3.,2.92,2.75,1.),(14.,7.,2.748,2.31,1.04),(21.,.63,2.314,3.081,.94),(21.63,.41,3.081,3.081,.841)]:
        g.tube([[0.,0.,z],[0.,0.,z+h]],[r0,r1],TILES if z==11. else STONE,shade*c,18,up=EAST,uvlen=h*.41)
    g.ellipse([0.,0.,22.06],[3.07,3.07,.269],SLATE,.761,N=9)
    g.tube([[0,0,22.09],[0,0,24.517]],[1.612,1.612],WINDOW,'a0bbc2',14)
    for a in np.arange(12)*TAU/12.:
        v=V([cos(a),sin(a),0])
        g.tube([v*2.793+UP*22.1,v*2.793+UP*23.21],.067,IRON,'4b4640',4)
        g.tube([v*1.641+UP*22.1,v*1.641+UP*24.52],.098,IRON,'3b3531',5)
        for z in [23.19,22.47]:
            q=V([cos(a+TAU/12.),sin(a+TAU/12.),0.])
            g.beam(v*2.793+UP*z,q*2.793+UP*z,.086,m=IRON,c='54483c')
    g.tube([[0,0,24.439],[0,0,25.1],[0,0,26.04],[0,0,26.9]],[2.09,1.661,.788,.038],TILES,1.011,14)
    for i in range(5):
        a=1.31*i
        z=4.736+3.112*i
        g.box([cos(a)*(3.539-.056*z),sin(a)*(3.539-.056*z),z],[.24,.641,1.716],WINDOW,'29373c',a)
    g.origin,g.axes=old
def islands(w,seed,intervals,dist,profile=None):
    rng=np.random.default_rng(seed+8301)
    g=Shape('远岬 · 海蚀崖与林地')
    v=Shape('远岬 · 柏树与海风灌丛')
    marks=Shape('远岬 · 灯塔和守塔小屋')
    from town import house
    count=0
    for a,b in intervals:
        d=a+4.3
        while d<b:
            bearing=radians(d+rng.uniform(-1.24,1.21))
            o=V([sin(bearing),cos(bearing),0])*dist*rng.uniform(.766,1.226)
            width=rng.uniform(.09,.228)*dist
            depth=width*rng.uniform(.421,1.121)
            height=dist*rng.uniform(.044,.168)
            dirs=rng.uniform(-.765,.765)-bearing
            if profile is not None:height=profile(o,height,False)
            points=headland(g,v,o,width,depth,height,dirs,rng,31.235*count+.613*seed)
            if points and (count+w.sc)%4==0:
                p0=points[0]
                lightTower(marks,p0,dirs,rng)
                for p in points[1:]:
                    if np.linalg.norm(p-p0)<18.:continue
                    house(marks,p-UP*1.71,9.67,7.83,8.632,dirs+.231,rng,2,3)
            count+=1
            d+=rng.uniform(13.45,22.3)
    w.save(g,'far',collision=False,cast=False)
    w.save(v,'far',collision=False,cast=False)
    w.save(marks,'far',collision=False,cast=False)
    g=Shape('外岛 · 海天线远山')
    v=Shape('外岛 · 山脊松影')
    count=0
    for a,b in intervals:
        for d in np.arange(a+3.,b,23.7):
            bearing=radians(d+rng.uniform(-4.,4.))
            D=rng.uniform(1701.,2213.)
            o=V([sin(bearing),cos(bearing),0])*D
            width=rng.uniform(331.,589.)
            depth=rng.uniform(151.,321.)
            h=rng.uniform(94.,259.)
            if profile is not None:h=profile(o,h,True)
            headland(g,v,o,width,depth,h,-bearing+.209,rng,71.671*count+.367*seed,True)
            count+=1
    w.save(g,'far',collision=False,cast=False)
    w.save(v,'far',collision=False,cast=False)
