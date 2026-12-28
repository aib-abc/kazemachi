"""Bakes the FPV camera, the actors, and flight-relative geometry in native metres.
CPython stage. No script or add-on needs to run inside an opened blend file.
Direction system is east, north, up. Quaternions use Blender's WXYZ order."""
from pathlib import Path
import os,sys,json,time,csv
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.linalg import svd
import trajectory,beasts,residents,campana,airlife,fliers,breeze,ships,surface
root=Path(__file__).resolve().parent
os.chdir(root)
book=json.loads(Path('flightbook.json').read_text(encoding='utf8'))
def pose_dir(i):
    d=Path(os.getenv('TIDE_CACHE',str(root/'work')))/('motion%d'%i)
    d.mkdir(exist_ok=True,parents=True)
    return d
def fc(start=0,end=60,step=3):
    return np.arange(round(start*60),round(end*60)+step,step,dtype='f8')/60.
def quat(m):
    a=Rotation.from_matrix(m).as_quat()[:,[3,0,1,2]]
    # Equivalent quaternions have two signs. Stay on one continuous branch.
    jumps=np.einsum('ij,ij->i',a[1:],a[:-1])<0.
    a[1:]*=np.cumprod(np.where(jumps,-1.,1.))[:,None]
    return a
def path(t,x,r,k=None):
    q=quat(np.asarray(r))
    y=np.column_stack([t*60.+1.,x,q]).astype('f4')
    if k is not None:y=np.column_stack([y,k]).astype('f4')
    return y
def save(dest,**k):
    tmp=dest.with_suffix('.tmp.npz')
    np.savez(tmp,**k)
    tmp.replace(dest)
def camera(i,job,trajectory=trajectory,book=book,bucket='飞行数据'):
    t=np.arange(3601,dtype='f8')/60.
    pos,axes,vfov=zip(*(trajectory.view(i,s) for s in t))
    a=np.asarray(axes);a[:,:,2]*=-1.
    q=path(t,pos,a)
    lens=18./np.tan(np.deg2rad(vfov)*.5)
    d=trajectory.route(i)(t)
    vel=np.linalg.norm(np.gradient(pos,t,axis=0),axis=1)
    save(job/'camera.npz',path=q,lens=lens.astype('f4'),vfov=np.asarray(vfov,dtype='f4'))
    sub=root.parent/'03_模型与相机'/bucket
    sub.mkdir(parents=True,exist_ok=True)
    nm=sub/('%02d_%s_60fps.csv'%(i,book[i]['name']))
    with nm.open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(['frame','seconds','east_m','north_m','alt_m','rotation_w','rotation_x','rotation_y','rotation_z','VFOV_deg','lens_mm_36mm_vertical','speed_mps'])
        for k,s in enumerate(q[:-1]):
            writer.writerow([k+1,format(k/60.,'.8f')]+[format(x,'.8f') for x in [*s[1:],vfov[k],lens[k],vel[k]]])
    if hasattr(trajectory,'stats'):trajectory.stats(i)
    else:print(trajectory.metrics(i),flush=True)
def armatures(i,job,cfg):
    t=fc(step=6)
    for g in cfg['groups']:
        if g['kind']=='boat':
            x,r=zip(*(ships.sailpose(g['params'],s) for s in t))
            save(job/(g['key']+'.npz'),path=path(t,x,r))
    if i==1:
        t=fc(step=2)
        for j,((v,f),r) in enumerate(zip(campana.ironwork(),zip(*(campana.pendulum(s) for s in t)))):
            p=np.broadcast_to(campana.AXLE,(len(t),3))
            save(job/('bell%d.npz'%j),v=v,f=f,path=path(t,p,r))
def players(i,job,cfg):
    # Crew, passers-by and passengers use one continuous closed 32-shape stride.
    t=fc(step=3)
    keys=list(residents.placement(i,0.,cfg))
    tables={name:[[],[],[]] for name,*_ in keys}
    for s in t:
        for name,key,pos,r,q,stair in residents.placement(i,s,cfg):
            a,b,c=tables[name];a.append(pos);b.append(r);c.append(q)
    for name,key,_,_,_,stair in keys:
        x,r,u=tables[name]
        # Store one closed action per costume. Keep the mesh local to the hips.
        label='cycle_%d_%d'%(key,stair)
        if not (job/(label+'.npz')).exists():
            v,f=residents.cached(key,0,stair)
            shapes=np.stack([residents.cached(key,h%32,stair)[0][:,:3] for h in range(33)]).astype('f4')
            save(job/(label+'.npz'),v=v,f=f,shapes=shapes)
        save(job/('person_'+name+'.npz'),path=path(t,x,r),u=np.asarray(u),cycle=label)
    print('characters',len(keys),flush=True)
