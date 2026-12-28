"""Airborne bougainvillea bracts and sea mist. Material coordinates on each
cup move with the petal. Thin bracts roll and yaw about their own stems."""
from surface import *
# Flower origin, first release time, duration, total, velocity, radii, palette.
BLOOM={
1:[((-45.,161.5,19.3),28.,3.32,36,(1.338,-.79,-.89),(1.24,1.83,1.381),0)],
3:[((-7.43,-21.6,44.31),15.48,3.15,32,(1.37,-.171,-.71),(.46,.97,1.37),0),
   ((-3.62,13.39,35.51),18.34,6.16,63,(1.08,-.472,-.957),(.669,1.681,1.192),0),
   ((-3.22,16.06,32.37),21.48,3.91,49,(1.194,.68,-.764),(.841,1.819,1.497),0),
   ((3.28,33.4,25.724),25.74,3.71,21,(-.934,-.48,-.667),(.412,1.686,.719),2)],
4:[((43.4,46.3,21.67),13.93,3.36,29,(-1.12,.54,-.912),(.74,2.173,1.086),1),
   ((-3.48,-4.3,39.726),31.5,4.46,43,(1.04,-.442,-.952),(.685,.789,1.452),0),
   ((-3.36,4.99,36.696),31.31,5.73,74,(.873,-.702,-.827),(.741,1.972,.981),1),
   ((-3.02,8.11,34.74),33.87,3.91,51,(1.217,.984,-.756),(.641,1.694,1.151),1),
   ((3.21,42.,21.363),38.49,3.16,37,(-1.48,-.541,-.746),(.713,1.671,1.244),1)]}
@lru_cache(16)
def cup(sc,j):
    pt,start,duration,num,wind,cloud,kind=BLOOM[sc][j]
    rng=np.random.default_rng(4301*sc+j*151)
    age0=start+rng.uniform(0.,duration,num)
    phase=rng.uniform(0,TAU,num)
    freq=rng.uniform(1.86,3.239,num)
    life=rng.uniform(3.67,4.841,num)
    born=V(pt)+rng.uniform(-1.,1.,(num,3))*V(cloud)
    vel=V(wind)*rng.uniform(.766,1.257,(num,3))
    radius=rng.uniform(.043,.103,num)
    tones=[['ee627c','d92b80','ff87be','ca4264','f2b0bd','f57fac'],['ad69e2','e78df7','e4b4fd','d874c1','9857c6','ce6e99'],['b19143','739532','a38c2b','acb583','baa62b','bf7537']][kind]
    hues=np.array([rgb(rng.choice(tones)) for i in range(num)])
    g=Shape()
    st=coords(6,8);u=st[...,0]-.5;v=st[...,1]
    w=(np.sin(pi*(.016+v*.948))**.731)*(.586+.317*v)
    scale=(.861+.294*v-.118*np.abs(u))[...,None]
    xyz=np.stack([(v-.494)*1.22,u*w,.44*u**2+.107*np.cos(5.417*v)+.17*u*v],-1)
    g.patch(xyz,PETAL,scale,uv=st)
    verts,f=g.finish()
    a=np.repeat(verts[None],num,0)
    a[:,:,8:11]*=hues[:,None]
    indices=(np.arange(num,dtype='i4')[:,None,None]*len(verts)+f[None]).reshape(-1,3)
    return age0,phase,freq,life,born,vel,radius,a,indices
def drift(sc,j,t):
    age0,phase,freq,life,born,vel,radius,a,indices=cup(sc,j)
    k=t-age0
    m=k*freq+phase
    s=smooth(.0,.311,k)*smooth(.0,.47,life-k)*radius
    d=born+vel*k[:,None]+np.stack([.217*np.cos(m),.286*np.sin(m*.774),.199*np.sin(m)-.043*k*k],1)
    yaw=m*.572+.683*np.sin(1.71*m)
    pitch=.91*np.sin(m*.81)+phase
    roll=1.461*np.cos(1.46*m+phase)
    fwd=np.stack([np.cos(pitch)*np.cos(yaw),np.cos(pitch)*np.sin(yaw),np.sin(pitch)],1)
    side=np.stack([-np.sin(yaw),np.cos(yaw),np.zeros_like(yaw)],1)
    up=np.cross(fwd,side)
    v=side*np.cos(roll[:,None])+up*np.sin(roll[:,None])
    r=np.stack([fwd,v,np.cross(fwd,v)],1).astype('f4')
    b=a.copy()
    b[:,:,:3]=a[:,:,:3]@r*s[:,None,None]+d[:,None,:]
    b[:,:,3:6]=a[:,:,3:6]@r
    return b.reshape(-1,16),indices
def breeze(cast,sc,t):
    for j,(_,start,duration,*_) in enumerate(BLOOM.get(sc,())):
        if start<t<start+duration+4.85:cast.show('Breeze%02d'%j,drift(sc,j,t))
