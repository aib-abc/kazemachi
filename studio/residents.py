"""Animated adult harbour dwellers. Local +Y points forward and +Z points up.
The walk on the stone staircase uses a two-link knee solve and flat contacts
at each of the exact, measured treads used by lanes.paving.
"""
from surface import *
from lanes import grade,road
from ships import sailpose
PEOPLE=33
# Linen, long skirt or trousers, scarf, leather, hair, complexion, hat, basket.
wardrobe=[
 ('eee2be','25435b','ba4435','6b3c28','432823','d49770',1,0),
 ('e8d9bc','9e4933','2c5660','633727','522e21','cf8867',2,1),
 ('5a8795','393931','cb7836','754431','321913','ae7047',0,0),
 ('c68742','2c4c64','ba483b','492719','58372a','ba7958',3,0),
 ('f3e7d4','3a6872','d55636','974d25','432317','d19463',2,0),
 ('873828','353741','d9b169','6f4729','452919','ad714d',0,0)]
@lru_cache(8)
def tailor(key):
    linen,bottom,band,leather,hair,skin,hat,basket=wardrobe[key]
    dress=key in (1,4)
    sections=[]
    def part(j):
        g=Shape(str(j));sections.append((j,g));return g
    g=part('body')
    def layer(g,profile,color,pleat=.0,seed=0.,n=17):
        z,xr,yr,y=V(profile).T
        uv=coords(n+1,len(profile));a=uv[...,0]*TAU
        f=1.+pleat*(.66*np.cos(a*11.+seed+uv[...,1]*1.3)+.32*np.sin(a*17.+.32*uv[...,1]))
        pos=np.stack([np.cos(a)*f*xr[:,None],y[:,None]+np.sin(a)*f*yr[:,None],np.broadcast_to(z[:,None],a.shape)],-1)
        c=rgb(color)*((.917+.083*np.sin(6.*a+seed)+.05*f)[...,None])
        g.patch(pos,PEOPLE,c,uv)
    layer(g,[(.91,.097,.079,-.004),(.976,.112,.096,-.006),(1.015,.141,.105,0.),(1.056,.161,.136,.0),(1.125,.159,.12,.0),(1.264,.182,.137,.009),(1.361,.211,.13,.012),(1.404,.202,.112,.009),(1.451,.103,.077,.008),(1.453,.074,.06,.008)],linen,.067,2.3,24)
    layer(g,[(.831,.161,.112,-.009),(.9,.187,.145,-.012),(.948,.186,.146,-.012),(1.035,.163,.129,.0)],bottom,.047)
    layer(g,[(1.012,.168,.128,0.),(1.036,.172,.13,.0),(1.061,.162,.13,.0)],leather,.0)
    g.box([.0,.132,1.033],[.071,.013,.052],GOLD,'cc9957')
    if dress:
        layer(g,[(.351,.319,.297,-.02),(.394,.313,.278,-.026),(.476,.287,.255,-.02),(.817,.212,.181,-.019),(.936,.181,.143,-.009),(1.039,.151,.108,.0)],bottom,.091,1.2,32)
        layer(g,[(.381,.324,.296,-.024),(.411,.319,.289,-.025)],band,.082,1.2,32)
    else:
        # Folded waistcoat and cross-body shoulder strap.
        g.tube([[.142,-.012,1.436],[.099,-.104,1.38],[-.012,-.147,1.278],[-.133,-.089,1.121],[-.173,.009,1.048]],.026,PEOPLE,leather,6,up=NORTH)
        g.box([-.175,-.017,.972],[.12,.213,.172],WOOD,.831,.07,uvscale=.36)
        g.box([-.211,-.015,.999],[.087,.218,.064],PEOPLE,leather)
        g.ellipse([-.262,.0,.988],[.008,.019,.014],GOLD,'d6974c',N=4)
    g.tube([[0,.013,1.397],[0,.017,1.532]],[.082,.066],PEOPLE,skin,10,up=EAST)
    layer(g,[(1.357,.101,.113,.01),(1.427,.148,.086,.012),(1.462,.087,.091,.01),(1.482,.076,.078,.013)],band,.081,1.1)
    g.tube([[.0,-.078,1.421],[.073,-.131,1.36],[.149,-.126,1.317]], [.041,.044,.015],PEOPLE,band,6,up=EAST)
    h=part('head')
    layer(h,[(1.469,.046,.064,.059),(1.509,.072,.089,.044),(1.562,.089,.104,.031),(1.604,.094,.111,.026),(1.685,.085,.091,.026),(1.711,.016,.036,.026)],skin,.0,n=18)
    h.ellipse([0.,-.017,1.625],[.103,.112,.136],PEOPLE,hair,N=9,noise=.028)
    h.ellipse([0.,.132,1.574],[.021,.028,.038],PEOPLE,skin,N=5)
    for b in (-1.,1.):
        h.ellipse([.094*b,.016,1.567],[.015,.024,.033],PEOPLE,skin,N=5)
        h.ellipse([.039*b,.12,1.592],[.017,.009,.005],SOLID,'2e1f18',N=4)
        h.tube([[.022*b,.127,1.609],[.047*b,.119,1.612],[.069*b,.104,1.608]],[.004,.006,.002],PEOPLE,hair,6)
    h.tube([[-.025,.129,1.524],[.0,.137,1.52],[.025,.129,1.524]],.003,SOLID,'8b4432',5)
    if dress:
        h.ellipse([0.,-.11,1.566],[.086,.073,.087],PEOPLE,hair,N=8,noise=.042)
        h.ellipse([.045,-.142,1.595],[.047,.057,.036],PEOPLE,band,N=6)
    if hat in (1,2):
        w=.229 if dress else .192
        layer(h,[(1.621,w,.994*w,.011),(1.636,w*1.021,w,.011),(1.671,.124,.138,.013),(1.745,.11,.119,.015),(1.767,.092,.11,.019),(1.76,.009,.011,.016)],'e3b574',.022,n=26)
        layer(h,[(1.662,.137,.146,.014),(1.692,.126,.139,.015)],band,.013,n=24)
    elif hat==3:
        h.ellipse([0.,.016,1.665],[.116,.13,.106],PEOPLE,band,N=9,noise=.026)
        h.ellipse([0,.113,1.627],[.124,.094,.013],PEOPLE,leather,N=6)
    for k in [-1,1]:
        hip=V([.093*k,.0,.885])
        leg=part('leg%d'%k)
        leg.tube([hip+UP*v for v in (.047,-.084,-.201,-.31,-.398,-.467)],[.081,.092,.091,.083,.073,.061],PEOPLE,bottom,12,up=EAST,rough=.058)
        shin=part('shin%d'%k)
        shin.tube([hip+UP*v for v in (-.431,-.47,-.529,-.586,-.684,-.72)],[.063,.077,.076,.081,.063,.057],PEOPLE,bottom,12,up=EAST,rough=.047)
        shin.tube([hip+UP*v for v in (-.609,-.626,-.652,-.732,-.816,-.879)],[.078,.074,.061,.048,.046,.044],PEOPLE,leather,11,up=EAST)
        boot=part('foot%d'%k)
        boot.ellipse([.093*k,.049,.062],[.061,.141,.057],PEOPLE,leather,N=6)
        boot.ellipse([.093*k,.049,.026],[.063,.145,.024],SOLID,'3e2920',N=6)
        arm=part('arm%d'%k)
        carrier=basket and k==1
        arm.tube([[.172*k,.014,1.389],[.201*k,.006,1.344],[.214*k,.0,1.284],[.229*k,-.009,1.161],[.24*k,-.004,1.107],[.239*k,-.003,1.079]],[.063,.082,.083,.069,.078,.057],PEOPLE,linen,12,up=EAST,rough=.078)
        hand=V([k*(.364 if carrier else .269),.193 if carrier else .074,.903 if carrier else .827])
        arm.tube([[.24*k,-.005,1.106],[.251*k,.021,1.019],hand+[.0,-.01,.037],hand],[.049,.056,.031,.039],PEOPLE,skin,10,up=EAST)
        arm.ellipse(hand,[.037,.047,.067],PEOPLE,skin,N=6)
        for s in (-1.,1.):arm.ellipse(hand+[s*.019,.0,-.048],[.016,.032,.045],PEOPLE,skin,N=4)
        if carrier:
            p=hand+V([.056,.0,-.269])
            a=np.linspace(0.,pi,19)[:,None]
            arm.tube(p+[0.,.0,.108]+.181*np.cos(a)*NORTH+.192*np.sin(a)*UP,.014,ROPE,'d6a567',6,up=EAST)
            arm.tube([p-.09*UP,p,p+.127*UP],[.112,.166,.191],WOOD,1.228,18,up=EAST)
            for j in range(5):
                z=-.059+j*.045
                q=np.linspace(0.,TAU,21)[:,None]
                arm.tube(p+z*UP+(.149+.314*z)*(np.cos(q)*EAST+np.sin(q)*NORTH),.009,ROPE,'cd9764',5)
            for j in range(7):
                arm.ellipse(p+V([cos(j*2.4)*.092,sin(j*2.4)*.101,.121+.041*sin(j)]),[.06]*3,SOLID,['d65431','ffbc23','58722b'][j%3],5)
    return [(j,g.finish()) for j,g in sections]

