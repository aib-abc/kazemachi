"""Street furnishing and planted gardens. Extra layers have persistent keys
so this pass can be replaced without moving houses, boats or camera paths."""
from surface import *
from coast import foliage,petalshelf
def new_prop(sc):
    state=World(sc)
    cfg=json.loads((state.root/'world.json').read_text(encoding='utf8'))
    cfg.pop('scene')
    state.groups=[g for g in cfg.pop('groups') if not g['key'].startswith('atelier')]
    state.moorings=cfg.pop('moorings')
    state.n=sum(x['count'] for x in state.groups);state.tris=sum(x['triangles'] for x in state.groups)
    return state,cfg
def add(w,shape,kind='prop'):
    w.save(shape,kind,key='atelier%02d'%sum(a['key'].startswith('atelier') for a in w.groups))
def stair(g,x,y,z0,z1,w):
    n=round((z1-z0)/.182)
    for j in range(n):
        h=(j+1)*(z1-z0)/n
        cy=y-.332*(n-j-.5)
        g.box([x,cy,z0+h*.5],[w,.346,h+.004],STONE,.927+.061*cos(j*12.73),uvscale=4.718)
        g.box([x,cy-.141,z0+h-.015],[w+.082,.14,.064],STUCCO,1.16,uvscale=3.71)
        for b in [-1.,1.]:
            g.box([x+b*(w*.5+.26),cy,z0+h*.5+.29],[.47,.344,h+.871],STONE,.94,uvscale=2.91)
            g.box([x+b*(w*.5+.26),cy,z0+h+.748],[.531,.375,.163],STUCCO,.98,uvscale=1.471)
    for s in [-1.,1.]:
        a=V([x+s*(w*.5+.26),y-.332*n,z0+.16])
        for b in [a,a+NORTH*.332*n+UP*(z1-z0)]:
            g.box(b+UP*.462,[.663,.652,1.36],STONE,.937,uvscale=1.771)
            g.box(b+UP*1.096,[.764,.751,.21],STUCCO,1.,uvscale=1.21)
            g.ellipse(b+UP*1.432,[.237]*3,STUCCO,1.,9)
def basin(g,x,y,z):
    center=V([x,y,z])
    def lathe(xz,m=STONE,col=1.,nn=76):
        s=coords(nn+1,len(xz))
        r,h=V(xz).T
        a=s[...,0]*TAU
        xyz=np.stack([r[:,None]*np.cos(a),r[:,None]*np.sin(a),np.broadcast_to(h[:,None],a.shape)],-1)
        g.patch(xyz+center,m,col,s*V([6.,1.]))
    lathe([(2.759,.0),(2.74,.158),(2.534,.211),(2.417,.41),(2.406,.517),(2.369,.76),(2.541,.881),(2.513,.979),(2.133,.979),(2.113,.139)],STONE,1.167)
    lathe([(.001,.811),(2.21,.811)],SPRAY,'49c5cc')
    lathe([(.87,.29),(.836,.881),(.63,1.16),(.51,1.36),(.473,1.878),(.933,2.091),(1.272,2.31),(1.284,2.412),(1.1,2.508),(.117,2.355)],STUCCO,1.082)
    lathe([(.005,2.436),(1.191,2.436)],SPRAY,'9ee7df')
    lathe([(.269,2.41),(.249,2.51),(.183,2.72),(.133,3.192),(.183,3.361),(.112,3.393)],GOLD,'b69558')
    g.ellipse(center+UP*3.693,[.287,.287,.401],GOLD,'d7af5d',14)
    for j in range(8):
        p=j*pi*.25
        d=V([cos(p),sin(p),0.]);b=np.cross(d,UP)
        g.ellipse(center+UP*1.571+d*.514,[.174,.174,.261],GOLD,'94a68c',7)
        a=np.linspace(0.,1.,21)
        stream=center+(.62+a[:,None]*1.128)*d+UP*(1.593+.721*a-1.55*a*a)[:,None]
        g.tube(stream,np.linspace(.063,.017,len(a)),SPRAY,'c7ebef',6,up=b)
        stream=center+(1.223+a[:,None]*.451)*d+UP*(2.417+.136*a-1.814*a*a)[:,None]
        g.tube(stream,np.linspace(.071,.034,len(a)),SPRAY,'baeaf4',6,up=b)
        # Radial terracotta inlay in front of the stone basin.
        span=center+d*3.66+UP*.014
        g.box(span,[.916,.108,.033],TILES,.95,p,uvscale=.96)
        for r in [2.93,4.331]:
            q=np.linspace(p,p+pi*.25,15)
            g.tube(center+np.stack([r*np.cos(q),r*np.sin(q),q*0+.018],1),.038,SLATE,.98,5)
