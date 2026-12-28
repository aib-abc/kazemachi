"""Hand-cut limestone. Rebuild the three staircases on their original beds.
The first generation boxes are retained as metric blanks. This operation only
cuts away from the blanks and cannot intrude on the certified flight path.
Each stone has its own shallow spalls, chisel facets, contact shade and UVs.
The baked vertices, normals and maps are shared by Blender and the film.
"""
from pathlib import Path
import numpy as np,json,os,sys,hashlib
from surface import cbf,cube,STONE,STUCCO,WEAR,load_geo
ROOT=Path(__file__).resolve().parent
def normalized(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-12)
def permute(block,rng):
    # UVs are local to the stone. Rotate and weather each cut independently.
    v=block.copy()
    count=len(block)
    zoom=rng.uniform(.862,1.196,(count,1,2))
    hand=rng.choice([-1.,1.],(count,1,1))
    v[:,:,6:8]*=zoom
    v[:,:,6:7]*=hand
    v[:,:,6:8]+=rng.uniform(-.5,.5,(count,1,2))
    v[:,:,8:11]*=rng.uniform(.946,1.051,(count,1,1))
    return v

def sculpt(blank,dims,origin,axes,nx,ny,layer,rng):
    n=len(blank)
    W,D,H=(dims*.5).T
    # Rectangle perimeter in counterclockwise order. Corner cuts are
    # independent. X and Y are metre distances along the course and its return.
    short=np.minimum(W,D)
    radius=np.minimum(short*.256,rng.uniform(.005,.022,n))
    if layer=='nosing':radius*=.487
    if layer=='dressed':radius*=1.224
    reach=np.minimum(.47*short,radius*rng.uniform(1.22,2.41,n))
    perimeter=[];inside=[]
    for j,steps in enumerate([nx,ny,nx,ny]):
        left=(reach*rng.uniform(.574,1.367,n))[:,None]
        right=(reach*rng.uniform(.574,1.367,n))[:,None]
        span=(D if j%2 else W)[:,None]
        coords=np.repeat(np.linspace(.0,1.,steps+1)[None,:],n,axis=0)
        if steps>1:coords[:,1:-1]+=rng.uniform(-.196,.196,(n,steps-1))/steps
        ax=(-span+left)*(1.-coords)+(span-right)*coords
        ortho=np.broadcast_to((W if j%2 else D)[:,None],ax.shape)
        xy=np.stack([(ax,ortho,-ax,-ortho)[j],(-ortho,ax,ortho,-ax)[j]],axis=2)
        inner=np.zeros_like(xy)
        inner[:,:]=( (0.,1.),(-1.,0.),(0.,-1.),(1.,0.) )[j]
        # Small additional setback at chamfered corners, bounded to avoid
        # crossing the neighbouring return even on narrow capping courses.
        inner[:,0]+=np.array(((1.,0.),(0.,1.),(-1.,0.),(0.,-1.))[j])*.311
        inner[:,-1]-=np.array(((1.,0.),(0.,1.),(-1.,0.),(0.,-1.))[j])*.311
        perimeter.append(xy);inside.append(inner)
    outline=np.concatenate(perimeter,axis=1)
    inner=np.concatenate(inside,axis=1)
    m=outline.shape[1]
    roll=lambda a:np.roll(a,-1,axis=1)
    # Individual chips, biased toward small damage. Wider areas of wear
    # carry across adjacent sections of the same nosing.
    field=rng.uniform(.0,1.,(n,m))
    chip=np.power(field,6.3)
    chip=chip+.25*(np.roll(chip,1,axis=1)+roll(chip))
    r=radius[:,None]*(.574+.311*field+.964*chip)
    r=np.minimum(r,H[:,None]*.713)
    distances=np.linalg.norm(roll(outline)-outline,axis=2)
    limit=np.minimum(distances,np.roll(distances,1,axis=1))
    r=np.minimum(r,limit*.692)
    setback=np.max(dims[:,None,:2]*.5-np.abs(outline),axis=2)
    r=np.minimum(r,.68*setback)
    # Bottom, shoulder and the inner edge of the rolled arris.
    base=outline+inner*(radius[:,None]*.174*rng.random((n,m)))[:,:,None]
    shoulder=outline+inner*(.21*r*chip)[:,:,None]
    cap=outline+inner*(r*rng.uniform(.718,1.056,(n,m)))[:,:,None]
    # Keep the projected outlines star-shaped. Very shallow lips and short
    # return blocks need a smaller setback than wide stone faces.
    for attempt in range(9):
        bad=np.zeros(n,bool)
        for ring in (base,shoulder,cap):
            area=ring[:,:,0]*roll(ring)[:,:,1]-ring[:,:,1]*roll(ring)[:,:,0]
            bad|=np.any(area<=1.75e-5,axis=1)
        if not bad.any():break
        for ring in (base,shoulder,cap):ring[bad]=.527*ring[bad]+.473*outline[bad]
    assert not bad.any(),('Outline',layer,np.flatnonzero(bad))
    bottom=np.concatenate([base,np.broadcast_to(-H[:,None,None],(n,m,1))],axis=2)
    mid=np.concatenate([shoulder,(H[:,None]-r*rng.uniform(.943,1.324,(n,m)))[:,:,None]],axis=2)
    top=np.concatenate([cap,(H[:,None]-r*rng.uniform(.011,.127,(n,m)))[:,:,None]],axis=2)
    high=np.zeros((n,1,3));high[:,0,2]=H
    low=-high
    mat=blank[:,0,11:12]
    tint=blank[:,0,8:11]
    temp=rng.normal(.0,.041,(n,1))
    tint=tint*np.column_stack((1.+temp[:,0],1.+.34*temp[:,0],1.-.819*temp[:,0]))
    tint*=rng.uniform(.921,1.037,(n,1))
    # Tangent planes use unwrapped UVs. Masons turn the stone over
    # between courses. The horizontal face retains a continuous grain.
    seed=rng.uniform(-.497,.497,(n,1,2))
    mag=rng.uniform(1.36,2.793,(n,1,1))
    faceMag=rng.uniform(1.22,2.63,(n,1,2))
    flip=rng.choice([-1.,1.],(n,1))
    angle=rng.uniform(-.36,.36,(n,1))
    ca,sa=np.cos(angle),np.sin(angle)
    def grain(x):
        return np.stack([flip*(ca*x[:,:,0]+sa*x[:,:,1]),sa*x[:,:,0]-ca*x[:,:,1]],axis=2)/mag+seed
    runs=np.cumsum(distances,axis=1)
    s0=runs-distances
    def board(offset,z):
        return np.stack([offset*flip,-z],axis=2)/faceMag+seed
    i0=np.arange(m);i1=(i0+1)%m
    height=top[:,:,2]
    t0=np.full((n,m),1.)
    hue=np.clip(rng.uniform(.947,1.019,(n,m))-.067*chip,.797,1.022)
    edge=np.concatenate([(roll(shoulder)-shoulder),np.zeros((n,m,1))],axis=2)
    front=normalized(np.stack([edge[:,:,1],-edge[:,:,0],edge[:,:,2]],axis=2))
    bevel=normalized(np.cross(roll(mid)-mid,top-mid))
    up=np.zeros_like(front);up[:,:,2]=1.
    # 4 verts for the face, 4 for the bevel, two shared horizontal rims and
    # the two centre points. Seams at the arris keep stone highlights crisp.
    p=np.concatenate([bottom,roll(bottom),roll(mid),mid,mid,roll(mid),roll(top),top,top,bottom,high,low],axis=1)
    normals=np.concatenate([front,front,front,front,
        normalized(.323*front+.677*bevel),normalized(.323*front+.677*bevel),
        normalized(.738*bevel+.262*up),normalized(.738*bevel+.262*up),
        normalized(up+.096*bevel),-up,up[:,:1],-up[:,:1]],axis=1)
    uv=np.concatenate([board(s0,bottom[:,:,2]),board(runs,roll(bottom[:,:,2])),
         board(runs,roll(mid[:,:,2])),board(s0,mid[:,:,2]),
         board(s0,mid[:,:,2]),board(runs,roll(mid[:,:,2])),
         board(runs,roll(height)),board(s0,height),
         grain(top),grain(bottom),grain(high),grain(low)],axis=1)
    shadow=.716 if layer=='dressed' else .824
    value=np.concatenate([shadow*hue,shadow*roll(hue),roll(hue),hue,hue*1.029,
        roll(hue)*1.029,roll(hue)*1.069,hue*1.069,hue*1.019,t0*.722,t0[:,:1],t0[:,:1]*.722],axis=1)
    v=np.zeros((n,m*10+2,16),'f4')
    v[:,:,:3]=p@axes+origin[:,None,:]
    v[:,:,3:6]=normals@axes
    v[:,:,6:8]=uv
    v[:,:,8:11]=tint[:,None,:]*value[:,:,None]
    v[:,:,11]=mat
    strips=np.vstack([np.stack((i0,i0+m,i0+2*m),1),np.stack((i0,i0+2*m,i0+3*m),1)])
    faces=np.vstack([strips,strips+4*m,
        np.stack([i0*0+10*m,i0+8*m,i1+8*m],1),np.stack([i0*0+10*m+1,i1+9*m,i0+9*m],1)])
    f=faces[None,:,:]+np.arange(n,dtype='i4')[:,None,None]*(10*m+2)
    # Bound every cut by the original solid. The cap is fully supported.
    assert np.max(np.abs(p)-dims[:,None,:]*.5)<1.e-4
    assert np.all(np.isfinite(v))
    assert np.all(np.linalg.norm(v[:,:,3:6],axis=2)>.997)
    return v.reshape(-1,16),f.reshape(-1,3).astype('i4')
