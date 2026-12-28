"""Tide / Flight. Metres. The bay is in XY and Z is above the water surface.
The vertex streams are position, normal, UV, brush colour, material and animation data.
"""
from math import sin,cos,radians,pi,sqrt,atan2,acos,ceil,floor
from pathlib import Path
import json,os,sys,time,gc,math
from functools import lru_cache
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
V=lambda a:np.asarray(a,dtype=np.float64)
UP=V([0,0,1]);EAST=V([1,0,0]);NORTH=V([0,1,0])
TAU=pi*2
MATERIALS=['Solid','Stucco','Stone masonry','Terracotta','Limestone','Bone','Cedar','Palazzo A','Palazzo B','Iron','Brass','Rose','Lilac','Olive','Cypress','Grass','Laundry','Canvas','Basalt','Glass','Cord','Lamp','Wing','Feather','Spray','Scale','Petal','Coarse plaster','Scree','Slate','Wet rock','Throat plates','Horn tip','People','Whitewater','Dew']
(SOLID,STUCCO,STONE,TILES,CHALK,BONE,WOOD,HOME,HOME2,IRON,GOLD,PINK,LILAC,OLIVE,CYPRESS,GRASS,CLOTH,SAIL,CAVE,WINDOW,ROPE,LAMP,MEMBRANE,FEATHER,SPRAY,SCALE,PETAL,WEAR,SCREE,SLATE,WET,THROAT,HORN,HUMAN,SURF,DEW)=range(len(MATERIALS))
def len3(x):return np.linalg.norm(x,axis=-1,keepdims=True)
def unit(x):
    a=V(x);return a/np.maximum(len3(a),1.e-9)
def blend(a,b,t):return a+(b-a)*t
def smooth(a,b,v):
    q=np.clip((v-a)/(b-a),0,1);return q*q*(3.-2.*q)
@lru_cache(320)
def rgb(hex):
    if hex.startswith('#'):hex=hex[1:]
    return np.array([int(hex[i:i+2],16) for i in range(0,6,2)],'f4')/255
def tint(c):return rgb(c) if isinstance(c,str) else c
def rotation(angle):
    c,s=cos(angle),sin(angle)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]],'f4')
def around(axis,angle):
    i,j,k=unit(axis)
    m=V([[0,-k,j],[k,0,-i],[-j,i,0]])
    return np.eye(3)+sin(angle)*m+(1.-cos(angle))*(m@m)
def frame(axis,up=UP):
    d=unit(axis)
    if abs(d@up)>.994:up=EAST
    side=unit(np.cross(d,up));return np.column_stack([side,d,np.cross(side,d)])
def spline(p,n,close=False):
    p=V(p)
    if close:p=np.vstack([p,p[0:1]])
    l=np.r_[0.,np.cumsum(np.maximum(1.e-5,np.linalg.norm(np.diff(p,axis=0),axis=1)))]
    return CubicSpline(l,p,axis=0,bc_type='periodic' if close else 'natural')(np.linspace(0.,l[-1],n,endpoint=not close))
def wobbly(x,y,seed=0.,j=4):
    # Continuous multi-octave gradient field, deterministic for shared boundaries.
    a0=np.zeros_like(x+y);scale=1.
    for i in range(j):
        f=seed+12.34*i
        def val(x,y):
            p=np.sin(x*1.77+y*.45+f)+np.cos(-x*.51+y*1.3-f*2)+np.cos(x*.638+y*1.73+f*.7)
            return p*(.49*scale)
        a0+=val(x,y)
        x,y=x*1.755-y*1.12,x*1.12+y*1.755
        scale*=.469
    return a0
@lru_cache(512)
def grid(w,h):
    a=np.arange(w*h,dtype='i4').reshape(h,w)[:-1,:-1].reshape(-1,1)
    return (a+np.array([0,1,w+1,0,w+1,w],'i4')).reshape(-1,3)
def planes(p,axis):
    return np.gradient(p,axis=axis)
@lru_cache(512)
def coords(w,h):
    return np.stack(np.meshgrid(np.linspace(0,1,w,dtype='f4'),np.linspace(0,1,h,dtype='f4')),-1)
