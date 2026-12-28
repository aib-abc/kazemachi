"""Stepped coastal villages. Two independent streets on different headlands.
Both stair gradients are constructed with individual dressed stone treads.
"""
from surface import *
from town import *
from ships import moor
from ivory import arc,tooth
def grade(y,sc=3):
    incline=.337 if sc==3 else .319
    return 1.627+incline*(92.-y)
curves={
 3:CubicSpline([-152,-129,-104,-82,-63,-46,-27,-13,1,15,33,46,61,73,89,103],[-9,-11.6,-7.5,3.7,6.,1.,-5.31,-3.4,-.16,0.,.0,-.2,.46,.68,1.,.8],bc_type='natural'),
 4:CubicSpline([-152,-120,-88,-69,-48,-33,-12,11,31,53,70,95,114],[13.,8.6,-2.,-4.12,1.17,3.77,0.,-.21,.0,.32,-.11,-.53,.1],bc_type='natural'),
 6:CubicSpline([-144,-112,-67,-48,-22,1,21,41,63,81,98,118],[47.,44.,32.,30.1,31.,33.7,39.,41.33,37.2,32.7,31.1,31.8],bc_type='natural')}
def road(code,y):return curves[code](y)
def width(code,y):
    if code==3:return 4.01+.564*np.sin(.114*y+1.074)+.17*np.cos(.29*y)
    if code==4:return 3.83+.39*np.cos(.216*y)+.47*np.sin(.077*y)
    return 4.873+.489*np.sin(.157*y+.731)
def rnd_key(sc,code,seed=0):
    return np.random.default_rng(int(sc*10151+code*23173+seed))
def paving(g,sc,code,ya,yb):
    rng=rnd_key(sc,code,731)
    a0=(.512 if code!=6 else .578)
    n=round((yb-ya)/a0)
    dist=(yb-ya)/n
    shifts=np.array([-.21,-.03,.39,-.19,.17,.27])
    for j in range(n):
        y=ya+(j+.5)*dist
        z=grade(y,sc)
        x=road(code,y)
        sides=width(code,y)
        w=2.*sides+4.22
        dark=.883+.115*cos(j*1.373)+.024*sin(y*.43)
        y0=y-.5*dist;y1=y+.5*dist
        # Solid continuous bed, with the irregular dressed stones above it.
        g.box([x,y,z-1.462],[w,dist+.036,2.696],STONE,dark,uvscale=6.56)
        u0=-w*.5
        hgt=.338
        while u0 < w*.5-.013:
            u1=min(w*.5,u0+rng.uniform(1.41,3.421))
            u=(u1+u0)*.5
            level=z+rng.uniform(-.015,.014)
            b=V([1.071,1.046,1.017])*rng.uniform(.873,1.068)
            mc=STUCCO if rng.random()<.87 else STONE
            g.box([x+u,y,level-.5*hgt],[u1-u0-.007,dist+.0101,hgt],mc,b,uvscale=3.79)
            g.box([x+u,y1-.045,level-.031],[u1-u0-.019,.117,.058],WEAR,b*1.046,uvscale=2.634)
            u0=u1
    g.box([road(code,yb-2.),yb+.01,grade(yb,sc)-1.989],[2*width(code,yb)+3.41,.17,3.881],STONE,.927,uvscale=5.)
def stoneflight(g,p,side,steps=13,w=1.677,h=.211,d=.341,colour=1.):
    x0,y0,z0=p
    for j in range(steps):
        y=y0+(j+.5)*d;z=z0+h*(j+1)
        height=1.36+j*(h+d*.351)
        g.box([x0,y,z-height*.5],[w,d+.012,height],STONE,.913*colour,uvscale=4.1)
        g.box([x0,y-.019,z],[w+.034,d+.06,.094],STUCCO,colour*(.994+.07*sin(j*1.79)),uvscale=2.33)
        g.box([x0-side*w*.493,y,z-height*.5+.36],[.203,d+.03,height+.46],STONE,colour,uvscale=3.65)
        g.box([x0-side*w*.493,y,z+.61],[.247,d+.059,.129],STUCCO,colour*1.066,uvscale=1.873)
    g.box([x0,y0+d*steps+.623,z0+h*steps-.184],[w+.06,1.27,.38],STONE,colour,uvscale=4.1)
    g.box([x0+side*.11,y0+d*steps+.62,z0+h*steps-2.56],[w*.82,1.25,4.922],STONE,colour,uvscale=6.2)