def body(key,s,step=.0,grade=.0):
    """s increases by one on each tread. s=2 is the next left strike."""
    g=Shape()
    walk=step>.0
    h=pi*s
    swing=sin(h+.21)
    basket=wardrobe[key][-1]
    drop=.019*cos(h*2.)+.015 if walk else .018+.006*sin(h*2.)
    hip=V([.036*swing if walk else .011*cos(h),.0,(.914 if walk else .987)-drop])
    roll=.046*swing if walk else .027*cos(h)
    twist=.103*cos(h) if walk else .061*sin(h)
    bodyR=rotation(twist)@around(NORTH,roll)@around(EAST,(-.052 if walk else .019)+.017*sin(h))
    pivot=V([0.,0.,.885])
    xyz=hip-bodyR@pivot
    neck=V([0.,.0,1.451])
    headR=bodyR@rotation(.079*sin(h+.312) if walk else .261*sin(h+.631))@around(EAST,.027*cos(h+.376))
    at={'body':(xyz,bodyR),'head':(xyz+bodyR@neck-headR@neck,headR)}
    for k in [-1,1]:
        rel=(s+(1. if k==1 else 0.))%2.
        f=float(smooth(1.,1.993,rel)) if walk else .0
        lift=.178*sin(f*pi) if walk else .0
        advance=(.5+2.*f-rel)*step
        hip0=V([.093*k,.0,.885])
        knee0=hip0-UP*.461
        ankle0=V([.093*k,.0,.088])
        if not walk:advance=.072*k
        ankle=V([.102*k,advance,.088+lift-advance*grade])
        root=hip+V([.091*k,.035*k*cos(h) if walk else 0.,0.])
        forward=unit(ankle-root)
        n=unit(np.cross(forward,EAST))*-1.
        a,b=.461,.436
        length=float(len3(root-ankle)[0])
        reach=(length**2+a*a-b*b)/(2.*length)
        knee=root+forward*reach+n*sqrt(max(.0,a*a-reach*reach))
        u=knee-root;v=ankle-knee
        A=around(EAST,atan2(u[1],-u[2]))@around(NORTH,-asinclamp(u[0]/a))
        B=around(EAST,atan2(v[1],-v[2]))@around(NORTH,-asinclamp(v[0]/b))
        C=rotation(-k*.087)@around(EAST,-.371*sin(f*pi))
        at['leg%d'%k]=root-A@hip0,A
        at['shin%d'%k]=knee-B@knee0,B
        at['foot%d'%k]=ankle-C@ankle0,C
        angle=k*.413*cos(h) if walk else .097*sin(h+.67*k)
        if k==1 and basket:angle*=.346
        arm=bodyR@around(EAST,angle)
        shoulder=V([.171*k,.009,1.376])
        at['arm%d'%k]=xyz+bodyR@shoulder-arm@shoulder,arm
    for j,geo in tailor(key):
        org,axes=at[j]
        g.copy(geo,org,axes)
    return g.finish()
