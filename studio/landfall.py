"""5 independently photographed flights through the five matching camera positions.
Each alternate world retains its own physical rigging, actors and sun.
All paths are given in metres and seconds. The camera is continuous in C2.
"""
import numpy as np,math,json
from pathlib import Path
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation
from functools import lru_cache
from surface import V,UP,EAST,NORTH,rotation,around,load_geo,smooth
from trajectory import look
from ships import sailpose
import cabinet
from math import cos,sin,radians
ROOT=Path(__file__).resolve().parent

@lru_cache(None)
def timecode(sc):
    return (cabinet.frame(sc)-1)/60.
@lru_cache(None)
def route(sc):
    rows=json.loads((ROOT/f'controls/approach{sc}.json').read_text(encoding='utf8'))
    match=[];key=0
    for z in rows:
        if isinstance(z,str):
            p=list(cabinet.get(sc)['pose'])
            p[3]+=360.*int(z)
            z=[timecode(sc),*p];key+=1
        match.append(z)
    assert key==1 and match[0][0]==0 and match[-1][0]==60
    q=np.asarray(match,dtype='f8')
    assert q.shape[1]==8 and np.abs(np.diff(q[:,4])).max()<135.
    return CubicSpline(q[:,0],q[:,1:],axis=0,bc_type='natural')

def view(sc,t):
    path=route(sc)
    p=path(t);d=path(t,1)
    r=look(*p[3:6])
    # Retain the exact, surveyed lens centre and rotation during the match.
    m=float(smooth(0.,1.96,abs(t-timecode(sc))))
    m*=.213+.787*min(1.,np.linalg.norm(d[:3])/15.5)
    pos=p[:3]+(r@V([.014*cos(1.91*t)+.003*sin(4.11*t),.011*sin(2.123*t)+.008*cos(2.957*t),.008*cos(1.98*t)]))*m
    axes=look(p[3]+m*.053*cos(1.57*t),p[4]+m*.067*sin(1.31*t),p[5]+m*.097*sin(1.43*t))
    return pos,axes,p[-1]

# Small repositionings for the shoal and for the added headlands in the
# continuous camera take. All deck occupants ride the same launch.
TACKS={2:{14:(-.73,-3.13)},5:{8:(21.,36.37),5:(33.,-57.16),9:(-55.86,-55.86),1:(-40.31,40.31),4:(-19.32,5.18),12:(12.68,-47.33)}}
@lru_cache(None)
def layout(sc):
    data=json.loads((cabinet.folder(sc).parent/'world.json').read_text(encoding='utf8'))
    cfg=cabinet.shifted(sc,data)[0]
    fleet=[g for g in cfg['groups'] if g['kind']=='boat']
    for idx,(x,y) in TACKS.get(sc,{}).items():
        p=cfg['moorings'][idx]
        p[0]+=x;p[1]+=y
        fleet[idx]['params']=list(p)
    cfg['groups']=[d for d in cfg['groups'] if d['kind']!='surf']
    return cfg

def directory(sc):return cabinet.folder(sc).parent/'landfall'

@lru_cache(None)
def world(sc):
    import copy
    cfg=copy.deepcopy(layout(sc))
    index=directory(sc)/'inventory.json'
    if index.exists():
        cfg['groups']+=json.loads(index.read_text(encoding='utf8'))['props']
    return cfg

def geom(sc,d):
    if d['key'].startswith('entry'):
        with np.load(directory(sc)/(d['key']+'.npz')) as npz:return npz['v'],npz['f']
    return cabinet.load_geom(sc,d,load_geo)

def metrics(sc):
    p,r,v=view(sc,timecode(sc))
    p0,r0,v0=cabinet.view(sc)
    assert max(max(abs(p0-p)),np.linalg.norm(r0-r),abs(v0-v))<1.e-10
    ts=np.arange(3601)/60.
    c=route(sc)
    q=c(ts)
    speed=np.linalg.norm(c(ts,1)[:,:3],axis=1)
    accel=np.linalg.norm(c(ts,2)[:,:3],axis=1)
    pivot=abs(c(ts,1)[:,3:6]).max(axis=1)
    path=np.sum(np.linalg.norm(np.diff(q[:,:3],axis=0),axis=1))
    info=dict(scene=sc,matchFrame=cabinet.frame(sc),match=round(timecode(sc),7),length=round(float(path),3),elevation=[round(float(q[:,2].min()),2),round(float(q[:,2].max()),2)],
        minSpeed=round(float(speed.min()),2),maxSpeed=round(float(speed.max()),2),maxAcceleration=round(float(accel.max()),2),maxTurn=round(float(pivot.max()),2),
        minimumAt=round(ts[speed.argmin()],3),accelerationAt=round(ts[accel.argmax()],3))
    return info