def burst(i,job):
    for j,(pt,start,dur,n,*_) in enumerate(breeze.BLOOM.get(i,())):
        t=fc(start-.15,start+dur+5.02,4)
        v,f=breeze.drift(i,j,t[0])
        y=np.stack([breeze.drift(i,j,s)[0][:,:3] for s in t]).astype('f4')
        save(job/('petal%d.npz'%j),v=v,f=f,shapes=y,span=t[[0,-1]]*60.+1)
def basis(x,threshold,limit):
    # Decompose articulations only after removing the complete body transform.
    centre=x.mean(0,dtype='f8').astype('f4')
    x-=centre
    a,s,u=svd(np.ascontiguousarray(x),full_matrices=False,overwrite_a=True,check_finite=False)
    energy=s**2
    tail=np.sqrt(np.cumsum(energy[::-1],dtype='f8')[::-1]/(len(x)*len(centre)))
    rank=min(limit,int(np.sum(tail>threshold)))
    return centre,u[:max(rank,1)].copy()
def flocks(i,job):
    # The same shape space as the GL renderer: 32 stroke phases by six amplitudes.
    v,f=airlife.wing(0,0)
    X=np.stack([airlife.wing(n%32,m)[0][:,:3].ravel() for n in range(32) for m in range(6)]).astype('f4')
    center,u=basis(X.copy(),.000073,26)
    V=v.copy();V[:,:3]=center.reshape(-1,3)
    A=(X-center)@u.T
    err=float(np.max(np.linalg.norm((X-center-A@u).reshape(-1,3),axis=1)))
    gain=np.maximum(abs(A).max(0),1.e-7)
    B=(u*gain[:,None]).reshape(len(gain),-1,3)
    A=(A/gain).reshape(32,6,-1)
    save(job/'gull.npz',v=V,f=f,delta=B,error_m=err)
    total=0
    for j,(tm,_,_,_,_,half,spread) in enumerate(airlife.FLOCKS[i]):
        t=fc(max(0.,tm-half-.12),min(60.,tm+half+.12),2)
        for h,member in enumerate(airlife.members(i,j)):
            x,r,phase,drive,size=zip(*(airlife.air_frame(s,tm,half,member) for s in t))
            k=np.asarray(phase)%airlife.TAU*32./airlife.TAU
            a=k.astype(int);a1=(a+1)%32
            w=(k-a)[:,None]
            l=np.array(drive)*5.
            b=np.minimum(l.astype(int),4);b1=b+1
            z=(l-b)[:,None]
            C=(1.-z)*((1.-w)*A[a,b]+w*A[a1,b])+z*((1.-w)*A[a,b1]+w*A[a1,b1])
            save(job/('gull%02d_%02d.npz'%(j,h)),path=path(t,x,r,size),weight=C.astype('f4'))
            total+=1
    print('gulls',total,len(u),'modes, maximum fit deviation in metres',round(err,6),flush=True)
def wyvern(job):
    # The creature uses the exact GL vertices, including inflections at the wing tips.
    t=fc(15.,60.,1)
    v,f=fliers.wingpose(900)
    x,r=zip(*(beasts.dragon_path(s)[:2] for s in t))
    save(job/'dragon.npz',v=v,f=f,path=path(t,x,r))
    out=job/'dragon_local.npy'
    temp=out.with_suffix('.writing.npy')
    stream=np.lib.format.open_memmap(temp,mode='w+',dtype='f4',shape=(len(t),len(v),3))
    for k in range(len(t)):
        stream[k]=fliers.wingpose(900+k)[0][:,:3]
        if k%300==0:
            stream.flush()
            print('Wyvern',k,len(t),flush=True)
    stream.flush();del stream
    temp.replace(out)
def prep(i):
    job=pose_dir(i)
    cfg=json.loads(Path('work/area%d/world.json'%i).read_text(encoding='utf8'))
    camera(i,job)
    armatures(i,job,cfg)
    players(i,job,cfg)
    burst(i,job)
    flocks(i,job)
    if i==5:wyvern(job)
    print('Ready',i,flush=True)
if __name__=='__main__':
    for i in map(int,sys.argv[1:] or range(1,6)):prep(i)