def line(g,a,b,radius=.018,colour='554633',sag=.183):
    v=np.linspace(.0,1.,11)[:,None]
    pts=a+v*(b-a)-4.*sag*v*(1.-v)*UP
    g.tube(pts,radius,ROPE,colour,6)
    return pts
def linen(g,code,y,z,rng,cut=0,density=3):
    x=road(code,y)
    r=width(code,y)
    a=V([x-r-.951,y-.568,z+.459])
    b=V([x+r+.932,y+.61,z-.037])
    sag=.332
    line(g,a,b,.023,'513929',sag)
    opts=[[1.,.997,1.068],[.973,1.019,1.067],[1.074,1.063,1.023],[.978,1.018,1.085],[.979,.939,.794]]
    # Pinned upper hem. Vertices on the lower hem admit the entire gust.
    for j in range(density):
        a0=.054+(.892/density)*j
        a1=a0+.875/density*rng.uniform(.644,.927)
        uv=coords(18 if not cut else 24,14 if not cut else 17)
        u=uv[...,0];v=uv[...,1]
        u0=a0+(a1-a0)*u
        length=rng.uniform(1.34,2.76)*(1.31 if cut else 1.)
        top=a+(b-a)*u0[...,None]-UP*(sag*4.*u0*(1.-u0))[...,None]
        phase=rng.uniform(.0,TAU)
        height=length*(v+.039*v*v*np.cos(9.13*u+phase))
        h=v*(.625+.443*np.sin(u*TAU+.861*phase+v*.992)+.168*np.sin(u*22.+.839*phase+v*2.43))
        p=top-UP*height[...,None]+NORTH*h[...,None]
        p[...,0]+=.196*np.sin(v*3.43+u*2.37)*v
        shade=1.-.113*(.5+.5*np.sin(21.36*u+.877*phase+v))
        col=V(opts[rng.integers(0,len(opts))])*shade[...,None]
        fx=np.zeros((*u.shape,4),'f4')
        fx[...,0]=v*(.43+.329*length)
        fx[...,1]=phase
        fx[...,2]=.534;fx[...,3]=1.034
        g.patch(p,CLOTH,col,uv,fx=fx)
        for f in [a0+.018,a1-.018]:
            peg=a+(b-a)*f-UP*sag*4.*f*(1.-f)
            g.box(peg,[.043,.061,.156],WOOD,.85)
def lamps(g,p,b,seed):
    p=V(p);s=V([b*.744,0.,0.])
    q=p-s
    g.beam(p,q,.063,.082,IRON,'333336')
    g.beam(p-UP*.444,p-s*.718,.049,.061,IRON,'3a3330')
    g.beam(q+UP*.061,q-UP*.191,.052,.067,IRON,'3a312a')
    q=q-.369*UP
    g.box(q,[.212,.212,.366],WINDOW,'d5ae74')
    for i in [-1,1]:
        for j in [-1,1]:g.box(q+[i*.111,j*.111,0],[.022,.022,.394],IRON,'302721')
        g.box(q+UP*.181*i,[.293,.289,.046],IRON,'433429')
    g.tube([q+UP*.192,q+UP*.32],[.209,.062],IRON,'323533',4,up=EAST,phase=pi/4)
def pergola(g,sc,code,y,top,wall=.88,walkway=True):
    x=road(code,y);w=width(code,y)+.129
    z=grade(y,sc)
    r=w*.828
    z0=top-r
    d=2.47 if walkway else wall
    for b in [-1,1]:
        g.box([x+b*(r+wall*.63),y,z+top*.5-.774],[wall*1.306,d,top+1.548],STONE,1.,uvscale=4.44)
        for h in [z+.71,z+z0-.13]:
            g.box([x+b*(r+wall*.63),y,h],[wall*1.596,d+.207,.314],STUCCO,1.013,uvscale=3.4)
    arch_trim(g,[x,y,z],EAST,r,z0,d,.812,STONE,28,.991)
    for k in [1,-1]:arch_trim(g,[x,y+k*(d*.5+.052),z],EAST,r-.037,z0,.128,.365,STUCCO,22,1.08)
    # Masonry spandrels between arch and deck.
    for i in range(28):
        a=pi*i/28.;b=pi*(i+1)/28.
        p=V([x+(r+.78)*cos(a),y,z+z0+(r+.78)*sin(a)])
        q=V([x+(r+.78)*cos(b),y,z+z0+(r+.78)*sin(b)])
        l=p.copy();l[2]=z+top+1.129
        h=q.copy();h[2]=z+top+1.129
        for side in [-1,1]:
            face=V([p,q,h,l])+NORTH*d*.5*side
            g.face(face,STUCCO,.962,np.column_stack([face[:,0],-face[:,2]])*.173)
    g.box([x,y,z+top+1.13],[w*2.+2.13,d+.46,.317],STUCCO,1.033,uvscale=3.675)
    if walkway:
        for b in [-1,1]:
            for c in np.linspace(-w,w,int(w*6.44)):
                g.box([x+c,y+b*d*.503,z+top+1.81],[.043,.044,1.089],IRON,'3d3431')
            g.box([x,y+b*d*.503,z+top+2.364],[w*2.+1.28,.086,.098],WOOD,.729)
