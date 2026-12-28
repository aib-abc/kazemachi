"""A second eroded portal for the cavern still. A continuous SDF from the
old gallery into a high, asymmetrical sea opening and its enclosing headland."""
from surface import *
from grotto import crossSection
def cavern():
    from scipy.ndimage import map_coordinates
    from skimage.measure import marching_cubes
    from shellclean import prune
    def mx(a,b,r):
        return np.maximum(a,b)+np.maximum(0.,r-abs(a-b))**2/(4.*r)
    # Survey of the eroded lip. Datum is mean sea level, not the wave crests.
    levels=[-12.,-5.,-2.18,-.32,1.5,4.3,5.64,9.04,12.4,16.51,20.22,22.72,24.5,28.87,32.96,36.81,38.81,39.64,48.2,68.]
    west=[-5.,-5.,-5.21,-7.04,-11.39,-13.41,-14.46,-14.71,-13.97,-11.93,-10.67,-10.14,-8.3,-7.71,-6.84,-4.04,-1.78,.03,5.,18.]
    east=[4.,4.,1.28,2.38,4.49,7.46,8.41,10.34,11.66,13.35,13.68,13.99,13.96,12.9,10.88,6.55,2.94,.04,-5.,-16.]
    rng=np.random.default_rng(93074)
    rngmap=rng.normal(0.,1.,(90,90,90)).astype('f4')
    # A nonuniform station spacing keeps both the distant transition and
    # the hand-width fracture field at the waterline without a stitched seam.
    xs=np.arange(-47.,49.,.312,dtype='f4')
    ys=np.r_[np.arange(-9.,40.,.522),np.arange(40.,124.,.248)].astype('f4')
    zs=np.arange(-10.,69.,.291,dtype='f4')
    area=np.empty((xs.size,ys.size,zs.size),'f4')
    print('Quarry',area.shape,flush=True)
    x=xs[:,None,None];z=zs[None,None,:]
    L=PchipInterpolator(levels,west)(z).astype('f4')
    R=PchipInterpolator(levels,east)(z).astype('f4')
    for h in range(0,len(ys),13):
        y=ys[None,h:h+13,None]
        c=crossSection(y).astype('f4')
        oldwall=(np.hypot((x-c[...,0])/(c[...,1]*.995),(z-c[...,2])/c[...,3])-1.)*c[...,1]
        # Narrow throat on an irregular shelf, wider before and beyond it.
        breadth=3.97*smooth(95.3,68.,y)+2.39*smooth(98.,106.,y)
        angle=.119*y+.206*z
        drift=.52*np.sin(angle)+.28*np.cos(.53*y-.32*z)
        core=mx(L+drift-x-breadth,x-(R+drift+breadth),2.34)
        core=mx(core,z-39.14-.086*(y-99)**2,2.271)
        core=mx(core,-5.19-z,1.4)
        cold=smooth(27.,52.,y)
        core=blend(oldwall,core,cold)
        # Two small wet grottoes open into the main chamber above the sea.
        for a,b,c,d,e,k in [(-15.,86.4,9.,5.7,6.2,4.1),(-12.6,95.,22.7,3.81,3.7,2.9),(14.51,86.,28.3,4.,6.,6.)]:
            alcove=(np.sqrt(((x-a)/d)**2+((y-b)/e)**2+((z-c)/k)**2)-1.)*min(d,e,k)
            core=-mx(-core,-alcove,1.33)
        end=y-103.09+1.16*np.sin(.42*x+.19*z)+1.36*np.cos(.29*z-.276*x)
        ceiling=z-55.8-3.*np.sin(.106*x+.009*y)-2.2*np.cos(.13*y)
        wall=mx(abs(x)-37.2-2.896*np.sin(.232*y+.084*z),ceiling,6.271)
        wall=mx(wall,end,3.32)
        mass=mx(wall,-core,1.988)
        # Sun enters from a fissure behind the viewer.
        shaft=(np.hypot((x-4.2-.988*z)/5.2,(y-30.-1.555*z)/5.6)-1.)*5.36
        mass=mx(mass,-np.maximum(shaft,11.49-z),2.91)
        ptr=np.where(abs(mass)<4.73)
        a,b,c=xs[ptr[0]],ys[h+ptr[1]],zs[ptr[2]]
        def grit(freq):
            return map_coordinates(rngmap,np.stack([(a+.18*c)*freq,b*freq*.847,(c-.27*a)*1.13*freq]),mode='grid-wrap',order=1,prefilter=False)
        seam=.283*np.sin(.263*a+1.02*c+.67*b)+.121*np.sin(2.08*c-.8*a+.076*b)
        relief=(.552*grit(.231)+.31*grit(.613)+.151*grit(1.418)+.066*grit(2.461))*(1.-.12*smooth(97.,104.,b))
        mass[ptr]+=relief+seam
        area[:,h:h+y.size,:]=mass
    verts,f,n,_=marching_cubes(area,0.,allow_degenerate=False)
    del area
    verts,f,good=prune(verts,f);n=-n[good]
    # Convert the voxel gradient and the vertices back into world metres.
    gradient=np.gradient(ys)
    n[:,0]/=.312;n[:,2]/=.291;n[:,1]/=np.interp(verts[:,1],np.arange(len(ys)),gradient)
    n=unit(n)
    verts[:,0]=verts[:,0]*.312+xs[0]
    verts[:,1]=np.interp(verts[:,1],np.arange(len(ys)),ys)
    verts[:,2]=verts[:,2]*.291+zs[0]
    x,y,z=verts.T
    wash=.932+.137*wobbly(x*.187+z*.301,y*.297+z*.147,.536,4)+.07*np.sin(.347*y+.53*z)
    salt=smooth(97.8,104.,y)
    colors=wash[:,None]*V([.772,.981,1.154])+salt[:,None]*V([.071,.026,-.097])
    mat=np.where(z<1.94,WET,CAVE)
    g=Shape('潮洞 · 侧蚀穹顶与双龛')
    g.push(verts,n,np.stack([x*.071+.071*y,z*-.193],1),colors,mat,0,f)
    yield g,'cave'