quadf=np.array([[0,1,2],[0,2,3]],'i4')
quv=np.array([[0,1],[1,1],[1,0],[0,0]],'f4')
# Counterclockwise faces, first two points on the bottom of each vertical wall.
cube=np.array([
[[-1,-1,-1],[1,-1,-1],[1,-1,1],[-1,-1,1]],
[[1,-1,-1],[1,1,-1],[1,1,1],[1,-1,1]],
[[1,1,-1],[-1,1,-1],[-1,1,1],[1,1,1]],
[[-1,1,-1],[-1,-1,-1],[-1,-1,1],[-1,1,1]],
[[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],
[[-1,1,-1],[1,1,-1],[1,-1,-1],[-1,-1,-1]]],'f4')*.5
cn=np.array([[0,-1,0],[1,0,0],[0,1,0],[-1,0,0],[0,0,1],[0,0,-1]],'f4')[:,None,:]
cbf=np.concatenate([quadf+4*i for i in range(6)])
I=np.eye(3)
class Shape:
    def __init__(self,name='main',detail=1):
        self.name=name
        self.detail=detail
        self.chunks=[];self.faces=[];self.n=0;self.tris=0
        self.origin=np.zeros(3);self.axes=I
    def local(self,xyz=(0,0,0),rot=0.):
        self.origin=V(xyz)
        self.axes=rotation(rot) if np.isscalar(rot) else rot
        return self
    def push(self,pos,n,uv,colour,material,fx,f):
        a=np.empty((*pos.shape[:-1],16),'f4')
        a[...,:3]=pos@self.axes.T+self.origin
        a[...,3:6]=n@self.axes.T
        a[...,6:8]=uv
        a[...,8:11]=tint(colour)
        a[...,11]=material
        a[...,12:16]=fx
        a=a.reshape(-1,16)
        self.chunks.append(a)
        self.faces.append(np.asarray(f,dtype='i4').reshape(-1,3)+self.n)
        self.n+=len(a);self.tris+=len(f)
        if len(self.faces)>=2400:
            # Compact occasionally to avoid retaining the Python construction graph.
            self.chunks[-2050:]=[np.concatenate(self.chunks[-2050:])]
            self.faces[-2050:]=[np.concatenate(self.faces[-2050:])]
    def patch(self,p,m=SOLID,c=1.,uv=None,N=None,fx=0,smooth_norm=0):
        p=V(p);h,w=p.shape[:2]
        if uv is None:uv=coords(w,h)
        if N is None:
            N=unit(np.cross(planes(p,1),planes(p,0)))
            if smooth_norm:
                from scipy.ndimage import gaussian_filter
                N=unit(gaussian_filter(N,(smooth_norm,smooth_norm,0)))
        self.push(p,N,uv,c,m,fx,grid(w,h))
    def face(self,p,m=SOLID,c=1.,uv=None,n=None,fx=0):
        p=V(p)
        if n is None:
            a=p[1]-p[0];b=p[2]-p[0]
            n=unit([a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]])
        if uv is None:uv=quv[:len(p)]
        self.push(p,n,uv,c,m,fx,quadf[:len(p)-2])
    def box(self,org,size,m=SOLID,c=1.,r=None,fx=0,uvscale=0):
        s=V(size)
        pts=cube*s
        nn=cn
        if r is not None:
            a=rotation(r) if np.isscalar(r) else r
            pts=pts@a.T;nn=nn@a.T
        uv=quv
        if uvscale:
            u,v,w=s
            uv=quv*(V([[u,w],[v,w],[u,w],[v,w],[u,v],[u,v]])[:,None,:]/uvscale)
        self.push(pts+V(org),nn,uv,c,m,fx,cbf)
    def beam(self,a,b,w,h=None,m=WOOD,c=1.,r=0.):
        a,b=V(a),V(b);t=b-a
        rot=frame(t)
        if r:rot=around(t,r)@rot
        self.box((a+b)*.5,[w,np.linalg.norm(t),h or w],m,c,rot)
    def tube(self,path,r,m=SOLID,c=1.,sides=9,uvlen=0.,up=UP,fx=0.,squash=1.,twist=0.,rough=0.,phase=0.):
        path=V(path);d=unit(np.gradient(path,axis=0))
        # Parallel transport. A single fixed up-vector can flip nearly vertical spires.
        a=np.cross(d,up)
        if np.min(len3(a))<.12:
            ref=np.eye(3)[np.argmin(np.max(abs(d),axis=0))]
            a=np.cross(d,ref)
        a=unit(a)
        if len(d)>2:
            flips=np.where(np.sum(a[:-1]*a[1:],axis=1)<0.,-1.,1.)
            a[1:]*=np.cumprod(flips)[:,None]
        b=unit(np.cross(a,d))
        u=coords(sides+1,len(path))
        t=u[...,0]*TAU+phase+u[...,1]*twist
        radius=np.asarray(r).reshape(-1,1,1)
        co,si=np.cos(t)[...,None],np.sin(t)[...,None]
        radial=co*a[:,None]+si*b[:,None]*np.asarray(squash).reshape(-1,1,1)
        if rough:
            sca=1.+rough*(.5*np.sin(7.*t+.36*np.cos(u[...,1]*22.))+.23*np.cos(4.*t+u[...,1]*8.)+.25*np.sin(t*3.+u[...,1]*4.))
            radial*=sca[...,None]
        pts=path[:,None]+radial*radius
        uv=u[...,[1,0]].copy()
        if uvlen:uv[...,0]*=uvlen
        # Orthonormal derivatives retain the changing taper at the tip.
        tangent=np.gradient(pts,axis=0)
        norm=unit(np.cross(-si*a[:,None]+co*b[:,None]/np.asarray(squash).reshape(-1,1,1),tangent))
        sign=np.where(np.sum(norm*radial,axis=-1,keepdims=True)<0.,-1.,1.)
        self.patch(pts,m,c,uv,norm*sign,fx)
    def ellipse(self,center,r,m=SOLID,c=1.,N=10,rmat=None,noise=0.,seed=0.,fx=0):
        uv=coords(2*N+1,N+1)
        lon,lat=(uv[...,0]*TAU),(uv[...,1]-.5)*3.14097
        d=np.stack([np.cos(lon)*np.cos(lat),np.sin(lon)*np.cos(lat),np.sin(lat)],-1)
        co=d*V(r)
        if noise:
            f=wobbly(d[...,0]*2.+d[...,2],d[...,1]*2.-d[...,2]*1.877,seed,j=4)
            co=co*(1.+noise*f[...,None])
        if rmat is not None:co=co@rmat.T
        self.patch(co+V(center),m,c,uv,fx=fx)
    def copy(self,chunk,org=(0.,0.,0.),r=I,scale=1.,cc=1.):
        a,f=chunk
        m=r@self.axes.T if False else self.axes@r
        o=a.copy()
        o[:,:3]=(a[:,:3]*scale)@m.T+(self.origin+self.axes@org)
        o[:,3:6]=a[:,3:6]@m.T
        o[:,8:11]*=cc
        self.chunks.append(o);self.faces.append(f+self.n)
        self.n+=len(a);self.tris+=len(f)
    def finish(self):
        if not self.n:return np.empty((0,16),'f4'),np.empty((0,3),'i4')
        return np.vstack(self.chunks),np.vstack(self.faces)