def stall(g,org,angle,cloth,seed,rng):
    g.local(org,angle)
    # Tyed scalloped canvas above oak counter and three bins of produce.
    g.box([0.,0.,.911],[3.756,1.57,.183],WOOD,1.,uvscale=3.74)
    for x in [-1.74,1.74]:
        for y in [-.797,.797]:
            g.box([x,y,1.323],[.129,.131,2.69],WOOD,.811,uvscale=1.417)
            g.box([x,y,2.691],[.163,.167,.078],GOLD,'99754b')
    g.box([0.,0.,2.978],[3.853,.139,.129],WOOD,.928,uvscale=1.5)
    for j in range(11):
        st=coords(4,13)
        u,v=st[...,0],st[...,1]
        x=-2.01+(u+j)*(4.02/11.)
        y=2.61*(v-.5)
        z=3.122-.55*np.abs(y)-.077*np.sin(pi*u)*np.abs(y)-.061*abs(y)**3.2
        c=cloth if j%2==0 else 'fff2cf'
        g.patch(np.stack([x,y,z],2),CLOTH,c)
    for x in [-1.217,0.,1.217]:
        for sy in [-1.,1.]:g.box([x,.68*sy,1.146],[1.13,.071,.294],WOOD,1.194,uvscale=1.241)
        for sx in [-1.,1.]:g.box([x+.538*sx,.0,1.146],[.061,1.423,.291],WOOD,.94,uvscale=1.4)
        base=rgb(str(rng.choice(['ff8d36','c7432b','729446','eeb94f','9661a1','fc5b22'])))
        for k in range(28):
            px=(k%5-2)*.17+rng.uniform(-.049,.049)
            py=(k//5-2.5)*.209+rng.uniform(-.086,.086)
            g.ellipse([x+px,py,1.267+rng.uniform(-.091,.033)],[.103,.107,.117],SOLID,base*rng.uniform(.826,1.139),N=4)
    g.local()
def market(w):
    g=Shape('山顶广场 · 叠泉、市集、联系梯道')
    b=Shape('山顶广场 · 盆花和小径')
    rng=np.random.default_rng(45279)
    stair(g,-.66,241.154,26.547,29.629,6.36)
    stair(g,.03,253.247,29.629,31.498,5.38)
    stair(g,.419,265.784,31.498,33.727,4.169)
    stair(g,.87,278.559,33.727,35.916,3.719)
    basin(g,-.34,246.37,29.636)
    for i,side in enumerate([-1.,1.]):
        for j,(y,z) in enumerate([(237.73,26.544),(244.43,29.629),(249.51,29.629),(255.8,31.494)]):
            x=7.16*side-.491
            if i==0 and j==3:continue
            rot=pi*.5*side+rng.uniform(-.063,.061)
            cloth=['b44a31','b8863e','426e7a','c95b41','8e4633','558168','a06823','c77754'][i*4+j]
            stall(g,[x,y,z],rot,cloth,33+j,rng)
            q=V([x-1.47*side,y-1.898,z+.437])
            g.tube([q+UP*k for k in [-.438,-.291,.217,.281,.339]],[.237,.301,.387,.328,.347],TILES,.871,13,up=EAST)
            petalshelf(b,q+UP*.211,1.641,rng,[PINK,OLIVE,LILAC,OLIVE][j],6)
    add(w,g);add(w,b,'plant')
def update(sc):
    w,cfg=new_prop(sc)
    if sc==1:market(w)
    if sc<5:
        from marina import kit
        add(w,kit(w))
    w.write(**cfg)
if __name__=='__main__':
    for i in sys.argv[1:]:update(int(i))
