"""Sculpted bronze sky wyvern, wind-borne gulls and bracts.
All surfaces are generated in local coordinates. The flight solver gives
the spine and the wing spars their pose; no sprite or flipped frame is used.
"""
from surface import *
from anatomy import fore_and_hind,carapace
from functools import lru_cache
def v(a):return np.asarray(a,'f8')
def length(a):return np.linalg.norm(a,axis=-1,keepdims=True)
def norm(a):return a/np.maximum(1.e-9,length(a))
def lerp(a,b,t):return a+(b-a)*t
def smooth(a,b,t):
    f=np.clip((t-a)/(b-a),0.,1.)
    return f*f*(3-2*f)
def bez(a,b,c,u):
    return (1-u)**2*a+2*u*(1-u)*b+u*u*c
def spline(points,n):
    return CubicSpline(np.linspace(0.,1.,len(points)),points,axis=0,bc_type='natural')(np.linspace(0.,1.,n))
@lru_cache(256)
def grid(w,h,loop=False):
    p=np.arange(w*h).reshape(h,w)
    q=p[:,:-1] if not loop else p
    q=q[:-1,:].flatten()
    n=np.where(q%w==w-1,q-w+1,q+1)
    return np.stack([q,n,n+w,q,n+w,q+w],axis=1).reshape(-1,3).astype('i4')
def color(hexcode):
    return np.array([int(hexcode[k:k+2],16) for k in (0,2,4)],'f4')/255.
@lru_cache(64)
def crossline(n):
    ang=np.arange(n)*2*pi/n
    return np.cos(ang)[None,:,None],np.sin(ang)[None,:,None]
class Sculpt:
    def __init__(self):
        self.v=[];self.i=[];self.n=0;self.parts=[]
    def surface(self,pts,col,typ=0,loop=False,normal=None,coord=None):
        h,w=pts.shape[:2]
        if normal is None:
            du=(np.roll(pts,-1,axis=1)-np.roll(pts,1,axis=1)) if loop else np.gradient(pts,axis=1)
            normal=norm(np.cross(du,np.gradient(pts,axis=0)))
        if coord is None:coord=pts.copy()
        u=np.empty((h,w,13),dtype=np.float32)
        u[:,:,:3]=pts;u[:,:,3:6]=normal;u[:,:,6:9]=col;u[:,:,9]=typ;u[:,:,10:13]=coord
        self.v.append(u.reshape(-1,13))
        self.i.append(grid(w,h,loop)+self.n)
        self.n+=h*w
    def tube(self,path,r,col,n=8,typ=0,squash=1.,belly=None,tilt=(0.,1.,0.)):
        path=v(path)
        vec=norm(np.gradient(path,axis=0))
        a=norm(np.cross(vec,v(tilt)))
        b=norm(np.cross(a,vec))
        co,si=crossline(n)
        radial=co*a[:,None]+si*b[:,None]
        normal=norm(co*a[:,None]+si*b[:,None]/squash)
        pts=path[:,None]+np.asarray(r).reshape(-1,1,1)*(co*a[:,None]+si*b[:,None]*squash)
        if belly is not None:col=lerp(v(col),v(belly),smooth(.08,.98,-si))
        coord=None
        if typ in (1,6,7):
            # Cylinder parameterization follows the skin even as the joints flex.
            d0=np.r_[0.,np.cumsum(length(np.diff(path,axis=0)).ravel())]
            # Arc length sets the repeat count once for the entire strand.
            width=float(np.max(r))
            across=np.linspace(0.,1.,n,endpoint=False)[None,:]
            u=np.broadcast_to(across*max(.39,round(3.*width+.77)),pts.shape[:2])
            v0=np.broadcast_to(-d0[:,None]/(.439+1.63*width),pts.shape[:2])
            coord=np.stack([u,v0,v0],2)
        self.surface(pts,col,typ,True,normal,coord)
    def ball(self,org,r,col,n=9,typ=0):
        phi=np.linspace(-pi*.498,pi*.498,n)[:,None,None]
        co,si=crossline(n*2)
        normal=np.concatenate([np.cos(phi)*co,np.sin(phi)*np.ones_like(co),np.cos(phi)*si],axis=2)
        self.surface(v(org)+v(r)*normal,col,typ,True,norm(normal/v(r)))
    def finish(self):
        return np.vstack(self.v),np.vstack(self.i)
