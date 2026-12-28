"""Sculpted first arch for the water-level perspective. Dimensions in metres.
The table below follows the inner edge of the vault. The surrounding fossil is
a three-dimensional continuation to both shores. Every vertebra has a distinct
saddle, spines, striated junctions, a thick neural arch and costal processes.
"""
import numpy as np,math,sys
from pathlib import Path
from scipy.interpolate import CubicSpline
from surface import *
from ivory import tooth
ROOT=Path(__file__).resolve().parent
# West cliff, visible underside, crest, and contact with the eastern cliff.
LINE=[(-25.9,-11.5,-11.,8.36),(-26.,-11.1,2.41,8.72),(-24.795,-10.88,12.5,8.8),
      (-22.822,-10.,19.989,8.63),(-21.461,-7.1,26.39,8.81),(-18.26,-5.,32.75,8.5),
      (-15.23,-2.74,37.268,7.43),(-9.22,.93,43.148,6.32),(-3.49,3.,45.65,5.45),
      (1.17,4.,46.63,4.93),(7.76,6.,47.064,4.22),(12.97,8.,45.125,3.81),
      (16.24,9.12,43.08,3.45),(21.74,11.2,35.7,3.73),(24.27,11.6,24.11,4.35),
      (25.42,11.88,11.35,4.91),(25.86,12.51,-9.,5.15)]
def backbone():
    pts=V(LINE)
    lengths=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts[:,:3],axis=0),axis=1))]
    fn=CubicSpline(lengths,pts,axis=0,bc_type='natural')
    def axes(a):
        p=fn(a);w=p[...,3,None]
        t=unit(fn(a,1)[...,:3])
        n=unit(np.cross(t,NORTH))
        b=unit(np.cross(n,t))
        return p[...,:3]+n*w,t,n,b,w
    return axes,lengths[-1]
def lamina(g,a,b,c,ref,width,height,col,seed,repeat=1.0,rings=19,div=23,blunt=.116):
    # Anisotropic section. The broad leading edge is radiused, the trailing
    # edge is planed down to a knife ridge. The root thickens into a buttress.
    uv=coords(div+1,rings+1)
    z=uv[...,1]
    theta=uv[...,0]*TAU
    q=z[...,None]
    line=a*(1.-q)**2+2.*b*q*(1.-q)+c*q**2
    t=unit((b-a)*(1.-q)+(c-b)*q)
    i=unit(np.cross(t,ref))
    j=unit(np.cross(i,t))
    f=np.interp(z,[0.,.12,.26,.5,.63,.81,.9,.97,.997,1.],[1.,1.063,.87,.619,.544,.367,.32,.29,blunt,.003])
    noise=wobbly(np.cos(theta)*1.31+z*3.7,np.sin(theta)*2.14-z*1.24,seed,3)
    r=f*(1.+.086*noise+.049*np.cos(theta*5.+z*6.11+seed))
    u=np.cos(theta)
    x=np.sign(u)*np.abs(u)**.765
    v=np.sin(theta)
    y=np.sign(v)*np.abs(v)**.73
    p=line+i*(width*r*x)[...,None]+j*(height*r*y*(1.-.27*x))[...,None]
    tone=(.76+.28*smooth(0.,.41,z)+.069*noise-.037*np.sin(theta*5.+z*1.75))[...,None]
    uv[...,0]*=repeat;uv[...,1]*=repeat
    g.patch(p[:,::-1],BONE,(tone*col)[:,::-1],uv[:,::-1],smooth_norm=.54)

