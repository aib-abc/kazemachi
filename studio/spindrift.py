"""Sea spray released from actual triangles intersecting the mean water level.
Every source is in metres. Small droplet flight and luminous airborne dust are
evaluated with the analytic clock in object.vert, shared by the mirror pass.
"""
from surface import *
from trajectory import route
import cv2
cv2.setNumThreads(2)
from scipy.spatial import cKDTree
UNIT=V([[-1,0,0],[1,0,0],[0,-1,0],[0,1,0],[0,0,-1],[0,0,1]])
POLYS=np.array([[0,2,5],[2,1,5],[1,3,5],[3,0,5],[2,0,4],[1,2,4],[3,1,4],[0,3,4]],'i4')
def emit(g,p,vel,rand,c,m,st):
    n=len(p)
    a=np.zeros((n,6,16),'f4')
    a[:,:,:3]=p[:,None,:];a[:,:,3:6]=UNIT[None]
    a[:,:,6:8]=st[:,None];a[:,:,8:11]=V(c)
    a[:,:,11]=m;a[:,:,12:15]=vel[:,None];a[:,:,15]=rand[:,None]
    f=POLYS[None]+np.arange(n,dtype='i4')[:,None,None]*6
    g.chunks.append(a.reshape(-1,16));g.faces.append(f.reshape(-1,3)+g.n)
    g.n+=n*6;g.tris+=n*8
def waterline(sc,d,tree):
    v,f=load_geo(sc,d)
    z=v[f,2]
    wet=(z.min(1)<.013)&(z.max(1)>=.013)
    p=v[f[wet],:3]
    if not len(p):return []
    # Interpolate the two edge-plane intersections of each triangle.
    q=p[:,[1,2,0]]
    cross=(p[:,:,2]<.013)!=(q[:,:,2]<.013)
    u=(.013-p[cross][:,2])/(q[cross][:,2]-p[cross][:,2])
    a=(p[cross]+u[:,None]*(q[cross]-p[cross])).reshape(-1,2,3)
    delta=a[:,1]-a[:,0]
    center=a.mean(1)
    keep=tree.query(center,k=1,distance_upper_bound=267.)[0]<266.9
    a=a[keep]
    if not len(a):return []
    delta=delta[keep]
    lateral=unit(np.cross(delta,UP))
    return a[:,0],delta,lateral
def addSurf(w):
    sc=w.sc; rng=np.random.default_rng(9882+sc)
    times=np.linspace(0.,60.,600)
    eyes=route(sc)(times)[:,:3]
    tree=cKDTree(eyes[eyes[:,2]<32.])
    g=Shape('浪花 · 岩岸回涌和折返飞沫')
    mesh=[]
    for d in w.groups:
        if d['kind'] not in ('bone','cave','rock','skull','pier'):continue
        if d['low'][2]>.014 or d['high'][2]<.012:continue
        pieces=waterline(sc,d,tree)
        if not pieces:continue
        mesh.append(pieces)
    # Contour raster in XY. Ocean-connected water is reached by flood-fill.
    # Interior edges buried under a headland can't produce splashes.
    charts=np.zeros((4216,2592),'u1')
    def index(q):return np.rint((q[:,:2]+V([236.,328.]))*5.496).astype('i4')
    for a,v,b in mesh:
        lines=np.stack([index(a),index(a+v)],1)
        cv2.polylines(charts,list(lines),False,1,2,lineType=cv2.LINE_8)
    charts=cv2.morphologyEx(charts,cv2.MORPH_CLOSE,np.ones((4,4),np.uint8))
    for x,y in [(20,20),(2550,20),(2550,4142),(65,4142)]:
        if not charts[y,x]:cv2.floodFill(charts,None,(x,y),2)
    for x,y in index(eyes[::6]):
        if x>0 and y>0 and x<2592 and y<4216 and charts[y,x]==0:
            # Only use a flight path inside the low cave as an extra seed.
            if sc==5 and y<2270:cv2.floodFill(charts,None,(int(x),int(y)),2)
    def ocean(q):
        idx=index(q)
        return charts[np.clip(idx[:,1],0,4215),np.clip(idx[:,0],0,2591)]==2
    for a,delta,orth in mesh:
        length=len3(delta)[:,0]
        count=np.minimum(46,(length*rng.uniform(3.1,5.3)+rng.random(len(a))).astype(int))
        ii=np.repeat(np.arange(len(a)),count)
        if not len(ii):continue
        q=a[ii]+delta[ii]*rng.uniform(0.,1.,(len(ii),1))
        mask=tree.query(q,k=1,distance_upper_bound=61.)[0]<60.
        q=q[mask]; dirs=orth[ii[mask]]
        front=ocean(q+.691*dirs);back=ocean(q-.691*dirs)
        exposed=back|front
        dirs[~front]*=-1
        q,dirs=q[exposed],dirs[exposed]
        _,sel=np.unique(np.rint(q[:,:2]*3.26).astype('i4'),axis=0,return_index=True)
        q=q[sel];dirs=dirs[sel]
        if not len(q):continue
        # Several short bursts riding the foot of the same swell.
        m=8
        n=len(q)*m
        off=rng.uniform(-.147,.147,(n,3));off[:,2]=rng.uniform(.018,.126,n)
        axis=np.repeat(dirs,m,0)
        pos=np.repeat(q,m,0)+off+axis*rng.uniform(.097,.278,(n,1))
        vel=axis*rng.uniform(.511,1.92,(n,1))+rng.uniform(-.496,.496,(n,3))
        energy=np.repeat(rng.uniform(.94,1.07,len(q)),m)
        vel[:,2]=rng.uniform(.989,3.711,n)*energy
        time=rng.uniform(-.055,.055,n)+pos[:,1]*.137+pos[:,0]*.071+.087*np.sin(2.1*pos[:,0])
        # Per-cluster quasi periodicity, UV.x controls droplet width.
        st=np.stack([rng.uniform(.011,.045,n),np.repeat(.427+.039*np.sin(q[:,1]*.45+.32*q[:,0]),m)],-1)
        emit(g,pos,vel,time,[.913,.966,.991],34,st)
    if sc==5:
        for j,(x,y,w0) in enumerate([(-.7,-191.,8.87),(13.,-137.,7.93),(-11.,-89.,5.76),(-14.,-47.,6.3),(6.,-16.,8.71),(13.,14.6,4.371),(-6.,46.21,5.173),(-7.4,106.,8.7)]):
            n=int(w0**2*2.81)
            p=rng.standard_normal((n,3))*V([w0*.781,w0*.74,4.27])+V([x,y,6.741])
            p[:,2]=abs(p[:,2])+.317
            a=rng.normal(0.,.37,(n,3))
            emit(g,p,a,rng.uniform(0.,TAU,n),[1.,.923,.719],35,np.stack([rng.uniform(.004,.018,n),rng.random(n)],1))
    if g.n:w.save(g,'surf',key='spindrift',collision=False,cast=False)
def bake(sc):
    w=World(sc)
    doc=json.loads((w.root/'world.json').read_text(encoding='utf8'))
    doc.pop('scene')
    w.groups=[g for g in doc.pop('groups') if g['kind']!='surf']
    w.moorings=doc.pop('moorings')
    w.n=sum(d['count'] for d in w.groups);w.tris=sum(d['triangles']for d in w.groups)
    addSurf(w)
    w.write(**doc)
if __name__=='__main__':
    for a in sys.argv[1:]:bake(int(a))
