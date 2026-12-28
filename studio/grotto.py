"""The Blue Cathedral. A navigable salt-eroded cavern, open to the sea.
The tunnel, skylights, holing joints and outer headland are the same rock mesh.
"""
from surface import *
from coast import *
from ships import moor
from ivory import tooth
SUN=unit([.623,.981,.631])
# Northing, axis of passage, width, centre height, half-height.
tunnel=np.array([
[-275,-34,19,7,25],[-251,-22,16,9,28],[-223,-8,19,9,27],
[-202,2,27,8,24],[-181,4.,18.4,8,21],[-157,13.,13.4,8,18.33],
[-141,13.,17.31,9,21],[-119,9.,26.,6.,19.141],[-103,3.,22.,7.,17.],
[-83,-12.,14.3,5.4,11.12],[-66,-18.43,11.08,4.98,10.14],
[-54,-16.,13.76,5.,11.3],[-31,-3.83,20.42,8.,16.73],[-12,9.,21.88,7.,22.85],
[9,11.34,14.8,5.41,14.53],[24,5.,13.9,3.977,13.16],[39.,-1.,11.67,4.48,9.77],
[52.,-5.,15.544,5.33,16.03],[68.,-1.81,24.,8.5,27.16],
[88.,-1.,23.73,9.78,29.23],[104.,.69,17.351,10.53,23.81],
[113.,1.04,15.57,11.217,21.17],[124.,2.,19.711,12.,25.61],[143.,4.,27.,9.,34.52]])
crossSection=PchipInterpolator(tunnel[:,0],tunnel[:,1:],axis=0)
def rock_shell(w):
    from skimage.measure import marching_cubes
    from scipy.ndimage import map_coordinates
    t0=time.time()
    dx=.552
    xs=np.arange(-103.,110.,dx,dtype='f4')
    ys=np.arange(-278.,151.,dx,dtype='f4')
    zs=np.arange(-9.9,86.,dx,dtype='f4')
    x=xs[:,None,None];z=zs[None,None,:]
    density=np.empty((len(xs),len(ys),len(zs)),np.float32)
    print('Carving',density.shape,flush=True)
    # Continuous, repeatable value noise indexed in metres keeps slab interfaces welded.
    rng=np.random.default_rng(46360)
    noise=rng.normal(size=(76,76,76)).astype('f4')
    def minimum(a,b,k=.81):
        return np.minimum(a,b)-np.maximum(0.,k-abs(a-b))**2/(4.*k)
    def maximum(a,b,k=1.23):return -minimum(-a,-b,k)
    def elbow(x,y,z,sc):
        return np.sin(x*.784+y*.261+z*.214+sc)+.56*np.cos(z*1.231-.674*y+.416*x+sc)+.411*np.sin(x*.514-y*.32+z*1.549+sc*.573)
    for j in range(0,len(ys),18):
        y=ys[None,j:j+18,None]
        c=crossSection(y).astype('f4')
        cx,wi,cz,h=c[...,0],c[...,1],c[...,2],c[...,3]
        d=x-cx
        shift=.154*(z-4.)+.82*np.sin(.244*y+z*.194)+.67*np.sin(.428*z-.134*y)
        # Section is rounder in the upper galleries and sharply undercut below the tide line.
        core=(np.sqrt(((d-shift)/wi)**2+((z-cz)/h)**2)-1.)*np.minimum(wi,h)
        core+=.82*np.sin(.27*d+.36*y+.41*z)+.6*np.cos(.394*y+.553*z-.18*d)
        core+=.229*elbow(x,y,z,.368)
        # High exterior and its irregular sea-facing edge.
        end=y-111.72+4.9*np.sin(.132*x+.11*z)+4.4*np.sin(.246*x-.181*z)+2.44*np.sin(.367*z)
        end+=.163*z
        breadth=np.maximum(abs(x)-77.7-9.2*np.cos(.083*y+.041*z)-4.1*np.sin(z*.107+x*.079),-268.-y)
        crown=z-(56.16+9.17*np.cos(.036*y+.067*x)+7.46*np.sin(.073*y-.061*x)+3.1*np.cos(.121*x+.117*y))
        block=maximum(breadth,maximum(crown,end,5.21),8.11)
        field=maximum(block,-core,1.72)
        # Skylights tilt to admit the grazing sun. Two translucent coastal pools
        # see the sky through a slit instead of a round hole.
        for a,b,rx,ry,tx,ty in [(-.7,-191.,10.21,8.7,.9873,1.5546),(13.,-137.,7.5,11.,.958,1.529),(-11.,-89.,6.2,6.43,.981,1.561),(-14.,-47.,6.2,8.61,.993,1.547),(6.,-16.,9.7,11.421,.96,1.548),(13.,14.6,4.732,5.213,.996,1.592),(-6.,46.21,5.9,5.456,.975,1.55)]:
            if y[0,-1,0]<b-ry-17. or y[0,0,0]>b+ry+148.:continue
            f=np.maximum(.0,z-1.8)
            shaft=(np.sqrt(((x-a-tx*f)/rx)**2+((y-b-ty*f)/ry)**2)-1.)*min(rx,ry)
            shaft=np.maximum(shaft,4.5-z)
            field=maximum(field,-shaft,2.23)
        # Fracture bands and pitted limestone, sampled only close to an interface.
        layer=np.where(abs(field)<5.8)
        a,b,c=xs[layer[0]],ys[j+layer[1]],zs[layer[2]]
        def ridged(freq):
            return map_coordinates(noise,np.stack([a*freq+.41*c*freq,b*freq*.79,c*freq*1.21]),order=1,mode='grid-wrap',prefilter=False)
        ft=ridged(.152)*.792+ridged(.51)*.392+ridged(1.113)*.214+ridged(2.2)*.084
        field[layer]+=ft
        density[:,j:j+y.size,:]=field
    print('Carved %.2fs'%(time.time()-t0),flush=True)
    # Divide into adjacent complete slabs sharing the exact boundary density samples.
    # Re-evaluate gradients in the neighbouring slices to avoid lighting seams.
    for j in range(0,len(ys)-1,164):
        stop=min(j+164,len(ys)-1)
        layer=density[:,j:stop+1,:]
        verts,f,n,_=marching_cubes(layer,0.,spacing=(dx,dx,dx),allow_degenerate=False)
        from shellclean import prune
        verts,f,good=prune(verts,f)
        n=n[good]
        verts+=V([xs.min(),ys[j],zs.min()])
        x0,y0,z0=verts.T
        cx,wi,cz,h=crossSection(y0).T
        ext=smooth(1.088,1.571,np.sqrt(((x0-cx-.13*z0)/wi)**2+((z0-cz)/h)**2))
        harsh=(.14*wobbly(x0*.161+z0*.217,y0*.161+z0*.171,.739,4))
        tint0=.836+harsh+.081*np.cos(y0*.471+z0*.73+x0*.15)
        outer=ext*smooth(89.,111.,y0)
        color=tint0[:,None]*V([.762,.979,1.183])[None]+outer[:,None]*V([.266,.186,.013])
        st=np.stack([x0*.077+.127*y0,-z0*.174],1)
        mat=np.full(len(verts),CAVE,dtype='f4')
        mat[(z0>35.)&(np.abs(n[:,2])>.331)&(ext>.69)]=GRASS
        mat[(z0<1.24)]=WET
        g=Shape('玄武岩海蚀洞 · '+str(1+j//164))
        g.push(verts,-n,st,color,mat,0,f)
        w.save(g,'cave')
    del density
def stalactites(w):
    rng=np.random.default_rng(13713)
    g=Shape('滴石 · 交错的钟乳石')
    from scipy.spatial import cKDTree
    # Vertical ray / face intersections: each root is embedded in real ceiling.
    shell=[]
    for d in w.groups:
        if d['kind']!='cave':continue
        v,f=load_geo(5,d)
        shell.append(v[f,:3])
    tri=np.concatenate(shell);del shell
    shaftTree=cKDTree(tri[:,:,:2].mean(1))
    def roof(p):
        idx=shaftTree.query_ball_point(p[:2],1.007)
        if not len(idx):return np.nan
        a,b,c=tri[idx].transpose(1,0,2)
        e=b-a;f=c-a;q=p-a
        det=e[:,0]*f[:,1]-e[:,1]*f[:,0]
        good=abs(det)>1.e-8
        det[~good]=1.
        u=(q[:,0]*f[:,1]-q[:,1]*f[:,0])/det
        v=(e[:,0]*q[:,1]-e[:,1]*q[:,0])/det
        base=a[:,2]+e[:,2]*u+f[:,2]*v
        flag=good&(u>=-.000001)&(v>=-.000001)&(u+v<=1.000001)&(base>p[2]-7.)&(base<p[2]+4.)
        if not flag.any():return np.nan
        return base[flag].min()
    def spike(p,r,h,m=CAVE):
        z=roof(p)
        if not np.isfinite(z):return
        p=p.copy()
        end=p[2]-h
        p[2]=z+.65+.567*r
        h=max(1.32*r+1.,p[2]-end)
        u=np.linspace(0.,1.,14)
        shift=V([rng.uniform(-.43,.43)*r,rng.uniform(-.67,.67)*r,-h])
        path=p+u[:,None]*shift+np.sin(u*pi)[:,None]*V([.24*r,-.21*r,.04*h])
        profile=r*np.interp(u,[0.,.17,.42,.57,.81,.93,1.],[1.,.81,.654,.516,.251,.134,.013])
        g.tube(path,profile,m,V([.783,.982,1.191])*rng.uniform(.66,1.191),15,up=EAST,squash=rng.uniform(.696,1.1),rough=.217,phase=rng.random()*TAU)
    for j in range(268):
        y=rng.uniform(-246.,109.5)
        c,wi,cz,h=crossSection(y)
        a=rng.uniform(-1.082,1.086)
        z=cz+h*cos(a)
        x=c+wi*sin(a)+.154*(z-4.)
        size=rng.uniform(.314,1.86)
        top=V([x,y,z+2.74])
        endpoint=max(.0,1.-abs(a))
        l=min(2.1+.336*h+abs(a),rng.uniform(2.94,8.842))
        if -26.<y<24.:l*=.81
        spike(top,size,l)
        if j%3==0:
            spike(top+V([size*.89,.53,0]),size*.711,l*.749)
    for p,r,h in [([-12.52,100.3,23.41],2.4,7.341),([-8.71,104.,30.41],1.14,5.574),([3.2,103.,34.76],1.68,4.817),([16.4,106.6,27.73],1.692,5.321),([14.76,103.21,26.6],1.14,5.747),([-17.1,102.,17.83],3.81,8.877)]:
        spike(V(p),r,h)
    w.save(g,'cave')
def overhangs(w):
    rng=np.random.default_rng(66031)
    g=Shape('玄武岩 · 湿壁和暗礁')
    for j in range(436):
        y=rng.uniform(-249.,117.)
        c,wi,cz,h=crossSection(y)
        x=c+(-1 if j%2 else 1)*wi*rng.uniform(.68,1.11)
        r=rng.uniform(.52,3.94)
        p=[x,y,rng.uniform(-.328,.513)]
        g.ellipse(p,[r,r*1.29,r*rng.uniform(.431,1.378)],WET,V([.603,.851,.971])*rng.uniform(.61,1.13),N=7,noise=.234,seed=j*.317)
    for x,y,W,D,H in [(-4.5,-175.,5.1,3.,28.),(28.,-119.,5.61,7.,28.),(-10.2,-106.92,3.21,3.9,29.),(-6.,-67.,2.67,4.31,21.),(-14.,-23.,5.55,6.1,26.),(16.7,-14.7,2.71,4.47,38.),(7.1,11.72,2.415,3.42,23.),(-4.5,29.77,2.653,4.2,23.),(14.73,74.31,6.91,8.73,43.),(-20.41,89.71,8.11,7.64,22.)]:
        p=V([x,y,0.])
        v=coords(32,38)
        a=v[...,0]*TAU;u=v[...,1]
        r=1.051+.17*np.sin(3.01*a+u*1.94)+.113*wobbly(np.sin(a)*2.14+u,np.cos(a)*2.17+u*3.14,x,4)
        r*=1.23+.53*np.cos(3.95*u+1.09)-.41*np.sin(4.*u)**2
        path=p+np.stack([W*r*np.cos(a)+.32*np.sin(1.86*u),D*r*np.sin(a),H*(u-.093)],-1)
        g.patch(path,CAVE,[.593,.759,.869],uv=v*V([4.,3.]),smooth_norm=.382)
        for j in range(5):
            ang=.47+TAU*j/5.
            q=p+V([cos(ang)*W*1.13,sin(ang)*D*1.18,.24])
            rr=rng.uniform(.49,1.87)
            g.ellipse(q,[rr,.81*rr,rr*1.31],WET,[.697,.774,.81],N=6,noise=.296,seed=j+x)
    w.save(g,'cave')
def outercoast(w):
    rng=np.random.default_rng(89726)
    g=Shape('紫藤岬 · 断层与风化裂柱')
    green=Shape('紫藤岬 · 石楠与杜鹃')
    for j,(x,y,rx,ry,h) in enumerate([
        (-49.,171.,32.,33.,32.7),(-36.4,159.3,18.36,21.,23.2),
        (-67.,195.,42.,25.,40.6),(-89.,139.,39.,24.,32.33),
        (109.,141.,32.,36.,29.3),(133.,167.,31.,42.,24.28),
        (-139.,228.,56.,68.,68.6),(-209.,273.,83.,61.,77.3),
        (192.,209.,47.,51.,33.7),(262.,269.,54.,72.,71.2),
        (302.,367.,82.,48.,43.6),(-201.,375.,57.,48.,44.38),
        (184.,434.,55.,72.,46.9),(-228.,466.,59.,51.,51.7),
        (-143.,608.,57.,83.,65.28),(213.,636.,74.,61.,73.9),
        (278.,543.,68.,81.,56.7),(-298.,573.,118.,78.,91.17)]):
        p=formation(g,[x,y],rx,ry,h,rng,level=3,grass=True,count=14)
        scrub(green,p,rng,89,j<5,.649 if j<4 else 1.368)
        if j<4:
            n=len(p)
            for k in range(124):
                a=rng.integers(round(n*.693),round(n*.91))
                b=rng.integers(0,p.shape[1])
                root=p[a,b]
                s=rng.uniform(1.4,4.1)
                foliage(green,root-UP*.19*s,s*1.356,s*.926,rng.choice([LILAC,LILAC,LILAC,OLIVE]),rng.uniform(.81,1.231),rng.uniform(.0,pi))
    w.save(g,'rock');w.save(green,'plant',collision=False)
    g=Shape('天然桥 · 天鲸门')
    green=Shape('天鲸门 · 岩柏与悬垂植物')
    for x,y,a,b,h in [(-116.,434.,39.,31.,67.),(6.,433.,32.,29.,50.),(-11.53,428.,13.,19.,42.),(-103.,421.,28.,27.,49.)]:
        p=formation(g,[x,y],a,b,h,rng,level=3,grass=True,count=13)
        scrub(green,p,rng,86,True,1.017)
    u=coords(87,173)
    t=(u[...,1]-.5)*pi*1.193
    a=u[...,0]*TAU
    b=.432*wobbly(2.17*np.sin(a)+t*4.,2.09*np.cos(a)-t*3.8,7.147,5)
    r=(8.742+2.13*np.sin(t*3.17+.321)+1.041*np.sin(t*6.317+1.416))*(1.+.384*b)
    r+=.61*np.cos(6.*a+t*6.91)+.475*np.sin(11.*a+t*9.1)
    x=-54.7+(46.11+r*np.cos(a))*np.sin(t)
    z=2.4+(43.31+r*np.cos(a))*np.cos(t)+3.93*np.sin(t*2.37)
    y=430.1+r*np.sin(a)*1.641+2.181*np.sin(t*4.)-1.83*t
    co=np.stack([x,y,z],-1)
    g.patch(co,CHALK,(.808+.053*b)[...,None]*V([1.,.961,.969]),uv=u*V([6.,14.]),smooth_norm=.479)
    for j in range(120):
        i=rng.integers(27,139)
        k=rng.integers(-8,9)
        p=co[i,k].copy()
        r=rng.uniform(.737,4.1)
        g.ellipse(p,[r*1.48,r,r*.91],CHALK,rng.uniform(.741,1.07),N=6,noise=.268,seed=j*.832)
        if j%3:
            tree(green,p+UP*r*.384,rng,rng.uniform(2.7,6.914),int(rng.choice([OLIVE,1,LILAC,0])),1)
    w.save(g,'rock');w.save(green,'plant',collision=False)
    g=Shape('深海 · 海栈与礁盘');v=Shape('海栈 · 海风灌木')
    for j,(x,y,r,h) in enumerate([(-97.,278.,14.,33.),(-79.,296.,9.,18.),(-84.,304.,6.,27.),(106.,307.,18.,43.),(139.,282.,15.,24.),(65.,366.,15.,21.),(-118.,322.,17.,28.),(-105.,494.,18.,42.),(28.,514.,11.,19.),(62.,487.,15.,29.),(17.,611.,23.,43.),(152.,569.,12.,32.),(129.,387.,18.,38.)]):
        p=formation(g,[x,y],r,r*.973,h,rng,2,grass=True,count=8)
        scrub(v,p,rng,34,True,.821)
    w.save(g,'rock');w.save(v,'plant',collision=False)
    backdrop(w,1691,intervals=((-80.,-51.),(-38.,-12.),(17.,84.),(105.,154.),(173.,268.)),dist=1195.)
def oceantraffic(w):
    moor(w,[4.46,275.14],-.283,28.31,2,.334,513,1)
    for j,(x,y,L,style) in enumerate([(-132.,305.,14.,1),(89.,203.,12.,3),(-78.,225.,13.,1),(142.,368.,12.,1),(-145.,514.,18.,1),(-62.,613.,19.,1),(83.,743.,16.,1),(135.,486.,21.,1),(193.,325.,16.,1),(-273.,339.,22.,2),(-169.,724.,15.,1),(-173.,411.,11.,1)]):
        moor(w,[x,y],.933+1.94*j,L,style,.43,516+j,1)
def build(reuse=True):
    w=World(5)
    tmp=Path('work/area5/shell.json')
    if reuse and tmp.exists():
        pieces=json.loads(tmp.read_text(encoding='utf8'))['groups'][:7]
        for d in pieces:
            assert (w.root/(d['key']+'.npz')).exists()
        w.groups=pieces
        w.n=sum(d['count'] for d in pieces)
        w.tris=sum(d['triangles'] for d in pieces)
    else:
        rock_shell(w);stalactites(w);overhangs(w)
        tmp.write_text(json.dumps(dict(groups=w.groups),ensure_ascii=False),encoding='utf8')
    outercoast(w);oceantraffic(w)
    w.write(sun=SUN.tolist(),sky=-.031,shadow=[0.,120.,34.,953.],near=[0.,-46.,15.,392.],seaBox=[0.,144.,1001.])
if __name__=='__main__':build('--new' not in sys.argv)

