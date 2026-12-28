"""Alternate reference cameras. Metric scouting data, distinct from the moving
camera. Optional set extensions are added to this linked view and never occlude
the flight. Nothing is composited from the original reference pixels."""
from pathlib import Path
import sys,json
import numpy as np
BASE=Path(__file__).resolve().parent
def get(sc):
    return json.loads((BASE/'controls/cameos.json').read_text(encoding='utf8'))[sc]
def folder(sc):return BASE/'work'/f'area{sc}'/'cabinet'
def config(sc):return folder(sc)/'inventory.json'
def frame(sc):
    return 1+round(get(sc)['time']*60)
def view(sc,shift=0):
    from trajectory import look
    p=get(sc)['pose']
    x=np.array(p[:3])
    ax=look(*p[3:6])
    return x,ax,p[6]
def crossing(sc):
    from surface import around,rotation,EAST,NORTH,V
    from math import radians,tan
    lens,axes,vf=view(sc)
    u,v,d,yaw,tilt,bank=get(sc)['flight']
    hf=2.*tan(.5*radians(vf))
    pos=lens+d*(axes@V([(u-.5)*.5625*hf,(.5-v)*hf,1.]))
    align=rotation(radians(yaw))@around(NORTH,-radians(tilt))
    align=align@V([[1.,0.,0.],[0.,0.,-1.],[0.,1.,0.]])@around(EAST,radians(bank))
    return pos,align

def motions(sc):
    """Physical aperture centre, orthonormal pose and focal geometry in Blender."""
    from scipy.spatial.transform import Rotation
    pos,ax,fov=view(sc)
    q=Rotation.from_matrix(ax*np.array([1.,1.,-1.])[None,:]).as_quat()
    params=dict(camera=pos.tolist(),orientation=q[[3,0,1,2]].tolist(),vfov=fov,frame=frame(sc))
    if 'flight' in get(sc):
        x,m=crossing(sc)
        rq=Rotation.from_matrix(m).as_quat()[[3,0,1,2]]
        params['creature']={'position':x.tolist(),'rotation':rq.tolist()}
    return params
def objects(sc):
    desc=json.loads(config(sc).read_text(encoding='utf8'))
    for item in desc['extra']:
        with np.load(folder(sc)/(item['key']+'.npz')) as md:
            yield item,md['v'],md['f']
def load_geom(sc,item,default):
    if item['key'].startswith('view'):
        with np.load(folder(sc)/(item['key']+'.npz')) as f:return f['v'],f['f']
    return default(sc,item)
def photo_file(sc,preview=False):
    tag='%02d_%s'%(sc,get(sc)['title'])
    return BASE.parent/'05_放映资料'/'原画机位'/(tag+('_预览.jpg' if preview else '_8K.png'))

def generate(sc):
    from cabinet_set import props
    dest=folder(sc);dest.mkdir(parents=True,exist_ok=True)
    listing={**station(sc),'extra':[]}
    for j,(mesh,category) in enumerate(props(sc)):
        v,f=mesh.finish()
        assert len(v) and len(f) and np.isfinite(v).all()
        assert (f>=0).all() and f.max()<len(v)
        key=f'view{sc}_{j}'
        listing['extra'].append(dict(name=mesh.name,kind=category,key=key,triangles=len(f),
               count=len(v),cast=True,params=None,collision=False,low=v[:,:3].min(0).tolist(),high=v[:,:3].max(0).tolist()))
        np.savez_compressed(dest/(key+'.npz'),v=v,f=f)
        print(key,mesh.name,len(f),flush=True)
    config(sc).write_text(json.dumps(listing,indent=1,ensure_ascii=False),encoding='utf8')

def shifted(sc,world,additions=True):
    """Independent transform list for the still. Crew share their vessel's
    displacement, so their contact with the moving deck stays unchanged."""
    import copy
    from residents import CREW
    world=copy.deepcopy(world)
    design=get(sc)
    world['sun']=design.get('sun',world['sun'])
    omit=design.get('omit',[])
    shifts={int(k):p for k,p in design.get('shifts',{}).items()}
    for k,(dx,dy) in shifts.items():
        world['moorings'][k][0]+=dx
        world['moorings'][k][1]+=dy
    moored={};boat=-1;groups=[]
    for k,item in enumerate(world['groups'],1):
        if item['kind']=='boat':
            boat+=1
            assert k not in omit
            item['params']=list(world['moorings'][boat])
            if boat in shifts:moored[str(k)]=shifts[boat]
        if k not in omit:groups.append(item)
    assert boat+1==len(world['moorings'])
    for j,(idx,*_) in enumerate(CREW.get(sc,[])):
        if idx in shifts:moored['Crew%02d'%j]=shifts[idx]
    if additions:
        catalog=json.loads(config(sc).read_text(encoding='utf8'))
        groups+=catalog['extra']
    world['groups']=groups
    return world,moored


def station(sc):
    cfg=json.loads((folder(sc).parent/'world.json').read_text(encoding='utf8'))
    return {'design':get(sc),**motions(sc),'offsets':shifted(sc,cfg,False)[1]}
def reindex(sc):
    p=config(sc)
    old=json.loads(p.read_text(encoding='utf8'))
    current={**station(sc),'extra':old['extra']}
    assert current['design']['pose']==old['design']['pose']
    p.write_text(json.dumps(current,indent=1,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':
    for sc in map(int,sys.argv[1:] or range(1,6)):generate(sc)