def world(data,origin,axes):
    vert,fac=data
    vert[:,:3]=vert[:,:3]@axes.T+origin
    vert[:,3:6]=vert[:,3:6]@axes.T
    return vert,fac
flight_keys=V(json.loads(Path('controls/dragon.json').read_text()))
curve=CubicSpline(flight_keys[:,0],flight_keys[:,1:],bc_type='natural',axis=0)
def dragon_path(t):
    speed=curve(t,1)
    fwd=unit(speed)
    side=unit(np.cross(fwd,UP))
    up=unit(np.cross(side,fwd))
    a=curve(t,2)
    roll=np.clip(np.arctan2(np.dot(a,side),14.9),-.887,.887)+.061*sin(t*1.23)
    matrix=np.stack([fwd,cos(roll)*up+sin(roll)*side,cos(roll)*side-sin(roll)*up],axis=1)
    ph=1.13+2*pi*(t*.525+.079*sin(t*.79)+.029*sin(.34*t))
    power=np.interp(t,[0.,10.,16.,19.,21.,22.,23.4,24.8,25.5,26.2,27.,28.6,29.8,31.6,32.81,34.3,35.31,36.3,38.,39.,40.7,42.,43.3,44.4,45.9,47.1,49.8,51.,52.2,53.87,54.9,56.8,58.,60.],[.43,.43,.38,.07,.63,1.,.87,.29,.161,.16,.73,1.,.94,.38,.22,.79,.91,.31,.17,.86,1.,.35,.12,.3,.96,.99,.871,.41,.92,1.,.35,.25,.72,1.])
    p=curve(t)+up*(-.321*cos(ph-.48)*power+.137*sin(.96*t))
    return p,matrix,ph,power,roll
