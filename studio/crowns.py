"""Hand-laid tiled lookout roofs and the bell tower's stone compass terrace.
Non-destructive supplemental mesh. The masonry arcades and flight apertures remain
unchanged. Each round tile cap and every joint under the eaves is actual geometry.
"""
from surface import *
from lanes import grade
def sites(i):
    return {
      1:[(0.,223.,26.74,36.4,0.,'rose',877)],
      2:[(-58.72+10.52*4+1.2*cos(.77),-62.1+10.73+.83*sin(4),
        1.49+3.71*3-1.831*4+.12,27.8,.154,'lantern',267)],
      3:[(-41.,-67.,grade(-67.,3)-2.,39.31,.052,'hip',35),
         (66.,29.,grade(29.,3)-2.,29.51,-.118,'rose',37)],
      4:[(-35.,17.34,grade(17.34,4)-2.,39.16,.071,'rose',85),
         (73.,-51.2,grade(-51.2,4)-2.,31.65,-.58,'hip',91)]}.get(i,[])
def rose(g,rng):
    # Pale cut stone, inlaid twin wind roses, four channels and a narrow coping.
    g.box([0,0,.051],[11.416,11.416,.133],STONE,.763,uvscale=1.537)
    for h in range(14):
        for k in range(14):
            x=(h-6.5)*.785;y=(k-6.5)*.785
            g.box([x,y,.112],[.774,.776,.093+rng.uniform(-.006,.006)],STUCCO,rng.uniform(.798,1.139),uvscale=2.117)
    for side in range(4):
        a=side*pi/2.;F=rotation(a)@(-NORTH);T=rotation(a)@EAST
        for j in range(16):
            if j in [7,8]:continue
            g.box(F*5.638+T*((j-7.5)*.721)+UP*.226,[.719,.5,.374],STONE,rng.uniform(.921,1.25),a,uvscale=1.43)
            g.box(F*5.638+T*((j-7.5)*.721)+UP*.442,[.714,.586,.107],STUCCO,1.096,a)
        for j in [-1,1]:
            p=F*5.68+T*j*4.62
            g.box(p+UP*.5,[.738,.674,.395],STONE,1.193,a,uvscale=2.19)
            g.box(p+UP*.707,[.798,.706,.121],STUCCO,1.019,a)
        g.box(F*5.694+UP*.071,[1.386,.923,.116],IRON,'806248',a)
        g.tube([F*5.642+UP*.11,F*6.24+UP*.069,F*6.419-UP*.054],[.184,.15,.107],IRON,'827157',11,up=EAST if side%2==0 else NORTH)
    for rr,ww,m,cc in [(4.109,.113,IRON,'647970'),(3.961,.064,GOLD,'c29a56'),(3.643,.161,IRON,'69776a'),(1.13,.094,GOLD,'b28042')]:
        for i in range(80):
            a=TAU*i/80;b=TAU*(i+1)/80
            p=V([cos(a),sin(a),0]);q=V([cos(b),sin(b),0])
            u=UP*.177
            g.face([p*rr+u,q*rr+u,q*(rr-ww)+u,p*(rr-ww)+u],m,rgb(cc)*rng.uniform(.874,1.192))
    for j in range(16):
        f=rotation(j*pi/8.)@EAST;t=unit(np.cross(UP,f))
        size=3.473 if j%4==0 else (2.867 if j%2==0 else 2.104)
        for sgn in [-1,1]:
            g.face([UP*.182,f*size+UP*.182,f*1.363+sgn*t*.269+UP*.183],IRON if sgn==1 else GOLD,'436568' if sgn==1 else 'd39958')
        g.tube([f*3.682+UP*.174,f*3.847+UP*.174],[.035,.035],GOLD,'d9aa68',6,up=UP)
    g.ellipse(UP*.227,[.492,.492,.123],GOLD,'c0904d',N=8)