def shop(g,p,side,w,seed):
    rng=np.random.default_rng(seed)
    # Awning poles and sun-faded linen stripes.
    p=V(p)
    a=V([side*.06,0.,.413]);out=V([-1.561*side,0.,-.513])
    for j in (-1,1):
        c=p+.496*w*j*NORTH
        g.beam(c-.989*UP,c+out,.067,.097,WOOD,.83)
        g.beam(c+a,c+out,.087,.108,WOOD,.871)
    g.beam(p+out-.5*w*NORTH,p+out+.5*w*NORTH,.067,.107,WOOD,.917)
    for j in range(11):
        q0=-.5*w+j*w/11.
        q1=q0+w/11.
        pale=V([1.01,.987,.914]) if j%2 else V([.843,.438,.311])
        g.face([p+out+q0*NORTH,p+out+q1*NORTH,p+a+q1*NORTH,p+a+q0*NORTH],CLOTH,pale)
        v=p+out-V([.04*side,0.,.294])
        g.face([v+q0*NORTH,v+q1*NORTH,p+out+q1*NORTH,p+out+q0*NORTH],CLOTH,pale*.967)
    for j in range(3):
        for k in range(1 if j!=0 else 2):
            c=p+V([-side*.47,(j-1)*.832,-2.371+.54*k])
            g.box(c,[.714,.773,.507],WOOD,.933,uvscale=1.31)
            for h in (-.17,.179):g.box(c+UP*h,[.757,.816,.092],WOOD,.739,uvscale=1.3)
