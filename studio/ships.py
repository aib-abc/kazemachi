"""Timber-hulled boats with separate animated courses, spars and canvas."""
from surface import *
from deck import outfitting
def sailcloth(g,a,b,c,bulge,shade=1.,res=14,seed=0.,square=False):
    # a and b at the foot, c at the head of the mast. Volume retained in the rest pose.
    a,b,c=V(a),V(b),V(c)
    uv=coords(res+1,res+1)
    x=uv[...,0,None];y=uv[...,1,None]
    mid=blend(a,b,x)
    p=blend(mid,c+(mid-(a+b)*.5)*(.784 if square else .0),y)
    normal=unit(np.cross(b-a,c-a))
    amp=np.sin(x*pi)*np.sin(.113+y*2.891)*(.81+.19*np.cos(x*9.+seed))
    p+=amp*normal*bulge
    p+=.031*np.sin(15.*x+3.*y)*np.sin(x*pi)*abs(bulge)
    fx=np.zeros((*p.shape[:2],4),'f4')
    fx[...,0]=amp[...,0]
    fx[...,1]=seed
    fx[...,2]=normal[0]
    fx[...,3]=normal[1]
    g.patch(p,SAIL,shade,uv,fx=fx)
    for edge in (p[0],p[:,0],p[:,-1]):
        g.tube(edge,.024,ROPE,'d3ac7f',5)
