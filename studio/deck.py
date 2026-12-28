"""Shipwright's details. Dimensions on the 11 m mould, then scaled with the hull."""
from surface import *
def outfitting(g,L,style,seed):
    rng=np.random.default_rng(round(abs(seed)*71.91+L*33.))
    s=L/11.
    large=style==2
    cargo=style in [2,3]
    beam=.195*11 if large else .172*11
    def point(u,b=1.,w=1.,h=0):
        dz=beam*.27*smooth(-.39,-.91,u) if large else .0
        return np.array([5.55*u,b*beam*(1.-u**2)**.79*(1.-.099*u)*w,beam*(.531+.14*u*u+.043*u**3)+dz+h])*s
    def box(x,y,z,w,d,h,m=WOOD,c=.89,angle=.0):
        g.box(V([x,y,z])*s,V([w,d,h])*s,m,c,angle,uvscale=1.93*s)
    def beam0(a,b,r=.024,m=ROPE,c='755135'):
        g.tube([V(a)*s,V(b)*s],r*s,m,c,5)
    def stay(a,b,r=.012):beam0(a,b,r,ROPE,'514233')
    def ring(p,x,y,r,t,m=ROPE,c='d1ae7a',nn=16):
        a=np.linspace(0,TAU,nn)[:,None]
        g.tube((p+r*(np.cos(a)*x+np.sin(a)*y))*s,t*s,m,c,5)
    # Oak risers and curved gunwale pickets with bronze caps.
    for b in [-1,1]:
        if style:
            height=.416 if large else .546
            fractions=np.linspace(-.926,.944,21 if large else 15)
            for y in [height,.487*height]:
                pts=V([point(u,b,.959,y) for u in fractions])
                g.tube(pts,(.035 if large else .026)*s,WOOD if large else ROPE,1.017 if large else 'dfc290',6)
            for i,u in enumerate(fractions):
                a=point(u,b,.96,-.033)
                z=point(u,b,.959,height)
                g.tube([a,z],(.037 if large else .023)*s,WOOD if large else IRON,1.073 if large else '8b7966',5)
                if i%4==0:g.ellipse(z,[.05*s]*3,GOLD,'deba83',N=3)
        else:
            for u in [-.71,-.436,-.11,.23,.51,.82]:
                g.tube([point(u,b,.993,-.139),point(u,b,.913,.051)],.049*s,WOOD,1.147,5)
    # Coiled line by the foredeck cleat.
    for k in range(3):ring(V([3.181,.437,1.133+.052*k]),EAST,NORTH,.221-k*.013,.029)
    box(3.174,.437,1.146,.123,.126,.418,IRON,'5a5049')
    box(3.174,.437,1.329,.064,.317,.064,IRON,'655441')
    if not style:
        box(-3.8,.15,1.18,.583,.711,.389,WOOD,1.198)
        box(-3.8,.15,1.392,.637,.749,.071,WOOD,.871)
        return
    # Foredeck hatch with a recessed brass-edged grating.
    z0=1.137 if large else 1.037
    box(1.392,.0,z0,1.371,1.351,.19,WOOD,1.17)
    box(1.392,.0,z0+.093,1.139,1.162,.057,IRON,'483c32')
    for j in range(7):box(.904+j*.164,.0,z0+.126,.043,1.123,.031,WOOD,1.271)
    for b in [-1.,1.]:
        for j in range(3):
            box(-2.833+j*.613,b*.977,1.382,.399,.057,.289,WINDOW,'324752')
            box(-2.833+j*.613,b*.995,1.535,.491,.076,.034,GOLD,'ba834b')
    # Helm stand with spoked wooden wheel.
    helm=V([-3.784,0.,2.177 if large else 1.638])
    box(*list(helm-[0.,0.,.278]),.173,.191,.761,WOOD,.814)
    ring(helm,EAST*0+NORTH,UP,.241,.024,WOOD,1.477)
    for q in np.arange(0.,pi,.25*pi):
        d=V([0.,cos(q),sin(q)])*.299
        beam0(helm-d,helm+d,.021,WOOD,1.216)
    if cargo:
        for j,(x,y) in enumerate([(-.629,1.216),(.183,-1.237),(-1.137,-1.234),(1.96,.991)]):
            z=z0-.046
            if j==3 and not large:continue
            box(x,y,z+.204,.486,.471,.559,WOOD,1.216,.14)
            for a in (.071,.383):box(x,y,z+a,.512,.492,.066,IRON,'5a4f42',.14)
    if large:
        # The high transom is given real windows, rudder cheeks and a balcony.
        box(-4.,0.,1.512,1.391,1.723,1.057,WOOD,.886)
        box(-4.11,0.,2.029,1.523,1.96,.161,WOOD,1.29)
        for j in range(4):
            box(-4.709,-.61+j*.407,1.74,.059,.284,.312,WINDOW,'77919a')
        for b in (-1,1):
            g.tube([point(u,b,1.036,-.29) for u in np.linspace(-.93,.951,26)],.038*s,GOLD,'cfac68',5)
            # Rope shrouds with ratlines spread from each mast head.
            for x,h in [(-3.23,6.27),(-.48,9.051),(2.61,7.4)]:
                head=V([x-.14,0.,.861*h])
                left=V([x-.669,1.433*b,1.38]);right=V([x+.366,1.433*b,1.38])
                for t in [.0,.333,.667,1.]:stay(left*(1.-t)+right*t,head,.017)
                for t in np.linspace(.05,.867,14):stay(left*(1-t)+head*t,right*(1-t)+head*t,.012)
        for x,h in [(-3.23,6.27),(-.48,9.051),(2.61,7.4)]:
            g.tube(V([[x-.14,0.,h*.765],[x-.14,0.,h*.804]])*s,[.227*s,.396*s],WOOD,1.228,12)
            ring(V([x-.14,0.,h*.804]),EAST,NORTH,.388,.026,GOLD,'e1ae61')
        stay([-3.4,0.,6.21],[-.52,0.,8.8])
        stay([-.564,0.,8.8],[2.563,0.,7.197])
    else:
        # Two additional tackles, the halyard and a cleat on the mast.
        stay([.251,.063,8.7],[.572,.193,1.318],.017)
        stay([.311,-.051,11.8],[.382,-.081,1.213],.013)
        for sy in [-1.,1.]:
            beam0([.347,.099*sy,1.324],[.393,.397*sy,1.443],.037,GOLD,'b08758')
            beam0([.48,.0,7.221],[.361,1.159*sy,7.273],.024,WOOD,1.118)
            stay([.361,1.159*sy,7.273],[.379,1.451*sy,1.288])
            stay([.361,1.159*sy,7.273],[.311,.0,12.191])