def canopy(g,rng,featured):
    # A shallow hipped Mediterranean roof with rounded pans staggering down
    # all four slopes, fired-clay seams, carved brackets, an aged copper lip.
    eaves=6.313
    rise=2.081 if featured else 1.887
    e=.346
    g.box(UP*.046,[11.916,11.916,.183],STONE,1.14,uvscale=3.3)
    g.box(UP*.174,[12.435,12.435,.132],WOOD,.671,uvscale=2.917)
    g.box(UP*.28,[12.513,12.513,.106],TILES,.732,uvscale=2.78)
    base=V([1.01,.973,.887]) if featured else V([.886,.946,.928])
    color=V([.82,.349,.181])
    for side in range(4):
        a=side*pi/2;rot=rotation(a);F=rot@(-NORTH);T=rot@EAST
        def point(x,y,dz=.0):
            return T*x+F*y+UP*(e+rise*(1.-y/eaves)+dz)
        g.face([point(-eaves,eaves),point(eaves,eaves),point(0,0)],TILES,base*.818,V([[0.,2.],[3.,2.],[1.5,0.]]))
        # Small relief brackets and corbels, not stencilled on a smooth wall.
        for u in np.linspace(-5.639,5.639,23):
            g.box(F*5.928+T*u-UP*.233,[.233,.265,.191],STUCCO,rng.uniform(.891,1.09),a)
            g.beam(F*5.923+T*u-UP*.231,F*6.211+T*u+UP*.185,.119,.189,WOOD,.873)
        # Copper gutter, scuppers, circular pins and hooks at intervals.
        g.tube([T*(-6.224)+F*6.279+UP*.219,T*6.224+F*6.279+UP*.219],[.096,.096],IRON,'73604a',10,up=UP)
        for x in np.linspace(-5.88,5.88,12):
            g.tube([T*x+F*6.215+UP*.126,T*x+F*6.29+UP*.113,T*x+F*6.381+UP*.182,T*x+F*6.382+UP*.25],.019,GOLD,'a88a61',6,up=T)
        # Each channel terminates on its own rake line, avoiding paper-thin edges.
        n=45
        pitch=2*eaves/n; r=.113
        count=16 if featured else 11
        dy=eaves/count
        for col in range(n):
            center=(col+.5)*pitch-eaves
            low=abs(center)
            tint0=base*rng.uniform(.837,1.062)
            for row in range(max(0,int(low/dy)),count):
                inner=max(low,row*dy)-.007;outer=(row+1.)*dy+.031
                if outer-inner<.029:continue
                ang=np.linspace(0.,pi,7 if featured else 5)
                t=np.array([0.,.823,.985,1.])[:,None]
                radius=r*(.892+.118*t)
                x=center+radius*np.cos(ang)
                d=inner+(outer-inner)*t
                # Cap covers the seam beneath it; the last row droops with age.
                z=radius*np.sin(ang)*.827+.012+.032*np.minimum(1.,t*1.483)
                z[-1]-=.024
                z+=.006*np.sin(.83*col+row)
                pos=x[...,None]*T+d[...,None]*F+(e+rise*(1.-d/eaves)+z)[...,None]*UP
                st=np.stack([1.5+1.5*x/eaves,np.broadcast_to(d,x.shape)/eaves*2.],-1)
                pigment=tint0*rng.uniform(.921,1.161)
                g.patch(pos,TILES,pigment,st)
                if row==count-1:
                    c=point(center,eaves+.021,.027)
                    g.tube([c-F*.015,c+F*.012],[r*.816,r*.816],IRON,'74412b',9,up=UP,squash=.73)
        # Hip roll, each segment sitting proud of the course beneath.
        direction=unit(point(0.,0.)-point(eaves,eaves))
        steps=22
        for j in range(steps):
            d0=eaves*(j/steps);d1=eaves*((j+1)/steps)
            p0=point(d0,d0,.091);p1=point(d1,d1,.116)
            g.tube([p0+direction*.02,p1+direction*.021,p1-direction*.028],[.163,.212,.198],TILES,base*rng.uniform(.821,1.134),12,up=UP,squash=.859,uvlen=.391)
        hip=point(eaves,eaves,.131)
        g.ellipse(hip,[.167,.178,.182],TILES,1.04,N=6)
        for j in [-1,1]:
            feet=T*j*4.22+F*5.614
            g.box(feet-UP*2.24,[.27,.177,1.03],STONE,1.114,a,uvscale=2.)
            g.box(feet-UP*1.72,[.49,.249,.173],STUCCO,1.05,a)
            g.box(feet-UP*2.75,[.408,.213,.174],STUCCO,.934,a)
            p=feet+F*.12-UP*2.19
            g.tube([p,p+F*.081],[.126,.126],GOLD,'a98e54',13,up=UP)
    # The finial is a nautical wind vane with a gilded sun and a forked tail.
    top=UP*(e+rise)
    g.tube([top+UP*x for x in [-.06,.13,.229,.263,.48,.532,.77,.81]],[.431,.402,.327,.356,.172,.171,.151,.141],GOLD,'c28b4d',21,up=EAST)
    g.ellipse(top+UP*.81,[.194,.194,.237],GOLD,'e5aa5e',N=9)
    if featured:
        t=V([.773,-.636,0.]);d=unit(np.cross(UP,t))
        g.tube([top+UP*.898,top+UP*2.064],[.042,.029],IRON,'605244',11,up=EAST)
        main=top+UP*1.523
        g.tube([main-t*1.014,main+t*1.128],.039,GOLD,'be8d4d',10,up=UP)
        g.face([main+t*.823+UP*.218,main+t*1.368,main+t*.817-UP*.206],GOLD,'f4c679')
        for s in [-1.,1.]:
            g.face([main-t*1.067,main-t*1.244+UP*.298*s,main-t*.609+UP*.206*s,main-t*.383],IRON,'69958c')
        for r in [.265,.318]:
            theta=np.linspace(0.,TAU,31)[:,None]
            p=main+r*(t*np.cos(theta)+UP*np.sin(theta))
            g.tube(p,.029,GOLD,'daa851',7,up=d)
        g.ellipse(main,[.119,.119,.12],GOLD,'f9cf7e',N=8)
        g.ellipse(top+UP*2.084,[.087,.087,.111],GOLD,'dbb15a',N=6)