def dragon(t,local=False):
    org,axes,ph,power,roll=dragon_path(t)
    m=Sculpt()
    top=color("814530"); belly=color("d9a369"); mid=color("a45b34")
    back=color('6b3829'); edge=color('c47d3a'); gold=color('f1c580')
    ivory=color("f6d6a1"); dark=color("36262c")
    # Sculpted vertebral line from the tail filament to the articulated jaw.
    s=np.linspace(-6.7,3.69,72)
    def spine(s):
        s=np.asarray(s)
        r=np.maximum(-s-1.,0.)
        x=s+.091*r*np.sin(.735*r-.92*t+.9)
        y=.19*np.sin(.96*s-.34)+.29*smooth(.7,3.3,s)-.23*smooth(2.65,3.6,s)
        y+=.089*r*np.sin(1.1*r-t*1.86)+.0089*r*r
        y+=.044*np.sin(ph+s*.69)*power
        z=.035*np.sin(s*.7+1.6*t)+r*.162*np.sin(.752*r-1.57*t)+.11*roll*r*r*.34
        z+=.36*roll*smooth(1.2,3.35,s)
        return np.stack([x,y,z],axis=-1)
    def radius(s):
        return np.interp(s,[-6.71,-6.36,-5.5,-4.,-3.,-2.25,-1.51,-.79,.01,.72,1.19,1.76,2.43,2.88,3.12,3.3,3.7],[.008,.026,.048,.082,.129,.18,.268,.374,.458,.485,.387,.23,.155,.146,.174,.125,.06])
    def spin(x,y=0,z=0):return spine(x)+v([0,y,z])
    m.tube(spine(s),radius(s),top,29,1,squash=1.11,belly=belly)
    # Paired blade-like ridges decrease in size down the tail.
    for j,x in enumerate(np.linspace(-5.95,3.1,34)):
        h=radius(x)
        size=(.035+.65*h)*(.98+.21*sin(j*2.1))
        rt=spin(x,.81*h)
        m.tube([rt,rt+v([-.077,size*.87,.0]),rt+v([-size*1.19,size*1.46,.0])],[min(.105,.39*h),size*.184,.002],edge if j%2 else gold,5,1,tilt=(0,0,1))
    for j,x in enumerate(np.linspace(-2.26,2.56,22)):
        h=radius(x)
        # Thin, warm armoured abdominal scales.
        pt=spine(x)
        ang=np.linspace(-1.05,1.05,9)
        path=pt+np.stack([-.060*np.cos(ang),-1.09*h*np.cos(ang),h*np.sin(ang)],1)
        m.tube(path,min(.017,h*.07),belly,4,0,tilt=(1.,0,0))
    # Interlocking shoulder scutes and a narrow ridge on each side of the neck.
    for side0 in (-1,1):
        for j,x in enumerate(np.linspace(-3.61,2.914,31)):
            h=radius(x)
            z=side0*h*.813
            p=spin(x,h*.411,z)
            size=min(.126,h*.542)
            a=p+v([size*.76,-h*.16,side0*h*.017])
            b=p+v([-size*.74,h*.027,side0*h*.138])
            c=p+v([-size*1.301,h*.24,side0*h*.041])
            m.tube([a,b,c],[size*.524,size*.617,.001],mid*(.783+.227*cos(.979*j)),5,1,.73,tilt=(0,0,1))
    head=spine(3.27)
    def H(a,b,c):return head+v([a,b,c])
    # Angular brow, beaked snout, separate lower jaw, throat and swept horns.
    m.ball(head,[.417,.253,.261],mid,13,1)
    m.tube([H(.1,.0,0),H(.37,.03,0),H(.68,.047,0),H(.851,.041,0),H(.9,-.028,0)],[.219,.167,.135,.113,.036],top,11,1,.69,belly)
    m.tube([H(.01,-.09,0),H(.34,-.112,0),H(.74,-.12,0),H(.881,-.067,0)],[.173,.136,.096,.025],belly,10,1,.46)
    for sign in (-1,1):
        m.tube([H(.18,-.052,.178*sign),H(.46,-.065,.138*sign),H(.82,-.053,.106*sign)],[.022,.017,.006],dark,6)
        m.tube([H(.02,.146,.12*sign),H(-.213,.292,.18*sign),H(-.642,.448,.337*sign),H(-1.05,.683,.482*sign)],[.119,.077,.042,.004],gold,8,1)
        m.tube([H(-.09,-.02,.206*sign),H(-.38,-.053,.361*sign),H(-.771,.043,.58*sign)],[.087,.066,.003],edge,7,1)
        m.tube([H(.34,.132,.161*sign),H(.06,.232,.211*sign),H(-.401,.228,.326*sign)],[.042,.106,.018],edge,7)
        m.ball(H(.193,.096,.225*sign),[.082,.043,.039],dark,5)
        m.ball(H(.204,.103,.257*sign),[.051,.024,.022],color('ffe78e'),5,3)
        m.ball(H(.218,.107,.278*sign),[.008,.02,.005],dark,6)
        m.ball(H(.722,.106,.107*sign),[.049,.016,.017],dark,6)
        for x in range(6):
            y0=.263+x*.078
            p=H(y0,-.066,(.163-.011*x)*sign)
            m.tube([p,p+v([.011,-.026,0]),p+v([.014,-.042+.002*x,0])],[.014,.011,.001],ivory,6,7,tilt=(0,0,1))
        # Swept bony cheek blades and thin copper feelers.
        for i0 in range(4):
            start=H(-.12,.061-.054*i0,.243*sign)
            end=H(-.841+.086*i0,.379-.143*i0,sign*(.49+.06*i0))
            m.tube([start,lerp(start,end,.42)+v([.0,.084,.063*sign]),end],[.064,.041,.002],gold*.79,6,1)
        m.tube([H(-.13,.19,.147*sign),H(-.73,.41,.29*sign),H(-1.17,.66,.372*sign),H(-1.49,.782,.625*sign)],[.044,.041,.019,.002],ivory,6,1)
        fore_and_hind(m,spin,sign,ph,power,roll)
    carapace(m,spine,radius)
    # Wings use a radial, tensioned sail between articulated spars. The outer
    # chord lags on recovery. A cambre under lift gives the wing a real volume.
    for sign in [-1,1]:
        A=v([.62,.232,.267]); E=v([-.39,.386,2.13]); J=v([1.052,.631,4.183])
        def pose(p):
            q=np.asarray(p).copy()
            u=np.clip((q[...,2]-.23)/8.59,0.,1.)
            travel=ph-.84*(u**1.33)+.23*(q[...,0]-.2)
            ang=.15-.124*u+power*(.78*np.cos(travel)+.146)+(.092+.12*u)*sin(1.32*t+.78)*sign-.093*sign*roll
            fold=np.maximum(0.,np.sin(travel))*power
            ang=ang-.29*fold*u+.075*np.sin(6*u-t*.57)
            z=q[...,2]-.24
            y=q[...,1]-.14
            q[...,1]=.14+y*np.cos(ang)+z*np.sin(ang)
            q[...,2]=sign*(.24+z*np.cos(ang)-y*np.sin(ang))
            q[...,0]-=(u**1.28)*(1.32*fold+.89*power*np.cos(ph)+.63)
            return q
        tips=v([[-2.897,.17,9.182],[-2.648,.035,6.92],[-2.922,-.134,5.072],[-2.63,-.156,3.281],[-2.43,-.123,1.69],[-1.88,.028,.201],[.582,.208,.26],[-.39,.386,2.13]])
        ctr=v([[1.346,.776,6.974],[.21,.65,5.879],[-.741,.506,4.853],[-.914,.448,3.36],[-.531,.49,2.85],[-.586,.286,2.302],[-.085,.398,2.02],[.01,.461,2.91]])
        s0=np.linspace(0,1,30)[:,None]
        bones=[bez(J,C0,B,s0) for B,C0 in zip(tips,ctr)]
        for j in range(6):
            line1=bones[j];line2=bones[j+1]
            if j==5:
                line2=bez(J,E,A,s0)
            uu=s0[:,:,None]
            vv=np.linspace(0.,1.,15)[None,:,None]
            flat=lerp(line1[:,None],line2[:,None],vv)
            arc=np.sin(pi*vv)
            sweep=arc*(uu**3.3)*(.209 if j<5 else .025)
            mesh=lerp(flat,J,sweep)
            mesh[:,:,1]+=(arc[:,:,0]*(.07+.072*power*cos(ph)+.183*np.sin(pi*uu[:,:,0])))*uu[:,:,0]
            mesh[:,:,1]+=.021*arc[:,:,0]*np.sin(uu[:,:,0]*16.+vv[:,:,0]*3.2+ph)*uu[:,:,0]**3.
            # Rich bronze umber at the root and translucent warm copper tips.
            pig=lerp(color('683224'),color('d38653'),.49*uu+.38*arc)
            pig=pig*(.849+.108*np.sin(vv*3.14)+.047*np.sin(12.*uu+1.57*j))
            pig*=1.-.236*smooth(.916,1.,uu)
            coords=np.concatenate([np.broadcast_to(uu,mesh[:,:,:1].shape),np.broadcast_to(vv,mesh[:,:,:1].shape),np.full_like(mesh[:,:,:1],float(j))],2)
            m.surface(pose(mesh),pig,2,False,coord=coords)
            thickness=(.106 if j==0 else .051)*np.power(1.-s0[:,0],.64)+.0081
            m.tube(pose(line1),thickness,edge if j==0 else back,7,1,tilt=(1.,0.,0.))
            m.tube(pose(mesh[-1]),.0209,mid,7,1,tilt=(0,1,0))
            if j<5:
                q=tips[j]
                m.tube(pose([q+[.071,.0,-.044],q,q+[-.139,.031,.074],q+[-.192,.087,.114]]),[.032,.041,.019,.001],gold,8,7,tilt=(0,1,0))
        for spur in range(4):
            q=bez(J,ctr[0],tips[0],v([[.238+spur*.136]]))[0]
            m.tube(pose([q,q+[.103,.05,.043],q+[.196,.122,.104]]),[.049,.031,.002],gold,5,1)
        m.tube(pose(bez(A,E,J,s0)),.171-.09*s0[:,0],top,9,1,belly=edge,tilt=(1.,0.,0.))
        m.tube(pose([J,J+[.254,.123,.138],J+[.459,.182,.248]]),[.084,.048,.002],ivory,7)
    data=m.finish()
    return data if local else world(data,org,axes)
