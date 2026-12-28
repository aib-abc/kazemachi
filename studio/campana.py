"""Swinging bronze tide bell. Independent clapper and yoke, north axle."""
from surface import *
AXLE=V([-1.232,224.32,59.187])
# First heavy impact, the answer, and the distant echo after the turn.
BELL_TIMES=(39.375,40.772,49.468)
def structure(g):
    p=AXLE-V([0.,223.,26.74])
    for sign in [-1.,1.]:
        a=p+sign*NORTH*2.233
        g.box(a+UP*.861,[.307,.42,2.277],WOOD,.883,uvscale=.93)
        g.box(a- UP*.026,[.397,.51,.447],IRON,'393023')
        for i in (-1.,1.):
            g.beam(a+EAST*i*.18+UP*.17,a+EAST*i*1.68+UP*1.97,.172,.195,WOOD,.98)
            g.tube([a+EAST*i*.186,a+EAST*i*.246],.075,GOLD,'fcb95e',12,up=NORTH)
        g.box(a+UP*1.741,[5.464,.392,.533],WOOD,1.13,uvscale=1.738)
    for x in [-5.071,5.071]:
        for k in [-1.,1.]:
            end=V([x,k*2.981,24.832])
            g.tube([end,end+UP*1.13],.076,IRON,'332921',9,up=NORTH)
        for h in [.347,.912]:
            g.tube([[x,-3.,24.832+h],[x,3.,24.832+h]],.048,IRON,'332921',9)
        for a in np.arange(-2.78,2.81,.431):
            g.tube([[x,a,24.813],[x,a,25.76]],.032,IRON,'332921',7,up=EAST)
    return AXLE.copy()
@lru_cache(1)
def ironwork():
    g=Shape('潮钟 · 海百合纹钟身')
    bronze='ca9651';hot='ffdf91';dark='774126'
    heights=[.0,-.212,-.36,-.46,-.512,-.56,-.59,-.639,-.7,-.862,-1.031,-1.297,-1.638,-2.19,-2.371,-2.5,-2.724,-2.816,-2.903,-2.966,-3.031,-3.125,-3.178,-3.163,-3.009,-2.827,-2.64,-2.383,-1.731,-.971,-.846,-.776,-.753]
    radii=[.05,.196,.228,.451,.513,.582,.61,.65,.714,.772,.798,.821,.843,.919,.949,1.019,1.202,1.338,1.395,1.371,1.322,1.343,1.315,1.188,1.123,1.046,.936,.853,.722,.677,.604,.37,.047]
    tier=V([1,.92,1.,1.,.97,.92,.853,.913,.967,1.,1.14,1.16,1.11,.973,.96,1.,.93,1.049,.889,.987,1.23,1.18,1.26,.821,.761,.676,.776,.764,.719,.653,.632,.551,.477])
    uv=coords(97,len(heights))
    a=uv[...,0]*TAU
    x=V(radii)[:,None]*np.cos(a);y=V(radii)[:,None]*np.sin(a)
    g.patch(np.stack([x,y,np.broadcast_to(V(heights)[:,None],x.shape)],2),GOLD,rgb(bronze)*tier[:,None,None],uv)
    def circle(z,r,t,c=hot,amp=0.,lobe=0,offset=0.,n=101):
        a=np.linspace(0.,TAU,n)
        wave=np.cos(a*lobe+offset)
        rr=r-.099*amp*wave
        g.tube(np.stack([np.cos(a)*rr,np.sin(a)*rr,amp*wave+z],1),t,GOLD,c,8,up=UP)
    for h,r,t in [(-.972,.788,.031),(-1.046,.806,.018),(-1.196,.821,.026),(-1.766,.869,.014),(-2.183,.924,.031),(-2.238,.932,.019),(-2.514,1.022,.014),(-2.902,1.391,.034),(-3.121,1.342,.027)]:
        circle(h,r,t)
    for i in (0,1):circle(-1.96,.909,.023,'f4ca7b',.138,13,i*pi,234)
    for i in range(26):
        q=i/26*TAU
        r=V([cos(q),sin(q),0.])
        g.ellipse(r*.94-UP*2.356,[.049,.049,.046],GOLD,hot,N=4)
        if i%2:continue
        side=unit(np.cross(UP,r))
        a=np.linspace(-1.,1.,24)
        for sign in (-1.,1.):
            d=.11*np.sin(a*pi)*np.cos(.5*a*pi)*sign+.046*sign
            w=r[None]*(.852-.029*a[:,None])+side[None]*d[:,None]+UP[None]*(-1.48+.267*a[:,None])
            g.tube(w,.014,GOLD,'e6b56b',7,up=side)
        g.ellipse(r*.865-UP*1.49,[.054,.054,.107],GOLD,'fac674',N=5)
    g.tube([NORTH*-2.381,NORTH*2.381],.126,IRON,'392624',16)
    g.box([0.,0.,0.],[1.947,.697,.429],WOOD,1.037,uvscale=1.349)
    for i in [-1.,1.]:
        for j in [-.32,.32]:
            g.box([i*.332,j,-.19],[.313,.063,.571],IRON,'463523')
        g.box([i*.607,.0,.0],[.126,.741,.472],GOLD,'dfa956')
    a=Shape('潮钟 · 钟舌')
    a.tube([UP*i for i in [-.626,-.844,-1.681,-2.583,-2.916,-3.137,-3.248]],[.147,.087,.057,.078,.091,.082,.043],IRON,'874321',16,up=EAST)
    a.ellipse(UP*-3.045,[.227,.227,.313],GOLD,'b67435',N=14)
    a.tube([-UP*3.11,-UP*3.407],[.083,.121],GOLD,'b06131',16,up=EAST)
    return g.finish(),a.finish()
def pendulum(t):
    # A half period is 1.397s for an effective length of 1.94 m.
    dt=t-BELL_TIMES[0]
    k=pi/1.397
    am=.024+.226*math.exp(-.186*(dt-.36)**2)+.121*math.exp(-.247*(t-BELL_TIMES[2])**2)
    v=k*dt
    beta=am*cos(v)
    contact=-.319*math.tanh(1.72*cos(v+.033))*min(1.,am*7.22)
    return around(NORTH,beta),around(NORTH,beta+contact)
def bells(cast,t):
    for j,(piece,r) in enumerate(zip(ironwork(),pendulum(t))):
        cast.show('Toll%d'%j,piece,AXLE,r)
