"""High-fidelity motion sampling and the radial surface shared by both flights."""
import math,numpy as np
import render
def strata(n):
    # Deterministic rank-1 lattice, scored for pairs of projections, the full
    # three-dimensional distance, and uniformity after shutter integration.
    import math
    i=np.arange(1,n//2+1)
    steps=[q for q in range(1,n) if math.gcd(q,n)==1]
    def wrap(x):
        a=x%n
        return np.minimum(a,n-a)
    best=0.;choice=None
    for m in steps:
        x=wrap(m*i)
        for k in steps:
            y=wrap(k*i)
            pairs=np.minimum(np.minimum(x*x+y*y,x*x+i*i),y*y+i*i)
            w=math.sqrt(float(np.min(x*x+y*y+i*i)))
            u=math.sqrt(float(np.min(x*x+y*y)))
            a=math.sqrt(float(np.min(pairs)))
            val=w+.681*u+.552*a
            if val>best:choice=(m,k);best=val
    order=np.arange(n)-(n//2)
    return np.stack([((order*q+n//2)%n+.5)/n-.5 for q in choice],1)
class OceanGrid:
    full_exposure=True
    def init_ocean(self):
        # Keep the largest steps outside the capillary-wave domain. An
        # exponential skirt still extends over 20 km beyond the camera.
        if self.w<850:return super().init_ocean()
        r=np.concatenate([np.linspace(.009,.68,44,endpoint=False),
                          np.linspace(.68,10.,266,endpoint=False),
                          np.geomspace(10.,43.,344,endpoint=False),
                          np.geomspace(43.,128.,218,endpoint=False),
                          np.geomspace(128.,377.,141,endpoint=False),
                          np.geomspace(377.,20841.,111)])[:,None]
        na=1153
        phi=np.linspace(0.,math.tau,na)[None]
        xy=np.stack([r*np.cos(phi),r*np.sin(phi)],-1).astype('f4')
        self.waterv=self.ctx.buffer(xy.tobytes())
        self.wateri=self.ctx.buffer(render.grid(na,len(r)).tobytes())
        self.water=self.ctx.vertex_array(self.sea,[(self.waterv,'2f','planar')],self.wateri)