def gull(t,p0,drive=None):
    org,axes,beat,size,seed=p0
    m=Sculpt()
    u=v([0,1.,0])
    motion=smooth(-.22,.63,sin(t*1.71+seed*2.31)) if drive is None else drive
    white=color('fff2da'); grey=color('b2bed2'); tip=color('424b58')
    m.tube([[-.38,.011,0],[-.19,0,0],[.01,0,0],[.19,.019,0],[.25,.061,0],[.296,.079,0],[.35,.074,0]],
           [.019,.059,.091,.062,.045,.065,.029],white,8,4,1.)
    m.tube([[.314,.071,0],[.406,.067,0],[.436,.052,0]],[.032,.016,.005],color('dc9230'),6,4)
    m.surface(np.array([[[-.391,.02,-.11],[-.42,.01,.0],[-.391,.02,.11]],[[-.09,.0,-.064],[-.15,.0,.0],[-.09,.0,.064]]]),white,4)
    for s in [-1,1]:
        m.ball([.316,.084,.054*s],[.0102,.0102,.0073],color('23181b'),5,4)
        m.tube([[-.107,-.049,s*.043],[-.236,-.056,s*.049],[-.268,-.05,s*.047]],[.008,.012,.004],color('c7653b'),6,4)
        a=np.linspace(0.,1.,34)
        raised=.15+.06*sin(.51*t+seed)+.59*motion*np.cos(beat-a*.43)
        elbow=raised-.83*motion*np.maximum(0.,-np.sin(beat-.49))-.48
        l=np.minimum(.56,a)
        r=np.maximum(0,a-.56)
        d=.03+.84*(l*np.cos(raised)+r*np.cos(elbow))
        h=.032+.84*(l*np.sin(raised)+r*np.sin(elbow))
        front=.145+.088*np.sin(a*2.9)-.052*a-.32*a**4-.066*motion*a*a
        chord=.315*np.maximum(0.,1.-a**2.4)**.72*(.94+.06*np.cos(68.*a))
        b=np.linspace(0,1,6)
        x=front[:,None]-chord[:,None]*b
        y=h[:,None]+.028*np.sin(pi*b)*chord[:,None]*3.
        z=s*np.broadcast_to(d[:,None],x.shape)
        col=lerp(v(white),v(grey),smooth(.24,.74,a[:,None,None]))
        col=lerp(col,tip,smooth(.75,.94,a[:,None,None]))
        m.surface(np.stack([x,y,z],-1),col,4)
        for i in range(21,33):
            ii=np.array([i-1,i,i+1])
            length0=.025+.046*sin((i-21)*.231)
            strip=np.stack([x[ii,-2],y[ii,-2],z[ii,-2]],-1)
            mid=np.stack([x[ii,-1],y[ii,-1],z[ii,-1]],-1)
            end=mid+v([-length0,.017,s*.036])
            end=lerp(end,end.mean(0),.581)
            tint=lerp(v(grey),v(tip),.96*smooth(22,30,i))
            m.surface(np.stack([strip,mid,end]),np.stack([tint,tint*.901,tint*1.137])[:,None,:],4)
    vtx,fac=m.finish()
    vtx[:,:3]*=size
    return world((vtx,fac),org,axes)