def craft(g,length,style,seed=0,detail=1):
    s=length/11.
    rng=np.random.default_rng(int(abs(seed)) if seed==int(seed) else int(abs(seed)*3341))
    hull=V(rng.choice([[.46,.343,.253],[.43,.686,.758],[1.161,.898,.71],[.815,.614,.516]]))
    stripe=V(rng.choice([[.12,.322,.384],[.12,.179,.201],[.576,.171,.073]]))
    beam=length*(.172 if style!=2 else .195)
    n=31 if detail else 14
    v=np.linspace(-.978,.999,n)
    def rib(z,w,sg):
        x=v*length*.5*(.948+.072*z)
        y=(1.-v*v)**.79*beam*w*sg*(1.-.099*v)
        h=beam*(.51*z+.143*v**2*abs(z)+.043*v**3)
        if style==2:h+=beam*.27*smooth(-.39,-.91,v)*max(0.,z)
        return np.stack([x,y,h],1)
    for sg in [-1.,1.]:
        rows=[(-.814,.21),(-.5,.583),(-.071,.786),(.333,.93),(.413,.953),(.80,1.),(.87,1.017),(.982,1.),(1.063,.978)]
        for j,(h,w) in enumerate(rows[1:]):
            a=rib(*rows[j],sg);b=rib(h,w,sg)
            c=hull if j!=4 else stripe
            if j==5:c=V([1.828,1.76,1.933])
            g.patch(np.stack([a,b]),WOOD,c,coords(n,2)*V([2.,.372 if j!=4 else .68]))
        g.tube(rib(1.066,1.028,sg),.057*s,WOOD,1.187,6)
        if detail:
            g.tube(rib(.231,.937,sg),.049*s,ROPE,'c9aa74',6)
            for x0 in np.linspace(-.733,.771,7):
                p=rib(.595,.99,sg)[int((x0+1)*.5*(n-1))]
                g.ellipse(p,[.142*s,.049*s,.137*s],IRON,'1f2523',N=4)
    g.patch(np.stack([rib(.951,.983,sg) for sg in [-1.,1.]]),WOOD,1.15,coords(n,2)*V([3.,1.]))
    for e in [0,-1]:
        g.face(np.stack([rib(z,w,q)[e] for z,w,q in [(-.531,.56,-1),(-.531,.56,1),(1.,1.,1),(1.,1.,-1)]]),WOOD,.641)
    def beam0(a,b,r,mat=WOOD,cc=.74):
        g.tube([V(a)*s,V(b)*s],r*s,mat,cc,7 if detail else 5)
    def line(a,b,r=.012):
        beam0(a,b,r,ROPE,'6d5037')
    if style==0:
        for x in [-2.64,-1.,1.23,2.7]:g.box([x*s,0.,s*1.112],[.36*s,(3.31-.193*x*x)*s,.116*s],WOOD,1.13)
        for sg in [-1,1]:
            beam0([-2.,sg*.9,1.09],[1.7,sg*3.565,.12],.05)
        return
    beam0([3.41,0.,1.22],[6.97,0.,1.73],.103)
    g.box([-2.22*s,0.,1.244*s],[2.122*s,1.926*s,.793*s],WOOD,hull*.856)
    g.box([-2.22*s,0.,1.697*s],[2.272*s,2.051*s,.17*s],WOOD,1.27)
    specs=[(.39,14.)] if style!=2 else [(-3.23,6.27),(-.48,9.051),(2.61,7.4)]
    for it,(x,h) in enumerate(specs):
        top=V([x-.18,0.,h])
        g.tube(V([[x,0.,.77],[x-.097,0.,h*.81],top])*s,V([.099,.071,.038])*s,WOOD,.929,10,up=EAST)
        for sy in [-1,1]:
            line([x-.862,sy*1.342,1.139],top)
            if detail:line([x+.434,sy*1.322,1.181],[x,0.,h*.68])
        if it==0:line([-5.18,0.,1.423],top)
        if it==len(specs)-1:line([6.971,0.,1.729],top)
        if style==2:
            for h0,ww in [(.936,1.446),(.693,2.051),(.44,2.391)]:
                beam0([x-.081,-ww,h*h0],[x-.081,ww,h*h0],.043)
                if detail:
                    line([x,-ww,h*h0],[x,0.,h*h0+.637]);line([x,ww,h*h0],[x,0.,h*h0+.637])
                if (it==1 and h0>.59) or (it==2 and h0>.59) or (it==0 and h0>.84):
                    sailcloth(g,V([x,-ww*.91,h*(h0-.228)])*s,V([x,ww*.91,h*(h0-.228)])*s,V([x-.1,0.,h*h0])*s,.41*s,.94,12,seed+it,True)
                elif h0<=.48 and it!=0:
                    g.tube(V([[x-.06,-ww*.838,h*h0-.075],[x+.004,-.38,h*h0-.112],[x-.026,ww*.841,h*h0-.002]])*s,.096*s,SAIL,.879,7,up=UP)
            if it==2:
                sailcloth(g,V([3.05,.03,2.]) *s,V([6.21,.16,1.813])*s,V([2.77,.0,6.532])*s,.49*s,.966,13,seed+.17)
        else:
            beam0([-4.819,.867,1.985],[.388,.0,1.802],.071)
            line([-4.819,.867,1.985],[.308,0.,h-.083])
            if style==1:
                sailcloth(g,V([.231,.079,1.93])*s,V([-4.692,.87,2.086])*s,V([.161,0.,13.583])*s,-1.324*s,1.066,17 if detail else 9,seed)
                sailcloth(g,V([.817,0.,1.866])*s,V([6.23,.047,1.913])*s,V([.644,0.,12.481])*s,.923*s,1.023,14 if detail else 8,seed+.76)
            else:
                beam0([.21,0,2.04],[-4.783,.943,2.21],.188,SAIL,.951)
        if detail:
            uv=coords(16,7)
            u=uv[...,0];v=uv[...,1]
            pennant=top+np.stack([-1.424*u,.126*np.sin(7.*u+seed)*u,(.161-.471*v)*(1.-.911*u)-.139*u],-1)
            fx=np.zeros((*u.shape,4),'f4')
            fx[...,0]=.359*s*u
            fx[...,1]=seed
            fx[...,2]=.26
            fx[...,3]=1.
            g.patch(pennant*s,CLOTH,'c45032',uv,fx=fx)
def moor(world,pt,angle,length=10.,style=1,speed=0.,seed=10,detail=1):
    g=Shape(['港口摆渡船','三角白帆','三桅远洋帆船','收帆小艇'][style]+' %02d'%(len(world.moorings)+1))
    craft(g,length,style,seed,1)
    outfitting(g,length,style,seed)
    params=[*map(float,pt),float(angle),float(length),float(style),float(speed),float(seed)]
    world.moorings.append(params)
    world.save(g,'boat',params=params,collision=False,cast=False)
def sailpose(p,t):
    x,y,yaw,L,style,speed,seed=p
    q=1.34*t+seed
    d=V([cos(yaw),sin(yaw),0.])
    pos=V([x,y,-.03+.064*sin(q)+.026*sin(t*2.07+.73*seed)])+d*t*speed
    bank=.022*sin(q+.784)+.013*cos(2.41*t+seed)+(.07 if style==1 else .0)
    pitch=.024*cos(.81*q)
    ori=rotation(yaw+.034*sin(t*.377+seed))@around(EAST,bank)@around(NORTH,pitch)
    return pos,ori