def shores():
    rng=np.random.default_rng(21795)
    g=Shape('熔岩 · 水下尖礁与潮台')
    for j,(x,y,z,r) in enumerate([(-6.85,64.16,-.761,4.396),(10.72,69.54,-.672,3.37),(13.64,80.24,.39,5.145),
          (14.91,91.22,1.91,5.101),(9.11,94.71,.224,3.499),(-15.01,89.61,.53,5.081),(-13.2,95.23,.319,3.477)]):
        g.ellipse([x,y,z],[r,r*.821,r*.587],WET,[.764,.921,1.071],N=29,noise=.254,seed=j*.549,rmat=rotation(.361*j))
        for k in range(17):
            dt=rng.random()*TAU
            s=rng.uniform(.072,.356)*r
            a=x+r*math.cos(dt)*rng.uniform(.5,1.226)
            b=y+r*math.sin(dt)*rng.uniform(.7,1.172)
            g.ellipse([a,b,z+rng.uniform(-.23,.36)*r],[s,s*1.083,s*.671],WET,rng.uniform(.693,.994),
                N=9,noise=.297,seed=k*.471,rmat=around(unit(rng.uniform(-1,1,3)),.59))
    yield g,'rock'
    # Formations hang from the actual arched ceiling, with a hooked edge and
    # a ring of shorter needles on the less exposed face.
    g=Shape('凝灰岩 · 滴帘')
    for k,(x,y,z,d,r) in enumerate([(-9.52,98.78,26.7,4.83,1.637),(-5.16,98.42,36.31,3.92,1.26),
       (-1.23,99.27,40.29,2.84,.92),(5.18,98.99,38.26,3.31,1.173),(11.6,99.1,33.,3.116,1.339)]):
        for j in range(7):
            s=1. if j==0 else rng.uniform(.17,.47)
            root=V([x,y,z+1.33])
            if j:root+=V([rng.uniform(-.6,.71),rng.uniform(-.89,.84),rng.uniform(.041,.493)])*r
            norm=1 if x<0 else -1
            p=np.linspace(0.,1.,29)
            h=root-UP*(p[:,None]*(d+1.34)*s)+EAST*(p**1.6*1.219*s*norm)[:,None]+NORTH*(.117*np.cos(p*6.21+j))[:,None]
            rad=r*s*((1.-p)**1.87*.781+.191*(1.-p)+.019)*(1.+.156*np.sin(p*12.619+k))
            g.tube(h,rad,CAVE,V([.861,.947,1.011])*rng.uniform(.761,1.118),17,uvlen=3.41,up=EAST,rough=.137,phase=j)
    yield g,'cave'