def portal():
    rng=np.random.default_rng(7396821)
    r=rng.uniform
    g=Shape('骨拱 · 石化的海龙椎弓')
    axes,span=backbone()
    u=-2.
    joints=[]
    while u<span+1.:
        joints.append(u)
        w=float(axes(u)[-1][0])
        u+=r(.794,1.117)*w
    joints=np.array(joints)
    # Cross section is almost cylindrical underneath. A raised band circles
    # each saddle, with worn notches running into the tip of the next blade.
    uv=coords(137,1127)
    l=uv[...,1]*span
    p,t,n,b,w=axes(l)
    w=w[:,:,0]
    angle=uv[...,0]*TAU
    k=np.cos(angle)
    q=np.sin(angle)
    grain=wobbly(l*.341+.87*k,q*3.19+k*1.81,18.91,3)
    ripple=wobbly(l*1.047+q*1.2,q*4.151+k*5.813,19.767,3)
    where=np.interp(l,joints,np.arange(len(joints)))
    v=where+.058*grain+.116*q-.091*k
    phase=np.cos(TAU*v)
    pad=smooth(-.85,-.19,k)
    profile=.929+.025*grain+.012*ripple+.017*np.cos(3.*angle+l*.559)
    profile+=pad*(.107*phase+.057*np.cos(2.*TAU*v)+.037*ripple)
    profile-=.019*np.exp(-((phase+1.)/.031)**2)
    profile+=.024*(1.-pad)*phase
    h=profile*w
    points=p+n*(k*h)[...,None]-b*(q*h*.927)[...,None]
    shade=(.976+.032*grain+.031*ripple+.071*pad*phase-.151*np.exp(-((phase+1.)/.039)**2))[...,None]
    shade*=np.ones_like(shade)
    uv[...,0]*=5.9;uv[...,1]*=18.
    g.patch(points,BONE,V([1.061,1.023,.983])*shade,uv,smooth_norm=.377)
    # Individual dorsal blades, bridge-like flanges and webs. The processes
    # splay toward the cliffs; none pierce the central part of the aperture.
    for index,a in enumerate(joints):
        p,t,n,b,width=axes(a)
        w=float(width[0]);seed=index*2.813+.751
        ring=V([1.07,1.033,.997])*r(.933,1.039)
        growth=unit(n*r(.81,1.07)+t*r(-.431,.12)+b*r(-.175,.193))
        root=p+n*w*.741
        h=w*r(2.06,3.63)
        if index%5==0:h*=.62
        neck=root+growth*h*.36+t*w*r(-.29,.22)
        cap=root+growth*h*.886+t*w*r(-.24,.38)
        lamina(g,root-n*w*.31,neck,cap,b,w*.515,w*.38,ring,seed,rings=31,div=35)
        for sign in [-1,1]:
            side=sign*b
            a0=p+side*w*.538+n*w*.438
            end=a0+n*w*r(.69,1.93)+side*w*r(.371,.796)+t*w*r(-.4,.29)
            mid=a0+side*w*.55+n*w*r(.43,.61)
            lamina(g,a0,mid,end,t,w*.289,w*.431,ring*r(.884,1.051),seed+1.76*sign,rings=25,div=28)
            # Costal plates rise above rather than hanging below the arch.
            p0=p+n*w*r(-.073,.219)+side*w*.466-t*w*.293
            p1=p+side*w*r(1.07,1.361)+n*w*r(.161,.373)+t*w*.216
            p2=p+side*w*r(1.17,1.478)+n*w*r(.141,.582)+t*w*r(.75,1.267)
            lamina(g,p0,p1,p2,n,w*.52,w*.267,ring,seed+.56,rings=22,div=28,blunt=.215)
            origin=p+n*w*.092+side*w*.657
            elbow=p+side*w*1.03+n*w*.178
            tip=p+side*w*.913+n*w*.758-t*w*.732
            lamina(g,origin,elbow,tip,t,w*.349,w*.209,ring,seed+1.49,rings=16,div=22)
            # Fine relief along the side of each bone. The curvature of the
            # ridges is independent of the axial segmentation.
            for j in range(7):
                a1=p+side*w*r(.68,.92)+n*w*r(-.32,.317)+t*w*r(-.31,.18)
                d=w*side*r(.091,.289)+w*n*r(.21,.836)+w*t*r(.247,.734)
                z=np.linspace(0.,1.,16)
                ridge=a1+d*z[:,None]+w*(.082*np.sin(z*pi))[:,None]*side
                rr=w*np.interp(z,[0,.38,.73,1],[.143,.126,.093,.017])*r(.324,1.01)
                g.tube(ridge,rr,BONE,ring*r(.83,1.034),10,rough=.11,up=NORTH)
        # A tilted neural spine standing to the left of the longest one.
        if rng.random()>.21:
            d=root+n*w*r(.92,1.81)-t*w*r(.43,.992)+b*w*r(-.318,.35)
            tooth(g,root,root+n*w*.53-t*w*r(.33,.728),d,w*.423,sides=19,rings=15,seed=seed+.08,c0=ring,oval=.741)
    return g
def profile(v):
    import cabinet
    e,R,V=cabinet.view(1);Q=(v[:,:3]-e)@R
    k=1456./(2*np.tan(np.deg2rad(V)*.5))
    x=Q[:,0]*k/Q[:,2]+408
    y=728-Q[:,1]*k/Q[:,2]
    out=[]
    for u,want in [(119,571),(160,475),(230,382),(285,322),(382,259),(469,238),(537,234),(630,247),(697,283),(739,318)]:
        ok=y[(abs(x-u)<2.63)&(y<800)]
        out.append((u,int(round(ok.max()))-want if len(ok) else -1000))
    return out
def sample():
    original=ROOT/'work/area1/cabinet/view1_0.npz'
    with np.load(original) as g:
        print('Initial upper crest difference in reference pixels',profile(g['v']))
    g=portal()
    v,f=g.finish()
    print('Vault',len(v),len(f),v[:,:3].min(0),v[:,:3].max(0),profile(v))
    assert np.isfinite(v).all() and f.min()==0 and f.max()<len(v)
    np.savez_compressed(ROOT/'work'/'tallvault.npz',v=v,f=f)
if __name__=='__main__':sample()