def asinclamp(x):return math.asin(max(-1.,min(1.,float(x))))
@lru_cache(148)
def cached(key,phase,stair):
    delta=(92.8+142.)/round((92.8+142.)/.512)
    a,b=body(key,phase*(2./32.),delta if stair else .0,.337 if stair==3 else (.319 if stair==4 else 0.))
    return a,b
def motion(key,p,stair=0):
    k=(p%2)*16.
    a,b=cached(key,int(k)%32,stair)
    c,_=cached(key,(int(k)+1)%32,stair)
    w=float(k-int(k))
    d=a.copy()
    d[:,:6]=a[:,:6]+(c[:,:6]-a[:,:6])*w
    return d,b
# id, step address at the start of the take, offset from crown, period, start, last step
WALKERS={3:[(4,369,-2.46,.632,6.7,446)],4:[(1,361,-2.747,.61,8.21,446),(0,366,-1.496,.631,8.03,447)]}
# Scene anchors on stepped ground and quays
QUAY={1:[(3,(-40.54,159.65,5.179),2.73),(4,(-41.493,159.613,5.179),3.713),(2,(-6.4,240.25,26.5466),.19),(4,(5.895,248.29,29.6295),1.31),(0,(3.041,247.68,29.6295),-1.67),
         (3,(-4.83,250.65,29.6295),1.53),(1,(5.18,257.2,31.4985),-.78),(2,(-2.34,258.22,31.4985),-.33)],
      2:[],3:[(1,(11.71,100.6,1.22),1.861),(2,(-38.,98.,1.218),1.43),(3,(49.46,99.17,1.218),2.14)],
      4:[(5,(11.63,99.,1.218),.8),(0,(-21.14,100.,1.218),-.81),(4,(48.45,99.4,1.218),1.789)]}
