"""Diffuse transport over limestone, sea stacks, caves and bony surfaces.
No position, vertex normal, texture coordinate, vessel or animation changes.
The results are a 4-channel per-vertex field linked by mesh key.
"""
from pathlib import Path
import sys,os,json,numpy as np,ctypes as C,heapq,time,hashlib,gc
from concurrent.futures import ThreadPoolExecutor
from irradiance import Room,I,Ptr,directions,test
from landfall import world,geom,MOVES,directory,ROOT
os.chdir(ROOT)
target={4,5,18,28,30}
def library():
    dll=C.CDLL(str(ROOT/'tools'/'relight.dll'))
    fn=dll.measure
    fn.argtypes=[Ptr]*6+[I,I,Ptr,I,Ptr,I,Ptr]
    fn.restype=C.c_int
    return fn
def chunks(sc):
    # Exclude the camera vessel, travelling rigging, foam and crossed leaf
    # cutouts. Canopies still receive direct solar shadows in the render pass.
    targets=[]
    vv=[];ff=[];aa=[];idx=0
    rho=np.full(64,140,'u1')
    rho[1:10]=[183,147,88,204,214,90,72,86,183]
    rho[[15,16,17,18,28,30]]=np.asarray([64,187,174,130,128,95])
    info=world(sc)
    for d in info['groups']:
        if d['kind'] in ('surf','boat') or d['key'] in MOVES:continue
        v,f=geom(sc,d)
        m=v[:,11].astype('i4')
        accept=~(np.isin(m,[11,12,13,14,16,17,34,35])|(v[:,2]<-2.))
        use=accept[f[:,0]]
        x=f[use]
        if len(x):
            keep=np.zeros(len(v),bool);keep[x]=True
            lut=np.cumsum(keep,dtype='i4')+idx-1
            vv.append(np.ascontiguousarray(v[keep,:4],'f4'))
            ff.append(np.ascontiguousarray(lut[x],'i4'))
            aa.append(rho[m[x[:,0]]])
            idx+=len(vv[-1])
        if np.count_nonzero(np.isin(m,list(target))) and d['kind'] in ('rock','bone','cave','far'):
            targets.append(d)
        del v,f,m,x
    v=np.vstack(vv).astype('f4',copy=False);del vv
    f=np.vstack(ff).astype('i4',copy=False);del ff
    a=np.concatenate(aa);del aa
    assert len(a)==len(f)
    s=np.asarray(info['sun'],'f4');s/=np.linalg.norm(s)
    return v,f,a,s,targets

def calc(sc,samples,threads,reverse=False):
    clock=time.monotonic()
    folder=directory(sc)
    lib=library()
    rng=np.random.default_rng(16731+sc+(234 if reverse else 0))
    D=directions(samples,rng)
    assert D.shape==(32,samples,3)
    p,f,material,sun,selection=chunks(sc)
    print('Gathered',sc,len(p),'vertices',len(f),'triangles',len(selection),'groups',flush=True)
    gc.collect()
    report=dict(samples=samples,sc=sc,lights=sun.tolist(),casterTriangles=len(f),groups=[],vertices=0,orientation=-1 if reverse else 1)
    results={}
    def ptr(a):return a.ctypes.data
    with Room(p,f,threads) as r,ThreadPoolExecutor(threads) as pool:
        for idx,d in enumerate(selection):
            v,t=geom(sc,d)
            sig=hashlib.sha256(np.ascontiguousarray(v[:,:6],'f4').tobytes()).hexdigest()
            needed=np.isin(v[:,11].astype('i4'),list(target))
            take=(needed&(v[:,2]>-.5))
            xyz=np.ascontiguousarray(v[take,:3],'f4')
            nn=np.ascontiguousarray(v[take,3:6],'f4')
            if reverse:nn*=-1.
            res=np.empty((len(xyz),4),'u1')
            def block(k):
                return lib(r.scene,r.hit,r.hidden,ptr(material),ptr(xyz),ptr(nn),k,min(k+1536,len(xyz)),ptr(D),samples,ptr(sun),len(D),ptr(res))
            assert sum(pool.map(block,range(0,len(xyz),1536)))==len(xyz)
            full=np.empty((len(v),4),'u1')
            full[:]=[248,160,0,0]
            full[take]=res
            med=np.round(res.mean(0),3)
            assert np.isfinite(med).all() and med[0]>21.,(d['key'],med)
            report['groups'].append(dict(key=d['key'],rays=len(xyz)*samples,span=len(v),receivers=len(xyz),mesh=sig,avg=med.tolist()))
            report['vertices']+=len(xyz)
            results[d['key']]=full
            del v,t,xyz,nn
            print(sc,idx+1,len(selection),d['key'],len(res),med,round(time.monotonic()-clock,2),'s',flush=True)
    path=folder/('backlight.npz' if reverse else 'radiance.npz')
    temp=path.with_suffix('.working')
    with temp.open('wb') as h:np.savez_compressed(h,**results)
    with np.load(temp) as proof:
        assert all(np.array_equal(proof[key],data) for key,data in results.items())
    temp.replace(path)
    report['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    report['rays']=report['vertices']*samples
    (folder/('reverse.json' if reverse else 'returns.json')).write_text(json.dumps(report,indent=1,ensure_ascii=False),encoding='utf8')
    print('Verified secondary lighting',sc,len(results),report['vertices'],'vertices',report['rays'],'rays',round(time.monotonic()-clock,2),'s',flush=True)
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser()
    a.add_argument('sc',nargs='+',type=int)
    a.add_argument('-n',type=int,default=384)
    a.add_argument('--workers',type=int,default=3)
    a.add_argument('--reverse',action='store_true')
    args=a.parse_args()
    test()
    for i in args.sc:calc(i,args.n,args.workers,args.reverse)
