"""Limestone formations, cliff top scrub, cypresses and tide line boulders."""
from surface import *
def isle(g,center,rx,ry,h,seed,n=88,k=34,m=CHALK,grass=True,rim=.83,rag=.11,hh=1.0,soil=None):
    # An irregular layered surface runs from the foot underwater to the plateau.
    # The coastline and skyline agree across all camera angles.
    cx,cy,*extra=center
    cz=extra[0] if extra else 0.
    uv=coords(n+1,k+1);t=uv[...,1]
    a=uv[...,0]*TAU
    c,s=np.cos(a),np.sin(a)
    r=np.interp(t,[0,.08,.18,.28,.57,.69,.775,.841,.935,1],[1.14,1.087,1.017,.972,.957,.926,rim,rim*.771,rim*.397,.001])
    z=np.interp(t,[0,.08,.18,.28,.57,.69,.775,.841,.935,1],[-.32,-.08,.052,.196,.659,.888,.979,1.,1.063,1.081])
    wave=wobbly(c*1.32,s*1.12,seed,4)
    sharp=wobbly(c*4.+t*.86,s*4.-t*.72,seed+.71,4)
    ridge=wobbly(2.*c+4.41*z,2.*s+.57*z,seed*.54,3)
    rough=.635*wave+.52*sharp+.31*ridge
    r=r*(1.+rag*rough+.017*np.sin(13.*a+z*4.72+seed)*np.cos(z*27.))
    top=(.093*wave+.038*sharp+.03*ridge)*r
    z=z+top*hh*smooth(.0,.8,z)+.019*ridge
    if grass:
        crest=wobbly(c*r*2.771,s*r*2.813,seed+.662,5)
        crown=.064*h*smooth(.711,.947,t)*(1.+crest)
    else:crown=.0
    p=np.stack([cx+c*rx*r,cy+s*ry*r,cz+h*z+crown],-1)
    p[:,-1]=p[:,0]
    p[-1]=p[-1].mean(0)
    shadow=1.-.376*(1.-smooth(.0,.163,z))
    shade=shadow*(.905+.067*np.sin(2.*a+seed*2.3)+.051*sharp+.016*ridge)
    land=[1.,1.,1.] if soil is None else soil
    col=shade[...,None]*V(land)
    g.patch(p,m,col,uv=uv*V([rx*.537,h*.17]),smooth_norm=.37 if n>24 else .18)
    if grass:
        # The lip follows the very same eroded summit.
        j=int(k*.744)
        r0=t[j:].copy()
        rimv=uv[j:].copy();rimv[...,0]=c[j:]*r[j:]*rx/12.;rimv[...,1]=s[j:]*r[j:]*ry/12.
        cap=p[j:].copy()
        cap[...,:2]+=np.stack([c[j:],s[j:]],-1)*.067
        cap[...,2]+=0.129+.019*h
        cap[0]=p[j]+np.stack([c[j],s[j],s[j]*.0],-1)*.082
        cap[0,:,2]-=.23+.021*h
        cap[:,-1]=cap[:,0]
        cap[-1]=cap[-1].mean(0)
        ink=(.82+.123*ridge[j:]+.111*wave[j:])[...,None]
        g.patch(cap,GRASS,ink,rimv,smooth_norm=.44)
    return p
def formation(g,center,rx,ry,h,rng,level=2,m=CHALK,grass=False,count=10,soil=None):
    seed=rng.uniform(1.,100.)
    p=isle(g,center,rx,ry,h,seed,34*level+12,11*level+7,m,grass,rag=.132,soil=soil)
    for i in range(count):
        ix=rng.integers(0,p.shape[1])
        x,y,z=p[int(.22*p.shape[0]),ix]
        s0=rng.uniform(.114,.265)
        height=h*rng.uniform(.184,.792)
        col=rng.uniform(.79,1.19)*V([1.,1.,1.] if soil is None else soil)
        a=unit([x-center[0],y-center[1],0])
        v=V([x,y,0.])-a*rx*.057
        if level==1:
            g.ellipse(v+UP*height*.236,[rx*s0,ry*s0,height*.64],m,col,N=5,noise=.138,seed=i)
        else:
            isle(g,v,rx*s0,ry*s0,height,seed+i*1.45,18+5*level,10+2*level,m,False,.62,rag=.207,soil=col)
        for k in range(0 if level==1 else 2):
            r=rng.uniform(.054,.116)*min(rx,ry)
            pos=v+a*rng.uniform(2.,3.8)*r+rng.uniform(-1.,1.,3)*r
            pos[2]=r*.138
            g.ellipse(pos,[r*1.731,r*1.207,r*rng.uniform(.61,1.89)],m,col,N=5,noise=.251,seed=i+k*.48)
    return p
