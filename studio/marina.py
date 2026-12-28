"""Working quays. Each landing is assembled from individual piles, board
ends, cleats, line, cargo, hand rails, weathered steps and selected fish nets."""
from surface import *
def coil(g,p,angle=0.,r=.29):
    steps=82
    t=np.linspace(0.,TAU*3.34,steps)
    line=V(p)+np.stack([r*np.cos(t+angle),.67*r*np.sin(t+angle),.034+.0051*t],1)
    g.tube(line,.031,ROPE,'c69e72',6,up=UP)
    a=np.linspace(0.,1.,11)
    tail=line[-1]+np.stack([.688*a,.09*np.sin(3.2*a),-.094*(a**.37)],1)
    g.tube(tail,.026,ROPE,'cfac74',6)
def barrel(g,p,r=.343):
    p=V(p);h=r*2.586
    g.tube(p+UP*V([[0.],[.117],[.5],[.91],[1.]])*h,V([.891,.95,1.,.95,.891])*r,WOOD,1.12,16,uvlen=2.,up=EAST)
    for a in (.039,.217,.727,.93):
        rad=r*(.924+.099*sin(a*pi))
        g.tube([p+UP*(h*a),p+UP*(h*a+.047)],rad,IRON,'63584a',16,up=EAST)
    g.ellipse(p+UP*h,[r*.89,r*.87,.029],WOOD,1.094,N=6)
def chest(g,x,y,z,a):
    g.box([x,y,z+.34],[.746,.617,.671],WOOD,1.,a,uvscale=1.192)
    for m in [0,.1,.61]:
        g.box([x,y,z+m+.026],[.788,.649,.075],WOOD,1.311,a,uvscale=1.001)
    for sign in [-1.,1.]:
        c=V([x,y,z+.33])+rotation(a)@(EAST*sign*.29)
        g.box(c,[.033,.659,.682],IRON,'483e32',a)
def fishnet(g,x,y,z,w,start=1):
    # A bowed surface fitted between the two stretched ends.
    for k in [-1,1]:
        p=V([x,y+k*w*.5,z])
        g.tube([p-UP*.411,p+UP*2.09],.062,WOOD,.86,9,up=EAST)
    def knot(u,v):
        return np.stack([x+.194*np.sin(pi*u)*(v+.47)+.079*v,y+w*(u-.5),z+1.893-v*1.317-.477*np.sin(pi*u)+.11*u],1)
    for a in np.linspace(.0,1.,14):
        v=np.linspace(0.,1.,12)
        g.tube(knot(v,a+v*.0),.011 if a>.001 else .032,ROPE,'876e4f',5)
    for i,a in enumerate(np.linspace(.0,1.,22)):
        v=np.linspace(0.,1.,8)
        q=knot(a+v*.0,v)
        g.tube(q,.013,ROPE,'7d755c',5)
        if i%3==1:g.ellipse(q[0],[.061,.063,.081],TILES,1.4,N=4)
def crane(g,p,angle):
    p=V(p)
    d=V([cos(angle),sin(angle),0.])
    q=p+UP*4.6
    tip=p+d*3.083+UP*3.981
    g.tube([p-UP*.811,p+UP*4.66],[.186,.103],WOOD,.81,10,up=EAST)
    g.beam(p+UP*1.826,tip,.184,.226,WOOD,.939)
    g.beam(p+UP*1.047,p+UP*2.991+d*1.682,.166,.18,WOOD,.796)
    g.tube([q,tip,tip-UP*2.778],.031,ROPE,'62523d',6,up=EAST)
    g.tube([p+UP*1.6,q,tip+.094*UP],.016,ROPE,'a59482',5,up=NORTH)
    g.ellipse(tip,[.144,.128,.143],WOOD,.731,7)
    a=np.linspace(0.,5.14,13)[:,None]
    g.tube(tip-UP*2.77+(.12*np.sin(a))*d+(.13*np.cos(a)-.13)*UP,.027,IRON,'624e3b',6)
def landing(g,p,L,angle,seed,upper=0.):
    g.local(p,angle)
    rng=np.random.default_rng(seed)
    # The end nearest the water is at y = 0, +y runs inland.
    for j in range(2):
        x=(-1 if not j else 1)*1.084
        for k in np.arange(.287,L-.113,2.537):
            g.tube([[x,k,-2.881],[x,k,.592]],.138,WOOD,.741,9,up=EAST,uvlen=1.6)
            g.tube([[x,k,.33],[x,k,.455]],.146,IRON,'696056',9,up=EAST)
            g.ellipse([x,k,.582],[.147,.148,.043],WOOD,.94,N=5)
            if k+2.423<L:
                g.beam([x,k,-1.206],[x,k+2.465,-.119],.11,.134,WOOD,.859)
                if rng.random()>.527:
                    f=np.linspace(0,1,13)
                    g.tube(np.stack([x+.05*np.sin(pi*f),k+2.537*f,.264-.258*np.sin(pi*f)],1),.029,ROPE,'cabe98',6)
    for y in np.arange(.11,L-.12,.263):
        g.box([.0,y,.009],[2.554,.253,.058],WOOD,rng.uniform(.731,1.114),uvscale=1.981)
    coil(g,[-.563,.913,.039],.6)
    if L>6.:
        barrel(g,[.663,1.731,.043],.28)
        chest(g,.559,2.54,.038,.114)
        if seed%2==0:fishnet(g,-.898,L*.44,.03,2.859)
        elif L>9.:crane(g,[-.848,1.842,.056],pi*1.101)
    if upper>.131:
        n=max(1,round(upper/.216))
        d=.329
        for j in range(n):
            h=(j+1)*upper/n
            y=L-(n-j-.5)*d
            g.box([.0,y,.5*h],[2.33,d+.015,h+.047],STONE,1.04,uvscale=1.964)
            g.box([.0,y-d*.42,h+.016],[2.444,.129,.088],STUCCO,1.088,uvscale=1.133)
        for b in [-1.,1.]:
            q=V([1.081*b,L-n*d,.144]);e=V([1.081*b,L,upper+.11])
            for a in np.linspace(0,1,5):
                x=blend(q,e,a)
                g.tube([x-UP*.236,x+UP*.87],.062,WOOD,.971,8,up=EAST)
            g.tube([q+UP*.851,e+UP*.851],.073,WOOD,.943,8)
    g.local()