# Viewport supports and hardware ride the moving hull. Each mesh is built in
# world space at the exact reference frame, then displaced in SE(3).
RIGS={f'view2_{j+16}':m for j,m in enumerate([0,2,8,15,16,17])}
DISTANT={f'view2_{j+5}':j for j in range(6)}
MOVES=set(RIGS)|set(DISTANT)|{'view1_1'}
@lru_cache(None)
def distant(j):
    from cabinet_set import OFFSHORE
    x,y,length,course=OFFSHORE[j]
    return x,y,course,length,1,(.471,.318,.584,.413,.728,.382)[j],65.+j*3.19
def reach(j,t):
    x,y,h,size,kind,speed,seed=distant(j)
    q=t-timecode(2)
    c=V([x,y,-.012])+V([cos(h),sin(h),0.])*speed*q
    c[2]+=.062*sin(q*(1.36+.0353*j))+.024*sin(q*2.063)
    bank=.026*sin(1.311*q)+.042*sin(.43*q)
    pitch=.022*sin(q*(1.118+.031*j))
    a=h+.051*sin(q*(.16+.011*j))
    return c,rotation(a)@around(EAST,bank)@around(NORTH,pitch)
@lru_cache(None)
def anchor(key):
    if key=='view1_1':return np.array([*cabinet.get(1)['pose'][:2],0.]),np.eye(3)
    if key in DISTANT:return reach(DISTANT[key],timecode(2))
    return sailpose(world(2)['moorings'][RIGS[key]],timecode(2))

def skiff(t):
    dt=t-timecode(1)
    p,r=anchor('view1_1')
    # Forward motion is in the direction of the bow. A gentle turn to port
    # leaves the northern approach clear of the bobbing harbour boats.
    h=radians(1.814)
    forward=V([sin(h),cos(h),0])
    right=V([cos(h),-sin(h),0])
    w=2.17
    pos=p+forward*(dt*w)+right*(.637*sin(dt*.263)+.078*sin(dt*.747))
    pos[2]=.062*sin(2.194*dt)+.035*sin(3.262*dt)+.05*sin(.817*dt)
    roll=.035*sin(dt*1.813)+.022*sin(dt*.927)
    pitch=.0211*sin(2.06*dt)+.0111*sin(1.47*dt)
    return pos,rotation(-.043*sin(dt*.279))@around(forward,roll)@around(right,pitch)

@lru_cache(None)
def inverse_bind(key):
    return np.linalg.inv(np.asarray(anchor(key)[1],dtype='f8'))
def mount(key,t):
    origin,start=anchor(key)
    if key in DISTANT:p,r=reach(DISTANT[key],t)
    elif key=='view1_1':p,r=skiff(t)
    else:p,r=sailpose(world(2)['moorings'][RIGS[key]],t)
    g=np.asarray(r,dtype='f8')@inverse_bind(key)
    return p-g@origin,g

if __name__=='__main__':
    import sys
    for i in list(map(int,sys.argv[1:])) or range(1,6):print(metrics(i))

@lru_cache(None)
def dragoncurve():
    rows=json.loads((ROOT/'controls/wyrm.json').read_text(encoding='utf8'))
    t0=timecode(5)
    rows[rows.index('match')]=[t0,*cabinet.crossing(5)[0]]
    path=V(rows)
    return CubicSpline(path[:,0],path[:,1:],axis=0,bc_type='natural')

def airborne_pose(t):
    from beasts import dragon_path
    from surface import unit
    curve=dragoncurve()
    fwd=unit(curve(t,1))
    side=unit(np.cross(fwd,UP))
    up=np.cross(side,fwd)
    # The same wing skeleton and beat. Bank and acceleration are now in the
    # companion bay's world, and a broad glide carries the animal across the sun.
    roll=np.clip(np.arctan2(np.dot(curve(t,2),side),19.34),-.841,.841)+.047*sin(1.23*t)
    r=np.stack([fwd,cos(roll)*up+sin(roll)*side,cos(roll)*side-sin(roll)*up],1)
    ph,pow0=dragon_path(t)[2:4]
    p=curve(t)+up*(.12*sin(t*.96)-.34*cos(ph-.48)*pow0)
    return p,r

@lru_cache(None)
def correction():
    t=timecode(5)
    p0,r0=cabinet.crossing(5)
    p,r=airborne_pose(t)
    return p0-p,Rotation.from_matrix(r0@r.T).as_rotvec()

def dragon(t):
    p,r=airborne_pose(t)
    s=(t-timecode(5))/2.61
    if abs(s)<1.:
        d,tilt=correction()
        blend=(1.-s*s)**3
        p+=d*blend
        r=Rotation.from_rotvec(tilt*blend).as_matrix()@r
    return p,r