class World:
    def __init__(self,sc):
        self.sc=sc
        self.root=Path('work/area%d'%sc)
        self.root.mkdir(exist_ok=True)
        self.groups=[]
        self.n=self.tris=0
        self.moorings=[]
    def save(self,shape,kind='land',key=None,params=None,collision=True,cast=True):
        if not shape.n:return
        index=len(self.groups)
        a,f=shape.finish()
        assert np.isfinite(a).all(),shape.name
        low=a[:,:3].min(0);high=a[:,:3].max(0)
        data=dict(name=shape.name,kind=kind,key=key or ('part%03d'%index),count=len(a),
               triangles=len(f),low=low.tolist(),high=high.tolist(),params=params,collision=collision,cast=cast)
        np.savez(self.root/(data['key']+'.npz'),v=a,f=f)
        self.groups.append(data)
        self.n+=len(a);self.tris+=len(f)
        print('%d. %-24s  %8d verts, %8d triangles'%(index,shape.name,len(a),len(f)),flush=True)
    def write(self,**kw):
        cfg=dict(scene=self.sc,groups=self.groups,moorings=self.moorings,**kw)
        (self.root/'world.json').write_text(json.dumps(cfg,indent=2,ensure_ascii=False),encoding='utf8')
        print('WORLD',self.sc,self.n,'vertices',self.tris,'triangles',flush=True)
        return cfg
def load_geo(sc,part):
    with np.load('work/area%d/%s.npz'%(sc,part['key'])) as d:
        return d['v'],d['f']