def foliage(g,root,w,h,m,c=1.,ang=0.,multi=3,fx=None):
    # Crossed botanical cards fixed to the branch. No camera-facing rotation.
    p=V(root)
    x,y,w0,h0={PINK:(2,4,599,571),LILAC:(598,1,654,543),OLIVE:(0,615,837,605),CYPRESS:(897,545,161,708)}[m]
    tc=(quv*V([w0,h0])+V([x,y]))/1254.
    for i in range(multi):
        q=ang+i*pi/multi
        d=V([cos(q),sin(q),0.])*w*.5
        a=V([-sin(q),cos(q),0.])*w*.14
        b=p+UP*h+a*.54
        g.face([p-d-a*.31,p+d-a*.31,b+d,b-d],m,c,tc,fx=[1.,.0,0.,0.] if fx is None else fx)
    if m!=CYPRESS and multi>=3:
        l=p+UP*h*.71
        v1=V([.5*w,0.,.092*w]);v2=V([0.,.43*w,-.083*w])
        g.face([l-v1-v2,l+v1-v2,l+v1+v2,l-v1+v2],m,c,tc)
def tree(g,root,rng,height=7.,kind=0,detail=1):
    p=V(root);h=height;a=rng.uniform(0.,pi)
    detail=1
    if kind==0:
        c=rng.uniform(.76,1.073)
        if detail:
            g.tube([p,p+[.02*h,-.036*h,.25*h],p+UP*.57*h],[.028*h,.021*h,.008*h],WOOD,.78,6,up=EAST)
        foliage(g,p,.239*h,h,CYPRESS,c,a,3 if detail else 2)
    elif kind==1:
        if detail:
            root0=p+UP*h*.38
            g.tube([p,p+UP*h*.2+EAST*h*.049,root0],[.058*h,.039*h,.017*h],WOOD,.71,7)
            for j in range(3):
                v=V([cos(j*2.094+a),sin(j*2.094+a),.7])
                g.tube([root0-UP*h*.031,root0+v*h*.279],[.027*h,.013*h],WOOD,.633,6)
        foliage(g,p+UP*h*.233,1.029*h,.842*h,OLIVE,.785,a,3)
        # Irregular crown and three real forked boughs, even in the outer gardens.
        for j in range(3):
            theta=j*2.094+a
            w=V([cos(theta),sin(theta),0.])
            u=V([-sin(theta),cos(theta),.0])
            mid=root0+w*h*.187+UP*h*.142
            end=mid+w*h*.147+UP*h*(.169+.081*sin(theta*3.17))
            g.tube([mid,end],V([.0214,.0097])*h,WOOD,.713,6)
            g.tube([end-w*.069*h-UP*.019*h,end+u*.131*h+UP*.047*h],V([.015,.007])*h,WOOD,.885,5)
            foliage(g,end-UP*.181*h,h*.442,h*(.427+.079*cos(theta)),OLIVE,.733+.184*cos(theta*2.),theta+.53,3)
    else:foliage(g,p,h*1.043,h,kind,.991,a,3 if detail else 2)
def scrub(g,surface,rng,count=37,purple=False,sc=1.):
    for _ in range(count):
        j=int(rng.uniform(.778,.98)*surface.shape[0])
        k=rng.integers(0,surface.shape[1])
        p=surface[j,k].copy()
        h=rng.uniform(1.75,6.7)*sc
        kind=rng.choice([1,1,1,1,0] if not purple else [1,LILAC,PINK,LILAC,LILAC])
        tree(g,p-[0.,0.,h*.07],rng,h,int(kind),detail=0)
def backdrop(w,seed,intervals=((-45,37),(65,185),(232,275)),dist=711.):
    from hinterland import islands
    islands(w,seed,intervals,dist)
def petalshelf(g,anchor,height,rng,kind=PINK,n=19):
    p=V(anchor)
    # A scrambling woody vine winds up the facade. New shoots curve into the street.
    for i in range(n):
        a=rng.uniform(0.,TAU)
        q=V([cos(a),sin(a),rng.uniform(-.38,.54)])
        f=rng.uniform(.19,1.04)
        end=p+UP*f*height+q*rng.uniform(.2,.411)*height
        mid=p+UP*height*.65*f+q*.107*height
        g.tube([p,mid,end],[.036,.022,.008],WOOD,.713,6,up=EAST)
        r=rng.uniform(.17,.384)*height
        foliage(g,end-UP*r*.491,r*1.18,r,kind,rng.uniform(.721,1.223),rng.uniform(.0,pi),3)
    for i in range(4):
        q=V([rng.uniform(-.25,.25),rng.uniform(-.27,.27),rng.uniform(.0,.71)])
        foliage(g,p+q*height,height*.548,height*.471,OLIVE,.718,rng.uniform(0,pi),2)
