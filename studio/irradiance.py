"""Precompute diffuse reflections along the two village streets.
A static Embree scene samples the actual positions and materials of buildings,
paving, arches, exterior stairs, vegetation and props. The ray directions
cover the sphere, with an extra cosine ray at the first diffuse intersection.
The baked volume is in world metres and follows the gradient of each lane.
"""
import ctypes as C,numpy as np,os,time,sys,json,math,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from surface import load_geo
base=Path(__file__).resolve().parent
Ptr=C.c_void_p;N=C.c_size_t;I=C.c_uint
class Room:
    def __init__(self,v,f,threads=6):
        self.storage=[v,f]
        assert v.dtype==np.float32 and f.dtype==np.int32 and v.flags.c_contiguous and f.flags.c_contiguous
        assert f.shape[1]==3 and v.shape[1]>=3
        assert f.max()<len(v) and f.min()>=0
        root=os.environ['TIDE_EMBREE']
        if os.name=='nt':
            with os.add_dll_directory(str(Path(root).resolve().parent)):
                dll=self.dll=C.CDLL(str(root))
        else:dll=self.dll=C.CDLL(root)
        def proc(name,ret,*args):
            fn=getattr(dll,'rtc'+name);fn.argtypes=list(args);fn.restype=ret
            return fn
        d=self.device=proc('NewDevice',Ptr,C.c_char_p)(b'threads=%d'%threads)
        assert d
        def good():
            err=proc('GetDeviceError',I,Ptr)(d)
            if err!=0:raise RuntimeError('Embree error '+str(err))
        scene=self.scene=proc('NewScene',Ptr,Ptr)(d)
        model=proc('NewGeometry',Ptr,Ptr,I)(d,0)
        assert model and scene
        good()
        assign=proc('SetSharedGeometryBuffer',None,Ptr,I,I,I,Ptr,N,N,N)
        assign(model,1,0,0x9003,v.ctypes.data,0,v.strides[0],len(v))
        good()
        assign(model,0,0,0x5003,f.ctypes.data,0,12,len(f))
        good()
        proc('CommitGeometry',None,Ptr)(model)
        good()
        assert proc('AttachGeometry',I,Ptr,Ptr)(scene,model)==0
        proc('ReleaseGeometry',None,Ptr)(model)
        proc('CommitScene',None,Ptr)(scene)
        good()
        self.hit=proc('Intersect1',None,Ptr,Ptr,Ptr)
        self.hidden=proc('Occluded1',None,Ptr,Ptr,Ptr)
        self.drop=proc('ReleaseScene',None,Ptr)
        self.close=proc('ReleaseDevice',None,Ptr)
    def __enter__(self):return self
    def __exit__(self,type,value,tb):
        self.drop(self.scene);self.close(self.device)
def test():
    v=np.array([[-2.,-2.,1.],[2.,-2.,1.],[.0,2.,1.]],'f4')
    f=np.array([[0,1,2]],'i4')
    with Room(v,f) as r:
        for x in (0.,5.):
            a=np.zeros(128,'f4')
            a[:9]=[x,0.,0.,.01,0.,0.,1.,0.,100.]
            a.view('u4')[[9,17,18]]=0xffffffff
            assert a.ctypes.data%16==0
            r.hit(r.scene,a.ctypes.data,None)
            assert abs(a[8]-(1. if x==0. else 100.))<.00001
            if x==0.:assert a[14]==16. and (a.view('u4')[17:19]==0).all()
            a[8]=100.
            r.hidden(r.scene,a.ctypes.data,None)
            assert (a[8]<0.)==(x==0.)
    print('Ray and occlusion checks passed',flush=True)
def static(sc,cfg,geometry=load_geo):
    # Diffuse reflectances for the baked bounce, grouped by surface type.
    # Direct appearance is always sampled from the original atlas at render time.
    lut=np.ones((36,3),'f4')
    lut[1]=[.868,.823,.776];lut[2]=[.716,.666,.587];lut[3]=[.761,.453,.353]
    lut[4]=[.806,.781,.722];lut[5]=[.851,.806,.759];lut[6]=[.477,.369,.293]
    lut[[7,8]]=[.647,.563,.438];lut[9:11]=.36
    lut[11:15]=[.381,.453,.241];lut[11]=[.612,.217,.338];lut[12]=[.615,.335,.641]
    lut[15]=[.283,.329,.272];lut[16:18]=[.923,.931,.944]
    lut[19]=[.217,.282,.337];lut[27]=lut[1]
    xhi=49 if sc==3 else 81
    samples=[];facets=[];colors=[]
    count=0
    rng=np.random.default_rng(174425+sc)
    for group in cfg['groups']:
        if group['kind'] in ('boat','surf','far'):continue
        if group['low'][0]>xhi+64. or group['high'][0]<-109. or group['high'][1]<-194. or group['low'][1]>207.:continue
        v,f=geometry(sc,group)
        use=(v[:,0]<xhi+64.)&(v[:,0]>-109.)&(v[:,1]<207.)&(v[:,1]>-194.)&(v[:,2]>-4.)
        mask=np.any(use[f],axis=1)
        material=v[:,11].astype('i4')
        # The botanical cards have cut-out maps. Use about the same foliage
        # area here to avoid interpreting their transparent corners as walls.
        if group['kind']=='plant':mask &= (rng.random(len(f))<.491)|(material[f[:,0]]==6)
        if not np.any(mask):continue
        albedo=np.square(np.clip(lut[material]*v[:,8:11],.026,.951))
        fs=f[mask]
        reflectance=(albedo[fs[:,0]]+albedo[fs[:,1]]+albedo[fs[:,2]])/3.
        keep,ids=np.unique(fs.ravel(),return_inverse=True)
        samples.append(v[keep,:3].copy())
        colors.append(np.ascontiguousarray(reflectance,'f4'))
        facets.append(np.ascontiguousarray(ids.reshape(-1,3)+count,'i4'))
        count+=len(keep)
        del v,f,albedo,reflectance
    v=np.vstack(samples);f=np.vstack(facets);albedo=np.vstack(colors)
    assert np.isfinite(v).all() and len(albedo)==len(f)
    return v,f,albedo