def mainrow(w,code,ya=-134.,yb=88.9):
    sc=w.sc
    title='海阶' if code==3 else ('白帆梯街' if code==4 else '迎潮拱廊')
    rng=rnd_key(sc,code,317)
    base=Shape(title+' · 石阶、台基')
    paving(base,sc,code,ya-8.,92.8)
    flowers=Shape(title+' · 紫藤花园')
    cloth=Shape(title+' · 迎风帆布')
    props=Shape(title+' · 灯与商铺')
    gates=Shape(title+' · 架空连廊')
    for sign in [-1,1]:
        g=Shape(title+' · '+('西侧' if sign<0 else '东侧'))
        start=ya
        j=0
        while start<yb:
            j+=1
            length=rng.uniform(7.29,11.42)
            y=start+length*.5
            start+=length+rng.uniform(.017,.83)
            if code!=6 and y>76. and rng.random()>.76:continue
            c0=road(code,y);g0=grade(y,sc)
            w0=width(code,y)
            depth=rng.uniform(8.42,11.11)
            margin=rng.uniform(-.32,.51)
            if code in (3,4) and .5<y<21.:margin+=.319
            if code==4 and -15.<y<7.:margin+=.24
            phi=math.atan(curves[code](y,1))
            angle=-sign*pi*.5-phi+rng.uniform(-.071,.056)
            normal=V([cos(phi),-sin(phi),0.])
            center=V([c0+sign*(w0+margin),y,g0+.073])+normal*sign*depth*.5
            plinth=center-UP*3.367
            base.box(plinth,[length+1.28,depth+2.043,6.55],STONE,rng.uniform(.829,1.087),angle,uvscale=4.31)
            base.box(center-UP*.263,[length+.187,depth+.334,.592],STONE,1.084,angle,uvscale=3.7)
            stories=int(rng.choice([2,2,3,3,4]))
            if (code==3 and -3.<y<18.) or (code==4 and -12.<y<13.):stories=4 if j%3 else 3
            if y>62.:stories=int(rng.choice([2,2,3]))
            h=rng.uniform(3.09,3.57)*stories
            if y<-108.:h*=.89
            level=3 if -39.<y<51. and code!=6 else 2
            house(g,center,length,depth,h,angle,rng,level,stories)
            position=V([c0+sign*(w0+margin),y,g0+.154])
            if rng.random()<.73:
                lamps(props,position+V([.327*sign,1.821,rng.uniform(2.74,4.029)]),sign,j)
            if rng.random()<.529 and not (-9.<y<21.) and y<71.:
                q=position+V([-.25*sign,rng.uniform(-3.,2.),rng.uniform(-.731,2.925)])
                size=rng.uniform(1.76,3.31)
                if rng.random()<.47:petalshelf(flowers,q,size,rng,kind=int(rng.choice([PINK,LILAC,OLIVE])),n=8)
                else:tree(flowers,q,rng,size,1)
            if (j+sign)%5==0 and not (-11.<y<25.):shop(props,position+[0.,0.,2.591],sign,3.31,j*4)
            if j%9==0:
                w.save(g,'town')
                g=Shape(title+' · '+('西' if sign<0 else '东')+'段 '+str(j//9+1))
        w.save(g,'town')
    if code==3:
        arches=[(-80.,8.24,1),(-47.73,7.34,0),(-34.61,7.04,1),(3.67,7.94,1)]
        sails=[(-106.,9.54),(-94.,12.94),(-62.41,8.01),(-59.03,8.86),(-26.,8.32),(-16.,7.82),(12.76,10.13),(16.63,13.18)]
        stoneflight(base,[2.97,10.36,grade(10.36,sc)],1,15,1.907,.216,.337)
        stoneflight(base,[-7.183,-19.2,grade(-19.2,sc)],-1,11,1.396,.209,.323)
        for xyz,h,f in [((-3.98,12.76,.32),5.97,22),((-3.85,14.93,3.743),4.67,19),((-3.84,17.42,.139),5.8,18)]:
            x,y,z=xyz
            petalshelf(flowers,[x,y,grade(y,sc)+z],h,rng,PINK,f)
        petalshelf(flowers,[3.611,17.33,grade(17.33,sc)+4.23],4.837,rng,OLIVE,17)
    elif code==4:
        arches=[(-89.,7.16,1),(-44.,8.11,1),(-18.,6.939,1)]
        sails=[(-94.,8.67),(-73.,8.936),(-56.,9.53),(-26.21,9.538),(-5.03,9.77),(-.231,9.85),(2.83,10.737)]
        stoneflight(base,[-3.163,-.78,grade(-.78,sc)],-1,16,1.812,.207,.297)
        stoneflight(base,[3.596,41.,grade(41.,sc)],1,12,1.291,.19,.352)
        for xyz,h,f in [((-3.94,4.586,4.26),3.89,25),((-3.84,6.832,2.081),4.34,17),((-4.28,-4.1,.311),2.95,12)]:
            x,y,z=xyz
            petalshelf(flowers,[x,y,grade(y,sc)+z],h,rng,LILAC,f)
    else:
        arches=[(77.61,7.241,1),(61.251,6.932,0),(48.96,7.332,1),(14.16,7.551,0),(-1.1,8.346,1)]
        sails=[(24.5,9.942),(30.,9.312),(42.1,8.931),(-11.11,10.061),(-30.711,8.873)]
    for y,top,bridge in arches:pergola(gates,sc,code,y,top,walkway=bool(bridge))
    for y,z in sails:linen(cloth,code,y,grade(y,sc)+z,rng,cut=int(-7.<y<23.),density=int(rng.choice([2,3,3,4])))
    w.save(base,'street')
    w.save(gates,'bridge')
    w.save(props,'prop')
    w.save(cloth,'laundry')
    w.save(flowers,'plant',collision=False)

def outskirts(w):
    sc=w.sc
    rng=rnd_key(sc,5,9993)
    g=Shape('城垒和后街 · 南')
    walls=Shape('海堤 · 山城地基')
    v=Shape('庙园和山墙')
    for sign in [-1,1]:
        for j in range(18):
            y=-143.87+j*13.2
            z0=grade(y,sc)
            code=sc
            if sc==4 and sign==1:code=6
            center=road(code,y)
            walls.box([center+sign*11.,y,z0-11.39],[14.41,15.,18.747],STONE,.961,uvscale=5.46)
            for q in range(7):
                x=center+sign*(21.+q*12.843)
                yy=y+1.63*sin(q*.761+sign*1.17+.34*j)
                z=max(.97,z0+2.4*sin(.13*y+.088*x)+rng.uniform(-1.97,1.494)-.034*abs(x))
                # Between two streets in the second village, only a narrow ridge is needed.
                walls.box([x,yy,(z-4.287)*.5],[20.79,15.161,z+4.287],STONE,.872,uvscale=6.94)
                walls.box([x,yy,z-.14],[20.82,15.214,.281],STUCCO,1.,uvscale=5.31)
                if rng.random()<.157 or (q==6 and j%3==0):
                    for i in range(rng.integers(3,7)):
                        p=V([x,yy,z])+rng.uniform([-4.,-4.,0.],[4.,4.,.0])
                        tree(v,p,rng,rng.uniform(5.66,12.738),int(rng.choice([0,1,1])),0)
                    continue
                x+=rng.uniform(-1.,1.)
                storeys=int(rng.choice([1,2,2,2,3,3,4]))
                height=storeys*rng.uniform(2.723,3.286)
                rot=rng.uniform(-.215,.191)+pi*.5*int(rng.choice([1,0,0,2,2,3]))
                detail=int((abs(x)<41. or y>=69. or rng.random()<.216))
                house(g,[x,yy,z+.013],rng.uniform(8.,11.747),rng.uniform(7.94,11.998),height,rot,rng,detail,storeys)
            if sc==4 and sign==1:
                left=road(4,y)+9.;right=road(6,y)-9.
                x=(left+right)*.5
                walls.box([x,y,(z0-7.15)*.5],[max(6.,right-left+1.9),14.171,z0+.917],STONE,.941,uvscale=4.86)
                if right-left>11.12:
                    z=z0+.362
                    walls.box([x,y,z-2.153],[right-left-2.83,14.,4.306],STONE,1.,uvscale=5.1)
                    house(g,[x,y,z],min(9.79,right-left-3.64),9.699,rng.uniform(5.71,11.4),.07,rng,1,3)
            if j%8==7:
                w.save(g,'town')
                g=Shape('后街 · '+('南' if sign<0 else '北')+' '+str(j//8+2))
    # Embedded, stepped belt keeps the hill solid under both sloping streets.
    for j in range(26):
        y=-152.+9.59*j
        z=grade(y,sc)-2.31
        walls.box([0.,y,(z-13.)*.5],[137.,10.24,z+13.],STONE,.93,uvscale=5.38)
    if sc==3:
        tower(g,[-41.,-67.],grade(-67.,sc)-2.,39.31,.052,35)
        tower(g,[66.,29.],grade(29.,sc)-2.,29.51,-.118,37)
    else:
        tower(g,[-35.,17.34],grade(17.34,sc)-2.,39.16,.071,85)
        tower(g,[73.,-51.2],grade(-51.2,sc)-2.,31.65,-.58,91)
    w.save(g,'town')
    w.save(walls,'pier')
    w.save(v,'plant',collision=False)
    g=Shape('海崖与背山');v=Shape('山林 · 林冠')
    for j in range(8):
        p=formation(g,[-382.+j*112.,-228.-rng.uniform(-12.,38.)],111.,103.,rng.uniform(102.,174.),rng,level=2,grass=True,count=5)
        scrub(v,p,rng,35,False,1.213)
    for k in [-1,1]:
        for j in range(7):
            dist=154.+rng.uniform(-9.,21.)+(31. if sc==4 and k>0 else 0.)
            x=k*dist;y=-144.+38.*j
            p=formation(g,[x,y],76.,62.,rng.uniform(31.,59.)+max(0.,-y*.316),rng,level=2,grass=True,count=6)
            scrub(v,p,rng,43,True if j>4 else False,1.37)
    for x,y,r,h in [(-124.,117.,29.,22.),(-84.,84.,22.,17.),(-207.,164.,51.,37.),(-238.,221.,43.,46.),(232.,114.,57.,39.),(297.,223.,61.,29.)]:
        p=formation(g,[x,y],r,r*1.134,h,rng,level=2,count=6,grass=True)
        scrub(v,p,rng,31,True,.834)
    w.save(g,'rock');w.save(v,'plant',collision=False)
    backdrop(w,643+sc,intervals=((-78.,-31.),(39.,126.),(222.,249.)),dist=981.)
def shore(w):
    sc=w.sc
    rng=rnd_key(sc,8,951)
    pier=Shape('海边石滩 · 渔人栈道')
    b=Shape('潮间礁石')
    pier.box([0.,89.351,-1.617],[165.,8.03,5.763],STONE,.943,uvscale=6.1)
    for x in [-61.,-38.,-21.,12.,49.,73.]:
        L=rng.uniform(8.,23.)
        pier.box([x,93.+.5*L,1.063],[2.92,L+.71,.311],WOOD,.853,uvscale=4.682)
        for i in np.arange(0.,L+.05,2.135):
            for k in [-1.,1.]:
                pier.tube([[x+k*1.24,93.+i,-2.],[x+k*1.24,93.+i,1.64]],.129,WOOD,.832,8,up=EAST)
        for k in range(4):
            p=V([x+rng.uniform(-.71,.71),94.+rng.uniform(1.,3.),1.714])
            pier.box(p,[.81,.779,.853],WOOD,rng.uniform(.617,.971),rng.uniform(0.,.43),uvscale=1.344)
    for i in range(184):
        x=rng.uniform(-104.,99.)
        if abs(x)<5 or (sc==4 and abs(x-31.)<7.):continue
        y=rng.uniform(90.2,95.92)
        r=rng.uniform(.32,2.46)
        b.ellipse([x,y,rng.uniform(-.581,.198)],[r*1.29,r,r*rng.uniform(.739,1.238)],CHALK,rng.uniform(.742,1.21),N=5,noise=.261,seed=i)
    w.save(pier,'pier');w.save(b,'rock')
def fossil(w):
    g=Shape('拱桥 · 迎潮龙脊' if w.sc==3 else '云梯 · 鲸龙双牙')
    if w.sc==3:
        g.local([-8.43,99.23,-.697],.119)
        arc(g,17.83,11.12,.579,1.212,22,seed=117,spires=.666,reach=.831,offset=.63,detail=.811)
    else:
        for i,(p,q,end,r) in enumerate([
            ((-1.41,132.31,-5.97),(9.61,136.91,18.84),(39.81,153.72,68.87),4.816),
            ((69.3,164.1,-7.73),(42.1,167.2,18.35),(39.3,164.12,54.17),6.731),
            ((-39.6,173.,-6.68),(-16.5,156.2,9.71),(-21.36,165.71,36.21),4.911)]):
            tooth(g,p,q,end,r,seed=3.49+i,sides=37,rings=52,organ=.102,c0=1.106,oval=.944)
            for j in range(3):
                p1=V(p)+V([(-1)**i*j*2.2,j*.44,2.1])
                end1=V(p)+V([(-1)**i*(3.2+2.*j),-1.19*j,11.4+j*1.96])
                q1=(p1+end1)*.5-EAST*2.
                tooth(g,p1,q1,end1,r*.55,seed=i*.831+j,sides=18,rings=16,c0=.94)
    w.save(g,'bone')
def shipping(w):
    rng=rnd_key(w.sc,3)
    if w.sc==3:
        moor(w,[6.23,171.],1.223,19.87,1,.326,311)
        moor(w,[-39.,153.],.543,14.43,3,.15,485)
        moor(w,[97.,281.],-2.407,13.3,1,.738,42)
        moor(w,[-68.,229.],-.314,12.51,1,.774,174)
    else:
        moor(w,[16.,226.],2.867,18.886,1,.421,471)
        moor(w,[42.,261.],-.674,9.422,0,.296,321)
        moor(w,[-47.,148.],.831,12.983,3,.157,13)
        moor(w,[-74.,254.],-.421,21.222,1,.792,297)
    for j,x in enumerate([-66.,-56.,-42.,-30.,-17.,-12.,15.,23.,47.,64.,78.]):
        moor(w,[x,rng.uniform(101.,112.)],rng.uniform(-.8,2.),rng.uniform(6.8,11.2),[3,0,0,3][j%4],0.,401+j,1 if abs(x)<41. else 0)
    for j,x in enumerate([-381.,-316.,-246.,-178.,-131.,-84.,98.,173.,260.,323.]):
        moor(w,[x,rng.uniform(302.,661.)],rng.uniform(-2.,2.),rng.uniform(12.,23.),1,.71,491+j,0)
def build(sc):
    w=World(sc)
    mainrow(w,sc)
    if sc==4:mainrow(w,6,-103.3,88.27)
    outskirts(w);shore(w);fossil(w);shipping(w)
    sky=.072 if sc==3 else .008
    sun=[-.628,.413,.862] if sc==3 else [.541,.332,.942]
    w.write(sun=sun,sky=sky,shadow=[0.,-13.,34.,431.],near=[6.,5.,34.,178.],seaBox=[0.,116.,643.])
if __name__=='__main__':
    for j in sys.argv[1:]:build(int(j))