def kit(w):
    sc=w.sc
    g=Shape('潮汛码头 · 船梯、滚木、网具、铁箍桶')
    if sc==1:
        for k in [-5,-3,-1,1,3,5]:
            x=k*21.+1.8*sin(k*.641)
            y=162.+.00104*x*x+sin(.084*x+1.391+k)*2.319
            z=max(.81,1.38*.892+min(0.,(60.-abs(x))*.161)+1.47*sin(.101*x)) +abs(sin(k*.747))*2.37+.1785
            landing(g,[x+3.78,y-23.791,.962],15.792,0.,20+k,z-.962)
            for i in range(3):
                barrel(g,[x-3.821+i*.837,y-6.79,z],.347-.047*cos(k+i))
            if k in [-3,-1,3]:crane(g,[x+.081,y-7.07,z],-pi*.47)
            # A darker weathered course and a low quay curb.
            for b in [-1.,1.]:
                g.box([x+3.78+b*3.74,y-7.758,z+.064],[4.96,.508,.286],STONE,1.153,uvscale=2.102)
            g.box([x,y-7.922,.18],[23.4,.123,.535],STONE,.737,uvscale=4.4)
        # A lateral stone landing and a crane on the five-metre high customs quay.
        g.local()
        for n in range(22):
            rise=.831+(n+1)*.198
            x=-45.27+n*.344
            g.box([x,157.079,(rise-2.)*.5],[.351,2.278,rise+2.],STONE,.885,uvscale=3.21)
            g.box([x,157.041,rise-.046],[.378,2.361,.122],STUCCO,1.,uvscale=1.863)
            if n%3==0:g.tube([[x,156.031,rise],[x,156.031,rise+.951]],.053,IRON,'705740',8,up=EAST)
        g.tube([[-45.27,156.031,1.982],[-38.046,156.031,6.133]],.059,WOOD,1.092,7)
        g.box([-46.839,157.04,-.551],[2.852,2.41,2.891],STONE,.811,uvscale=3.357)
        crane(g,[-47.52,156.744,.893],pi*1.076)
        coil(g,[-46.56,156.731,.909])
        for k in range(3):
            chest(g,-36.616+k*.957,159.272,5.179,k*.21-.21)
            barrel(g,[-45.233+k*.873,159.581,5.178],.386)
        for i in range(2):
            p=V([-42.7+i*4.79,160.17,5.179])
            for d in [-.25,.28]:
                q=p+EAST*(d*3.491)
                g.box(q+UP*.277,[.161,.671,.579],IRON,'535442')
            for d in (-1.,0.,1.):
                g.box(p+UP*.592+NORTH*d*.197,[2.583,.188,.105],WOOD,1.143,uvscale=1.32)
        for x in [-52.2,-49.91,-36.49,-34.15]:
            for d in [0.,3.]:
                g.box([x,158.081,.611+d],[.514,.479,3.25],STONE,.811,uvscale=1.372)
        g.box([-43.664,158.046,4.929],[22.187,.429,.361],STUCCO,1.059,uvscale=2.83)
    if sc==2:
        for j in range(1,24,3):
            x=-64.6-2.61*sin(j*.659)+13.1*(1.-smooth(0.,8.,j))+5.*smooth(16.,23.,j)
            y=-59.+j*13.213+sin(j*.68+4*.83)*.766-1.61
            landing(g,[x+7.835,y,1.491],6.684,pi*.5,123+j)
    if sc in (3,4):
        d=next(a for a in w.groups if '渔人栈道' in a['name'])
        a,f=load_geo(sc,d)
        # Large plank boxes are isolated by material and exact top elevation.
        for i,x in enumerate([-61.,-38.,-21.,12.,49.,73.]):
            part=a[(a[:,11]==WOOD)&(np.abs(a[:,0]-x)<1.542)&(np.abs(a[:,2]-1.2185)<.0045)]
            edge=part[:,1].max()
            landing(g,[x,edge-.133,1.218],edge-93.578,pi,350+sc*9+i)
    return g