def sphere(n,rng):
    a=rng.normal(size=(n,3))
    return np.asarray(a/np.linalg.norm(a,axis=1,keepdims=True),'f4')
def directions(num,rng):
    from scipy.spatial.transform import Rotation
    # Thirty two independent rotations of a spherical Fibonacci point set.
    i=np.arange(num)
    z=1.-2.*(i+.5)/num
    r=np.sqrt(1.-z*z)
    a=2.399963229728653*i
    points=np.stack([r*np.cos(a),r*np.sin(a),z],axis=1)
    rots=Rotation.random(32,random_state=rng).as_matrix()
    return np.ascontiguousarray(points[None,:,:]@rots,'f4')
def integrate(sc,step=.4375,num=192,threads=6,depth=2,variant=''):
    assert sc in [3,4] and num>0
    from lanes import road
    area=base/f'work/area{sc}'
    world=area/'world.json'
    if variant=='_entry':
        import landfall
        geom=landfall.geom
        cfg=landfall.world(sc)
        world=landfall.directory(sc)/'lighting.json'
        world.write_text(json.dumps(cfg,ensure_ascii=False,indent=1),encoding='utf8')
    else:
        geom=load_geo
        cfg=json.loads(world.read_text(encoding='utf8'))
    t=time.monotonic()
    v,f,albedo=static(sc,cfg,geom)
    F=C.c_float
    module=C.CDLL(str(base/'tools'/('alley.dll' if os.name=='nt' else 'liballey.so')))
    solve=module.bake
    solve.restype=C.c_int
    solve.argtypes=[Ptr]*4+[I]*6+[F]*6+[Ptr]*4+[I,I,Ptr]
    origin=(-24.25,-141.,-1.91)
    extent=(45.9 if sc==3 else 81.25,246.8,24.15)
    nx,ny,nz=(math.ceil(a/step) for a in extent)
    print('Collect',sc,len(f),'triangles',len(v),'vertices',nx,ny,nz,'samples',num,'bounces',depth,flush=True)
    slopes={3:.337,4:.319}
    y=origin[1]+(np.arange(ny)+.5)*step
    b=road(sc,y)
    roads=np.ascontiguousarray(np.stack([b,b if sc==3 else road(6,np.maximum(y,-112.))],1),'f4')
    rng=np.random.default_rng(882456+sc)
    dirs=directions(num,rng);samples=sphere(65536,rng)
    sun=np.array(cfg['sun'],'f4');sun/=np.linalg.norm(sun)
    out=np.zeros((nz,ny,nx,8),'u1')
    out[:,:,:,4:7]=128
    print('Allocating',round(out.nbytes/1.e6,2),'MB',time.monotonic()-t,flush=True)
    with Room(v,f,threads) as r:
        def slab(k):
            result=solve(r.scene,r.hit,r.hidden,albedo.ctypes.data,len(f),nx,ny,nz,k,k+1,*origin,step,slopes[sc],.028,
                         roads.ctypes.data,dirs.ctypes.data,samples.ctypes.data,sun.ctypes.data,num,depth,out.ctypes.data)
            if result<0:raise RuntimeError(result)
            return result
        t1=time.monotonic();covered=0
        with ThreadPoolExecutor(max_workers=threads) as service:
            for k,done in enumerate(service.map(slab,range(nz))):
                covered+=done
                if k%5==4 or k+1==nz:
                    elapsed=time.monotonic()-t1
                    print(sc,'layers',k+1,'/',nz,'in %.2fs, %.2fM first rays/s'%(elapsed,covered*num/(elapsed*1.e6)),flush=True)
    assert out[:,:,:,:3].max()>40 and np.max(out[:,:,:,7])==255
    target=area/('sunbounce'+variant+'.npz')
    temp=target.with_suffix('.working.npz')
    np.savez_compressed(temp,light=out,origin=np.array(origin,'f4'),spacing=np.float32(step),slope=np.float32(slopes[sc]),directions=np.int32(num),bounces=np.int32(depth),static=np.int32(len(f)),points=np.int32(covered),world=np.array(hashlib.sha256(world.read_bytes()).hexdigest()))
    with np.load(temp) as z:assert np.array_equal(z['light'],out)
    temp.replace(target)
    print('Verified',target,'probes',covered,'primary rays',covered*num,'time',round(time.monotonic()-t,2),flush=True)
if __name__=='__main__':
    import argparse
    os.chdir(base);test()
    p=argparse.ArgumentParser()
    p.add_argument('scenes',type=int,nargs='*')
    p.add_argument('--threads',type=int,default=6)
    p.add_argument('--step',type=float,default=.4375)
    p.add_argument('-n',type=int,default=192)
    p.add_argument('--suffix',default='')
    p.add_argument('--depth',type=int,default=2)
    a=p.parse_args()
    for number in a.scenes:integrate(number,a.step,a.n,a.threads,a.depth,a.suffix)

