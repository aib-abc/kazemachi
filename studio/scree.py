"""Curvature-continuous erosion pass for foreshore boulders and wet grotto walls.
Retains the old mesh files for reproducibility. Only the active keys are replaced.
"""
from surface import *
from collections import Counter
def packets(v,f):
    largest=np.maximum.accumulate(f.max(1))
    starts=np.r_[0,np.nonzero(f[1:].min(1)>largest[:-1])[0]+1,len(f)]
    for a,b in zip(starts,starts[1:]):
        l=f[a,0];r=largest[b-1]+1
        width=int(f[a,2])-int(l)-1
        if width<2:height=-1
        else:height=(r-l)//width
        if height*width!=r-l or 2*(width-1)*(height-1)!=b-a:
            width=height=0
        yield a,b,l,r,width,height

def shape_grid(a,W,H,roundstone):
    h,w=a.shape[:2]
    b=a.astype('f8')
    x=np.linspace(0.,w-1,W);y=np.linspace(0.,h-1,H)
    # Use an interpolating cubic across the closed seam and keep cap height.
    p=b[...,:3].copy()
    p[:,-1]=p[:,0]
    X=CubicSpline(np.arange(w),p,axis=1,bc_type='periodic')(x)
    C=CubicSpline(np.arange(h),X,axis=0,bc_type='natural')(y)
    # Split rings have a discontinuous UV seam, so interpolate attributes linearly.
    ix=np.minimum(x.astype(int),w-2);iy=np.minimum(y.astype(int),h-2)
    u=x-ix;v=y-iy
    a0=blend(b[:,ix],b[:,ix+1],u[None,:,None])
    wall=blend(a0[iy],a0[iy+1],v[:,None,None])
    if roundstone:
        # Chipped and wind-beaten relief. Oscillation amplitude stays far below
        # the clearance budget, and the polarity changes gently over each face.
        p0=C.mean((0,1))
        r=C-p0
        r0=float(np.median(np.linalg.norm(r,axis=2)))
        t=r/max(.61,r0)
        m=t[...,0]+.391*t[...,2];n=t[...,1]+.477*t[...,2]
        q=.624*wobbly(m*4.74,n*4.279,.169*p0[1],3)+.376*wobbly(t[...,2]*6.471,t[...,0]*4.662,.311*p0[0],3)
        ridge=.41*np.sin(17.*t[...,2]+6.14*t[...,0]+1.7*q)
        impact=q+ridge
        disp=unit(r)*impact[...,None]*min(r0*.041,.124)
        wall[...,8:11]*=(.977+impact*.086)[...,None]
        C=C+disp
    else:
        # Do not change the height of the meadow lip or the masonry bearing points.
        # The coast is softened without pulling the base of a cliff off its shelf.
        C=wall[...,:3]+.68*(C-wall[...,:3])
        s=C[...,2]
        C+=unit(wall[...,3:6])*(.071*wobbly(.73*C[...,0]+.147*s,.51*C[...,1]+.178*s,12.781,2)*smooth(.414,2.83,s))[...,None]
    C[:,-1]=C[:,0]
    lines=np.gradient(C,axis=1)
    lines[:,0]=lines[:,-1]=(C[:,1]-C[:,-2])*.5
    n=unit(np.cross(lines,np.gradient(C,axis=0)))
    n=np.where(((n*wall[...,3:6]).sum(2)<0.)[...,None],-n,n)
    if roundstone:
        C[0]=C[0].mean(0);C[-1]=C[-1].mean(0)
        n[0]=unit(n[0].mean(0));n[-1]=unit(n[-1].mean(0))
        n=unit(n*.874+.126*wall[...,3:6])
    else:n=unit(n*.791+.209*wall[...,3:6])
    n[:,0]=n[:,-1]=unit(n[:,0]+n[:,-1])
    wall[...,:3]=C
    wall[...,3:6]=n
    return wall.astype('f4').reshape(-1,16),grid(W,H)
def dress(v,f):
    normals=[];triangles=[]
    base=0
    count=0
    for a,b,l,r,w,h in packets(v,f):
        nv=v[l:r]; nf=f[a:b]-l
        m=int(v[l,11])
        if m in [WET,CHALK,CAVE] and w<=34 and h>0 and w>10:
            assert np.array_equal(nf,grid(w,h))
            rounded=w in (11,13,15) and h==(w+1)//2
            if rounded:
                W=31 if w<13 else 35
                H=(W+1)//2
            elif w==32:W,H=63,75
            else:W,H=44 if w==29 else 51,23 if w==29 else 25
            nv,nf=shape_grid(nv.reshape(h,w,16),W,H,rounded)
            count+=1
        normals.append(nv);triangles.append(nf+base)
        base+=len(nv)
    return np.concatenate(normals),np.concatenate(triangles),count
def update_rock(sc):
    w=World(sc);f=w.root/'world.json'
    data=json.loads(f.read_text(encoding='utf8'))
    for d in data['groups']:
        key=d['key'].replace('strata','part')
        if not key.startswith('part'):continue
        if d['kind']!='rock' and (sc!=5 or key!='part006'):continue
        base=np.load(w.root/(key+'.npz'))
        v=base['v'];idx=base['f']
        nv,nf,k=dress(v,idx)
        assert np.all(np.isfinite(nv)) and nf.max()<len(nv)
        if k:
            new=key.replace('part','strata')
            np.savez(w.root/(new+'.npz'),v=nv,f=nf)
            d.update(key=new,low=nv[:,:3].min(0).tolist(),high=nv[:,:3].max(0).tolist(),count=len(nv),triangles=len(nf))
            print(sc,d['name'],k,'blocks',len(idx),'to',len(nf),'triangles',flush=True)
    tmp=f.with_suffix('.tmp.json')
    tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
    tmp.replace(f)
if __name__=='__main__':
    for i in map(int,sys.argv[1:] or range(1,6)):update_rock(i)