def belvedere(g,rng,featured):
    # The tiled bell room below the cornice. Recessed panels and a trap door
    # give the keeper a way in from the storeys below.
    iron='403831'; dark='253338'; brass='c69757'
    floor=UP*(-12.298)
    for i in range(12):
        for j in range(12):
            if (i<3 or i>8) and (j<3 or j>8): continue
            p=floor+(.887*(i-5.5))*EAST+(.887*(j-5.5))*NORTH
            k=rng.uniform(.891,1.032)
            g.box(p+UP*.019,[.879,.878,.083],STONE if min(i,j,11-i,11-j)==1 else STUCCO,
                  (k*.786 if min(i,j,11-i,11-j)==1 else k*1.14),uvscale=2.218)
    if featured:
        p=floor+NORTH*2.701+EAST*.223
        g.box(p+UP*.093,[1.631,1.974,.093],IRON,dark)
        for j in range(9):
            g.box(p+UP*.127+EAST*((j-4)*.167),[.159,1.822,.056],WOOD,rng.uniform(.816,1.21))
        for s in [-1.,1.]:
            g.box(p+NORTH*s*.623-EAST*.407+UP*.177,[.769,.106,.046],IRON,iron)
            for x in [-.68,-.48,-.201]:
                g.ellipse(p+NORTH*s*.623+EAST*x+UP*.204,[.028]*3,GOLD,brass,N=4)
        g.ellipse(p+EAST*.557+UP*.173,[.098,.084,.037],GOLD,brass,N=7)
        ring=np.linspace(0.,TAU,25)[:,None]
        g.tube(p+EAST*.557+UP*.244+.113*(np.cos(ring)*NORTH+np.sin(ring)*UP),.021,IRON,iron,6,up=EAST)
    for side in range(4):
        rot=rotation(side*pi/2.)
        F=rot@(-NORTH);T=rot@EAST
        p=F*5.157+floor+UP*.054
        g.box(p+UP*.067,[5.938,.391,.134],STONE,1.079,rot,uvscale=1.86)
        for z,r,m,c in [(1.147,.082,WOOD,1.086),(1.052,.036,IRON,dark),(.312,.037,IRON,iron)]:
            g.tube([p+UP*z-T*2.98,p+UP*z+T*2.98],r,m,c,10,up=UP,uvlen=1.117)
        for j in range(25):
            u=(j-12)*.232
            b=p+T*u
            if j%6==0:
                g.box(b+UP*.617,[.106,.106,1.026],IRON,iron,rot)
                for z in [.167,1.024]:
                    g.box(b+UP*z,[.181,.181,.087],GOLD,brass,rot)
                g.ellipse(b+UP*1.242,[.098,.098,.127],GOLD,'dba562',N=5)
            else:
                g.tube([b+UP*.119,b+UP*1.082],.024,IRON,dark,6,up=T)
                if j%2==1:
                    g.tube([b+UP*.579,b+UP*.684,b+UP*.817],[.027,.075,.027],GOLD,brass,6,up=T)
        for j in range(12):
            mid=p+T*((j-5.5)*.464)+UP*.676
            outline=mid+V([UP*.371,T*.174,-UP*.371,-T*.174,UP*.371])
            g.tube(outline,.021,IRON,iron,6,up=F)
        # Octagonal oil lanterns on curved wall irons under each arch.
        for s in [-1.,1.]:
            b=floor+T*(4.195*s)+F*5.487+UP*4.164
            g.box(b,[.232,.143,1.041],IRON,dark,rot)
            for z in [-.414,.414]:
                g.tube([b+UP*z+F*.056,b+UP*z+F*.145],.042,GOLD,brass,7)
            arm=spline([b-UP*.196,b+F*.269+UP*.19,b+F*.604+UP*.291,b+F*.811+UP*.18,b+F*.811-UP*.04],12)
            g.tube(arm,.052,IRON,iron,7,up=T)
            k=b+F*.811-UP*.536
            g.tube([k+UP*z for z in [.486,.389,.314,.259]],[.042,.087,.314,.291],IRON,'5e5039',8,up=T)
            g.tube([k+UP*.262,k-UP*.245],[.237,.194],LAMP,'f6b363',8,up=T)
            g.tube([k+UP*z for z in [-.236,-.291,-.341,-.481]],[.216,.233,.115,.024],GOLD,'a6753c',8,up=T)
            for z in np.arange(0.,TAU,pi/4.):
                d=T*cos(z)+F*sin(z)
                g.tube([k+UP*.274+d*.246,k-UP*.262+d*.198],.021,IRON,dark,5,up=T)
            for z,r in [(.233,.252),(-.238,.212)]:
                ring=np.linspace(0,TAU,9)[:,None]
                g.tube(k+UP*z+r*(np.cos(ring)*T+np.sin(ring)*F),.024,GOLD,brass,5,up=UP)
    # Decorated rim and the rope over its own sheave below the timber.
    u=V([-3.18,0.,-6.613])
    th=np.linspace(0.,TAU,52)[:,None]
    radial=np.cos(th)*EAST+np.sin(th)*NORTH
    for z,r in [(.091,1.226),(.194,1.229),(.473,.952),(1.49,.701),(1.568,.689),(2.078,.604)]:
        g.tube(u+r*radial+UP*z,.026,GOLD,'e8c677',7,up=UP)
    for j in [-1.,1.]:
        g.box(u+NORTH*j*1.951+UP*2.758,[.716,.187,.581],IRON,iron)
        g.beam(u+NORTH*j*1.51+UP*2.828,u+NORTH*j*2.974+UP*4.641,.206,.217,WOOD,1.147)
    base=u+EAST*.911+NORTH*1.295+UP*2.558
    g.tube([base+NORTH*x for x in [-.14,.14]],.314,WOOD,.932,11,up=UP)
    g.tube([base-EAST*1.028,base+EAST*.12],.067,IRON,iron,8,up=NORTH)
    rope=spline([u+EAST*.727+NORTH*1.299+UP*1.713,base-EAST*.36,base-EAST*.215+UP*.272,base+UP*.329,base+EAST*.275+UP*.209,base+EAST*.347,base+EAST*.372-UP*1.24,base+EAST*.529-UP*4.742,base+EAST*.341-UP*6.651],47)
    g.tube(rope,.048,ROPE,'c49963',8,up=NORTH,twist=32.)
    g.ellipse(rope[-1],[.106,.109,.134],ROPE,'97724c',N=5)
def crown(i):
    world=World(i);cfgfile=world.root/'world.json'
    cfg=json.loads(cfgfile.read_text(encoding='utf8'))
    world.groups=[g for g in cfg['groups'] if not g['key'].startswith('crown')]
    for j,(x,y,z,h,yaw,style,seed) in enumerate(sites(i)):
        top=z+h-1.217
        rng=np.random.default_rng(seed*533)
        g=Shape('眺望台 · '+('风玫瑰石铺' if style=='rose' else '陶瓦与铜风标'))
        g.local([x,y,top],yaw)
        if style=='rose':rose(g,rng)
        else:canopy(g,rng,style=='lantern')
        if i!=1:belvedere(g,rng,style=='lantern')
        world.save(g,'tower',key='crown%d'%j)
    cfg['groups']=world.groups
    tmp=cfgfile.with_suffix('.new.json')
    tmp.write_text(json.dumps(cfg,indent=2,ensure_ascii=False),encoding='utf8')
    tmp.replace(cfgfile)
if __name__=='__main__':
    for i in map(int,sys.argv[1:] or range(1,5)):crown(i)
