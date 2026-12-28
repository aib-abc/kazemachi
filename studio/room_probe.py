"""Collect a directional energy response in the physical sets.
A ray leaving the camera returns from water, rock, plaster, tile, wood or foliage.
Up to three hits followed by an unoccluded path to the moving listener.
Moving hulls, cast and fabric are close-miked separately.
"""
from pathlib import Path
import numpy as np,ctypes as C, time,sys,math,os,gc
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from irradiance import Room,I,Ptr
from landfall import ROOT,view,route,world,geom,MOVES
F=C.c_float

def site(sc):
    # Retain a 93m acoustic zone around the full motion. Open, very
    # distant cliffs are not included in the early-reflection window.
    ts=np.linspace(0,60,1201)
    path=route(sc)(ts)[:,:3]
    area=cKDTree(path)
    vals=np.full(64,185,'u1')
    vals[1:10]=[213,183,208,191,198,130,122,143,226]
    vals[11:16]=[81,62,74,77,156]
    vals[[16,17,18,19,20,21,22]]=np.array([88,80,216,213,223,177,160])
    verts=[];faces=[];albedo=[];n=0
    rng=np.random.default_rng(9057)
    for g in world(sc)['groups']:
        if g['kind'] in ('surf','boat') or g['key'] in MOVES:continue
        if ((np.max(path,axis=0)+111.<g['low'])|(np.min(path,axis=0)-111.>g['high'])).any():continue
        v,f=geom(sc,g)
        # Sample per 8m cell. The extended radius includes boundary triangles.
        valid=(v[:,2]>-7.5)
        grid=np.floor(v[:,:3]/8).astype('i4')
        idx=grid[:,0]+grid[:,1]*1024+grid[:,2]*1048576
        numbers,first,inverse=np.unique(idx,return_index=True,return_inverse=True)
        cells=grid[first].astype('f8')*8.+4.
        mask=area.query(cells,distance_upper_bound=107.,workers=1)[0]<106.999
        use=np.any(((valid&mask[inverse.ravel()])[f]),axis=1)
        if not np.any(use):continue
        m=v[f[:,0],11].astype('u1')
        if g['kind']=='plant':use&=((rng.random(len(f))<.383)|(m==6))
        if not np.any(use):continue
        take=f[use]
        keep=np.zeros(len(v),bool);keep[take]=True
        remap=np.cumsum(keep,dtype='i4')+n-1
        verts.append(np.ascontiguousarray(v[keep,:3],dtype='f4'))
        faces.append(remap[take])
        albedo.append(vals[m[use]])
        n+=int(keep.sum())
        del v,f,take,remap,grid
    return tuple(np.concatenate(a,axis=0) for a in [verts,faces,albedo])

def sphere(n):
    i=np.arange(n,dtype='f8')
    phi=i*np.pi*(3.-math.sqrt(5))
    a=(i+.5)*(2./n)-1.
    r=np.sqrt(1.-a*a)
    return np.ascontiguousarray(np.column_stack([np.cos(phi)*r,np.sin(phi)*r,a]),dtype='f4')

def measure(sc,threads=2,samples=6144,fps=24):
    start=time.monotonic()
    mod=C.CDLL(str(ROOT/'tools'/('room.dll' if os.name=='nt' else 'libroom.so')))
    fn=mod.soundpath
    fn.restype=I;fn.argtypes=[Ptr]*5+[I,I,Ptr,Ptr,I,I,Ptr]
    rays=sphere(samples);diffuse=sphere(65536)
    times=np.arange(60*fps+1,dtype='f8')/fps
    cams=np.empty((len(times),4,3),'f4')
    for j,t in enumerate(times):
        p,r,_=view(sc,t)
        cams[j,0]=p;cams[j,1:]=r.T
    geom0,f,albedo=site(sc)
    out=np.zeros((len(times),212),'f4')
    print('room',sc,len(f),'triangles;',samples*len(times),'primary directions',flush=True)
    with Room(geom0,f,threads=threads) as room:
        def go(i):
            e=min(i+26,len(times))
            n=fn(room.scene,room.hit,room.hidden,albedo.ctypes.data,cams.ctypes.data,i,e,
                 rays.ctypes.data,diffuse.ctypes.data,samples,1,out.ctypes.data)
            assert n==e-i
            return n
        with ThreadPoolExecutor(threads) as group:
            assert sum(group.map(go,range(0,len(times),26)))==len(times)
    assert np.isfinite(out).all() and np.min(out)>=0.
    assert out[:,208:].max()<=1.0001
    bins=out[:,:208].reshape(-1,8,26)
    d=(np.exp(np.arange(26)/15.)-1.)/16.
    # The overrun bin belongs to the diffuse late tail.
    d[-1]=.318
    w=gaussian_filter1d(out[:,210],fps*.165)
    shade=gaussian_filter1d(out[:,211],fps*.087)
    print('Scene',sc,'near wall',np.round(np.interp(np.arange(0,60,2),times,w),3),flush=True)
    print('peaks',np.max(w),np.max(shade),'at',times[w.argmax()],times[shade.argmax()],'seconds',round(time.monotonic()-start,1),flush=True)
    target=ROOT/'work'/f'area{sc}'/'landfall'/'echo.npz'
    with target.with_suffix('.partial').open('wb') as b:
        np.savez_compressed(b,t=times,energy=bins,seconds=d,sky=out[:,208],water=out[:,209],
            shelter=w,near=shade,samples=samples,facets=len(f))
    target.with_suffix('.partial').replace(target)
    return target
if __name__=='__main__':
    for sc in list(map(int,sys.argv[1:])) or range(1,6):print(measure(sc),flush=True);gc.collect()