def prepare(sc,index):
    src=ROOT/f'work/area{sc}'
    key='part%03d'%index
    with np.load(src/(key+'.npz')) as source:
        blank=source['v'].reshape(-1,24,16);faces=source['f']
    assert (faces.reshape(-1,12,3)==cbf[None,:,:]+24*np.arange(len(blank))[:,None,None]).all()
    assert (blank[:,:,12:]==0.).all()
    v=blank[:,:,:3].astype('f8')
    edges=np.stack((v[:,1]-v[:,0],v[:,5]-v[:,4],v[:,3]-v[:,0]),axis=1)
    size=np.linalg.norm(edges,axis=2)
    origin=.5*(v[:,0]+v[:,6])
    assert np.max(abs(v-(cube.reshape(-1,3)@edges+origin[:,None,:])))<.0001
    axes=normalized(edges)
    safe=(size[:,0]>.064)&(size[:,1]>.089)
    w,d,h=np.round(size,3).T
    dressed=safe&np.isin(h,[.094,.129])
    tread=safe&(h==.338)
    border=safe&(h==.058)
    bearing=safe&(h>1.3)&(d<.39)
    # Discard sub-millimetre return slivers drawn inside out by the old
    # template where the last block is narrower than the lip clearance.
    right=np.linalg.det(axes)>.0
    assert (right|~safe).all()
    plain=~(dressed|tread|border|bearing)&right
    rng=np.random.default_rng(103314+sc*129+index)
    chunks=[permute(blank[plain],rng).reshape(-1,16)]
    faces=[(cbf[None,:,:]+24*np.arange(np.count_nonzero(plain),dtype='i4')[:,None,None]).reshape(-1,3)]
    counts={}
    for name,kind,nx,ny in [('dressed',dressed,16,4),('riser',bearing,7,2),('road',tread,5,1),('nosing',border,4,1)]:
        counts[name]=int(kind.sum())
        if counts[name]==0: continue
        for k in range(0,counts[name],256):
            which=np.flatnonzero(kind)[k:k+256]
            vertices,tri=sculpt(blank[which],size[which],origin[which],axes[which],nx,ny,name,rng)
            faces.append(tri+sum(len(z) for z in chunks))
            chunks.append(vertices)
    v=np.vstack(chunks);f=np.vstack(faces)
    assert len(v)>len(blank)*24 and f.min()==0 and f.max()==len(v)-1
    assert f.dtype==np.int32 and v.dtype==np.float32
    # Verify winding and exclude zero area at the tips of a chip.
    flat=0;inverted=0;worst=1.
    for stop in range(0,len(f),65000):
        z=f[stop:stop+65000]
        a,b,c=[v[z[:,k],:3] for k in range(3)]
        cross=np.cross(b-a,c-a)
        length=np.linalg.norm(cross,axis=-1)
        flat+=int(np.count_nonzero(length<1.e-9))
        n=normalized(sum(v[z[:,k],3:6] for k in range(3)))
        cos=(normalized(cross)*n).sum(-1)
        inverted+=int(np.count_nonzero(cos<0.))
        worst=min(worst,float(cos.min()))
    print(sc,index,len(blank),'slots',counts,len(v),len(f),'flat',flat,'inverted',inverted,'orientation',round(worst,4),flush=True)
    assert flat==0 and inverted==0
    newkey='chisel%03d'%index
    meta=dict(key=newkey,count=len(v),triangles=len(f),low=v[:,:3].min(0).tolist(),high=v[:,:3].max(0).tolist())
    out=src/(newkey+'.npz')
    draft=out.with_suffix('.writing.npz')
    np.savez_compressed(draft,v=v,f=f)
    with np.load(draft) as st:
        assert np.array_equal(st['v'],v) and np.array_equal(st['f'],f)
    draft.replace(out)
    return meta,{'template':key,'carved':newkey,'blocks':len(blank),'dressed':counts,'triangles':len(f),
        'facesReplaced':len(blank)*12,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
def dress(sc):
    assert sc in (3,4)
    src=ROOT/f'work/area{sc}'
    current=src/'world.json'
    world=json.loads(current.read_text(encoding='utf8'))
    items=[]
    for index in ([6] if sc==3 else [6,17]):
        group=world['groups'][index]
        assert group['key'] in ('part%03d'%index,'chisel%03d'%index)
        assert group['kind']=='street'
        metrics,record=prepare(sc,index)
        group.update(metrics)
        items.append(record)
    info=json.dumps(items,indent=1,ensure_ascii=False)
    (src/'chisel.json').write_text(info,encoding='utf8')
    if not (src/'factory_rough.json').is_file():
        (src/'factory_rough.json').write_bytes(current.read_bytes())
    tmp=src/'chisel_world.tmp'
    tmp.write_text(json.dumps(world,indent=2,ensure_ascii=False),encoding='utf8')
    assert json.loads(tmp.read_text(encoding='utf8'))==world
    tmp.replace(current)
    print('Stonework saved for',sc,flush=True)
if __name__=='__main__':
    os.chdir(ROOT)
    for i in map(int,sys.argv[1:] or [3,4]):dress(i)

