"""Export the five original Tide worlds. See tools/tide.md for the camera and material conventions."""
from pathlib import Path
import argparse, gzip, json, math, struct
import cv2
import numpy as np
import fast_simplification as qem
from scipy.spatial import cKDTree
from numba import njit

GAME=Path(__file__).resolve().parents[1]/'game'
def data(p):
    return json.loads(p.read_text(encoding='utf8'))
def blob(h,blocks):
    hdr=json.dumps(h,separators=(',',':'),ensure_ascii=False).encode()
    return struct.pack('<I',len(hdr))+hdr+bytes(-len(hdr)%4)+b''.join(b+bytes(-len(b)%4) for b in blocks)
def save(name,doc,blocks):
    z=gzip.compress(blob(doc,blocks),compresslevel=6,mtime=0)
    print(name,round(len(z)/1e6,3),'MB',flush=True)
    (GAME/'realms'/('tide-'+name+'.bin')).write_bytes(z)
def fabrics(src):
    blocks=[];h={}
    for name in ('surfaces','town','strata','leaves','nimbus','spire','vault'):
        im=cv2.imdecode(np.frombuffer((src/'tex'/(name+'.png')).read_bytes(),'u1'),-1)
        assert im is not None
        ok,raw=cv2.imencode('.webp',im,[cv2.IMWRITE_WEBP_QUALITY,93 if name in ('surfaces','town','leaves') else 90])
        assert ok
        blocks.append(raw.tobytes());h[name]=len(raw)
    save('paint',h,blocks)

@njit(cache=True)
def depthmap(xyz,faces,shadow):
    width=shadow.shape[0]
    for k in range(len(faces)):
        a,b,c=faces[k]
        x,y,z=xyz[a];u,v,w=xyz[b];r,s,t=xyz[c]
        lo=max(0,int(math.ceil(min(x,u,r))))
        hi=min(width-1,int(math.floor(max(x,u,r))))
        if lo>hi:continue
        bot=max(0,int(math.ceil(min(y,v,s))))
        top=min(width-1,int(math.floor(max(y,v,s))))
        if bot>top:continue
        u-=x;v-=y;w-=z;r-=x;s-=y;t-=z
        det=u*s-r*v
        if abs(det)<1e-6:continue
        inv=1./det
        for j in range(bot,top+1):
            for i in range(lo,hi+1):
                p=((i-x)*s-(j-y)*r)*inv
                q=((j-y)*u-(i-x)*v)*inv
                if p>=0 and q>=0 and p+q<=1:
                    shadow[j,i]=max(shadow[j,i],z+p*w+q*t)

def simplify(v,f,scale):
    xyz,faces=qem.simplify(np.ascontiguousarray(v[:,:3],dtype='f8'),f,target_count=max(36,int(len(f)*scale)),agg=7.)
    _,idx=cKDTree(v[:,:3]).query(xyz)
    pts=v[idx].copy()
    pts[:,:3]=xyz
    # Keep the sculpted source normals and material tint, shade in world units.
    pts[:,6:8]=0
    return pts,faces.astype('i4',copy=False)

def roofs(v,f):
    # Detect the contiguous 75-column strips in architecture.pan_tiles. Preserve
    # both slopes, eaves and ridges, let the painted clay texture carry fine fluting.
    tile=v[:,11]==3
    first=np.where(tile & ~np.r_[False,tile[:-1]] & (v[:,6]==0) & (v[:,7]==0))[0]
    spans=np.zeros(len(v),bool);quads=[]
    for start in first:
        if start+303>=len(v) or abs(float(v[start+1,6])-1/75.)>.0001:continue
        row=np.flatnonzero(v[start:start+680,7]!=0)
        if not len(row):continue
        w=row[0]
        if w%75!=1 or w<76 or start+w*4>len(v) or not np.all(tile[start:start+w*4]):continue
        spans[start:start+w*4]=True
        # Keep a gentle undulation across the exposed edge.
        edges=np.arange(start,start+w,25)
        a=edges[:-1];b=edges[1:];c=b+3*w;d=a+3*w
        quads.extend([np.stack([a,b,c],1),np.stack([a,c,d],1)])
    keep=~spans[f[:,0]]
    return f[keep],quads