for j in (-3,-1,1,3):
    x=j*21.+1.8*sin(j*.641)
    y=162.+.00104*x*x+sin(.084*x+1.391+j)*2.319
    QUAY[1].append((abs(j+2)%6,(x+3.78,y-20.431,.963),.681*j))
for j in (1,4,7,10,13,16,19,22):
    xedge=-64.6-2.61*sin(j*.659)+13.1*(1.-smooth(0.,8.,j))+5.*smooth(16.,23.,j)
    y=-59.+j*13.213+sin(j*.68+4*.83)*.766
    QUAY[2].append(((j//3+1)%6,(xedge+4.373,y-1.61,1.494),-1.671+.471*sin(j)))
# Local placement in units of the 11-metre shipwright's mould.
CREW={1:[(2,0,-.177,-1.271,-1.41),(3,2,-.178,1.313,-1.806),(4,3,1.13,-.979,-1.5),(8,3,-1.937,1.337,-1.08)],
      2:[(19,2,-.11,-1.139,-1.22),(24,0,1.24,1.131,-1.57)],
      3:[(0,0,-.036,-1.18,-1.626),(0,3,1.777,-1.095,-1.561),(1,2,-1.71,1.18,-1.456),(2,4,-.171,-1.31,-1.771)],
      4:[(0,2,.079,-1.137,-1.54),(0,4,1.47,-.947,-1.315),(3,0,-.081,1.123,-1.633)],
      5:[(0,2,-1.87,1.201,.713),(0,0,.86,1.141,-1.73),(0,3,1.49,-1.324,-1.014),(0,5,-2.472,-1.242,-1.733),
         (1,2,.92,-1.332,-1.52),(5,0,.89,-1.319,-1.33)]}
def procession(key,sc,index,t):
    k,i0,offset,dur,begin,i1=WALKERS[sc][index]
    dist=(92.8+142.)/round((92.8+142.)/.512)
    q=(t-begin)/dur
    s=max(.0,min(i1-i0,q))
    y=-142.+(i0+s)*dist
    x=float(road(sc,y))+offset
    # Keep to the west of the camera as the pair nears the water.
    r=.0
    if sc==4:
        def along(d):
            base=(-2.181 if index==0 else -1.574)
            v=float(smooth(53.,61.,d)*smooth(71.24,64.03,d))
            return base+v*(1.768 if index==0 else 2.431)+.13*float(road(sc,d))
        x=along(y)
        r=-math.atan((along(y+.27)-along(y-.27))/.54)
    z=grade(y,sc)
    return V([x,y,z]),rotation(r),s
def placement(sc,t,cfg):
    for j,it in enumerate(WALKERS.get(sc,[])):
        key=it[0]
        pos,R,phase=procession(key,sc,j,t)
        yield 'Wayfarer%d'%j,key,pos,R,phase,sc
    for j,(key,p,a) in enumerate(QUAY.get(sc,[])):
        yield 'Resident%02d'%j,key,V(p),rotation(a),(.22+.043*(j%4))*t+j*.29,0
    for j,(ship,key,x,y,angle) in enumerate(CREW[sc]):
        spec=cfg['moorings'][ship]
        c,r=sailpose(spec,t)
        s=spec[3]/11.
        beam=2.145 if spec[4]==2 else 1.892
        u=x/5.55
        h=beam*(.51*.951+.143*u*u*.951+.043*u**3)
        if spec[4]==2:h+=beam*.27*float(smooth(-.39,-.91,u))*.951
        pos=c+r@(V([x,y,h-.014])*s)
        yield 'Crew%02d'%j,key,pos,r@rotation(angle),t*(.33+.077*(j%3))+j*.37,0
def occupants(cast,sc,t):
    contacts=[]
    for name,key,pos,r,phase,flight in placement(sc,t,cast.parent.cfg):
        if flight:
            delta=(92.8+142.)/round((92.8+142.)/.512)
            for k in [-1,1]:
                clock=(phase+(1 if k==1 else 0))%2
                u=float(smooth(1.,1.993,clock))
                move=(.5+2.*u-clock)*delta
                off=V([.102*k,move+.049,.178*sin(u*pi)-move*(.337 if sc==3 else .319)])
                contacts.append(pos+r@off)
        cast.show(name,motion(key,phase,flight),pos,r)
    if contacts:
        while len(contacts)<4:contacts.append(V([0.,0.,-51.]))
        cast.parent.ob['contact'].write(np.asarray(contacts,'f4').tobytes())