def mobile(d,v,f):
    kind=d['kind'];key=d['key']
    if kind=='far' and '灯塔' in d['name']:kind='prop'
    if kind=='far' and np.any(v[:,11]==13):kind='plant'
    if kind in ('rock','cave','far','bone','skull'):
        ratio={'far':.052,'rock':.082,'cave':.091,'bone':.355,'skull':.281}[kind]
        if key=='strata007':ratio=.055
        if kind=='bone' and len(f)<60000:ratio=.67
        return simplify(v,f,ratio)
    pans=[]
    if kind=='town':f,pans=roofs(v,f)
    a,b,c=(v[f[:,i],:3] for i in range(3))
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
    m=v[f[:,0],11].astype('i4')
    leaves=(m>=11)&(m<=14)
    near=(kind=='town' and key.startswith('part'))
    keep=area>0.000005
    if kind=='town':
        keep=(area>(.023 if near else .128))|leaves|(m==7)|(m==8)|((m==19)&(area>.04))
        keep|=(m==3)&(area>.035)
    elif kind=='plant':
        # Each flower cluster uses paired triangles with a cutout alpha atlas.
        # Do not apply a face area cut to the trunk. Dropping small faces
        # disconnects crowns when viewed from the sea or below the cliff.
        keep=leaves|(m==6)|((m==15)&(area>.63))
        if len(f)>60000:
            paired=(np.arange(len(f))//2)%3==0
            keep &= (~leaves | (area>1.6) | paired)
        if d['kind']=='far':keep=(leaves & (area>.68))|(m==6)|((m==15)&(area>1.9))
    elif kind=='prop':keep=leaves|(area>.019)
    elif kind=='boat':
        # Keep the hull, every sail and its lines on large vessels.
        keep=(area>.016) | (m==16) | (m==17) | ((m==20)&(d['params'][3]>12))
        if d['params'][3]>15:keep |= area>.002
    elif kind=='street':keep=(area>.009)|(m!=27)
    elif kind=='tower':keep=leaves|(area>.008)
    out=f[keep]
    if len(pans):out=np.concatenate([out,*pans])
    return v,out

def partition(v,f,d):
    # Per-chunk bounds for frustum tests and sub-centimetre quantization of the lanes.
    if not len(f):return
    if len(f)>27000 and d['kind']!='boat':
        mid=v[f[:,0],:3]
        axis=np.ptp(mid,axis=0).argmax()
        ii=np.argpartition(mid[:,axis],len(f)//2)
        yield from partition(v,f[ii[:len(f)//2]],d)
        yield from partition(v,f[ii[len(f)//2:]],d)
        return
    used,idx=np.unique(f.ravel(),return_inverse=True)
    p=v[used]
    if len(used)>65535:
        yield from partition(v,f[:len(f)//2],d)
        yield from partition(v,f[len(f)//2:],d)
        return
    pos=p[:,[0,2,1]].copy();pos[:,2]*=-1
    norm=p[:,[3,5,4]].copy();norm[:,2]*=-1
    lo=pos.min(0);span=np.maximum(np.ptp(pos,axis=0),.0001)
    pp=np.clip(np.round((pos-lo)*65535/span),0,65535).astype('<u2')
    nn=np.clip(np.round(norm*127),-127,127).astype('i1')
    uv=np.clip(np.round(p[:,6:8]*1024),-32768,32767).astype('<i2')
    rgb=np.clip(np.round(p[:,8:11]*151),0,255).astype('u1')
    # Keep topology compact with wrapped relative 16-bit indices.
    delta=np.diff(idx.ravel(),prepend=0).astype('<u2')
    streams=[pp.T,nn,uv.T,rgb,p[:,11].astype('u1'),delta]
    doc=[d['key'],d['kind'],len(p),len(idx),lo.tolist(),span.tolist(),d.get('params')]
    yield doc,[x.tobytes() for x in streams]

def scene(src,i):
    home=src/f'work/area{i}'
    world=data(home/'world.json')
    sun=np.array(world['sun']);sun/=np.linalg.norm(sun)
    depth=np.full((2048,2048),-10,'f4')
    lightBox=[[0,0,0],[-40,125,478],[-45,144,501],[4,-24,350],[0,-35,365],[-24,47,685]][i]
    plan=[];buffers=[];triangles={};nverts=0
    for d in world['groups']:
        kind=d['kind'];key=d['key']
        if kind=='surf':continue
        if key.startswith('chisel'):key='part'+key[6:]
        with np.load(home/(key+'.npz')) as obj:
            v=obj['v'];f=obj['f'].reshape(-1,3).astype('i4')
        if kind not in ('boat','far','plant','laundry') and d.get('cast'):
            xyz=v[:,:3].copy()
            xyz[:,:2]=((xyz[:,:2]-xyz[:,2:3]*(sun[:2]/sun[2])-lightBox[:2])/lightBox[2]+.5)*2048-.5
            depthmap(xyz,f,depth)
        v,f=mobile(d,v,f)
        assert np.all(np.isfinite(v))
        for meta,stream in partition(v,f,d):
            plan.append(meta);buffers.extend(stream)
            triangles[kind]=triangles.get(kind,0)+meta[3]//3
            nverts+=meta[2]
    obstacles=[]
    if i<5:
        lots=data(home/'parcels.json');post=data(home/'buildings.json')
        assert len(lots)==len(post)
        for a,b in zip(lots,post):
            assert a['key']==b['key'] and a['begin']==b['begin']
            x,y,z=b['xy_h'];w,l=b['size']
            obstacles.append([round(t,4) for t in [x,-y,w-.035,l-.035,max(-3,z-.24),z+a['h'],b['rz']]])
    tide=cv2.imdecode(np.frombuffer((home/'tideline.png').read_bytes(),'u1'),-1)
    shore=cv2.resize(tide[::-1],(1024,1024),interpolation=cv2.INTER_AREA)
    tide=np.rint(np.sqrt(shore.astype('f4')/65535)*255).astype('u1')
    # Split the depths by significance so large flat regions compress well.
    depth=np.clip(np.rint((depth+10)*180),0,65535).astype('<u2')
    buffers.extend([depth.view('u1').reshape(-1,2).T.tobytes(),tide.tobytes()])
    path=data(src/f'controls/flight{i}.json')
    info=dict(meshes=plan,obstacles=obstacles,sun=sun.tolist(),coast=world['seaBox'],turn=world['sky'],lightBox=lightBox,rail=path)
    print(i,'surfaces',len(plan),'vertices',nverts,'triangles',sum(triangles.values()),triangles,flush=True)
    save(str(i),info,buffers)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('studio',type=Path)
    p.add_argument('scenes',nargs='*',type=int)
    args=p.parse_args()
    if not args.scenes:fabrics(args.studio)
    for n in args.scenes or range(1,6):scene(args.studio,n)
