"""Continuous six-axis FPV paths. Keys are seconds, east, north, altitude,
heading clockwise from North, elevation, right bank, vertical angle of view."""
import numpy as np,json,math
from math import sin,cos,radians,pi
from pathlib import Path
from functools import lru_cache
from scipy.interpolate import CubicSpline
from surface import unit,V,UP
@lru_cache(8)
def route(i):
    j=json.loads(Path('controls/flight%d.json'%i).read_text())
    q=np.asarray(j,dtype=float)
    return CubicSpline(q[:,0],q[:,1:],axis=0,bc_type='natural')
def look(yaw,pitch,bank):
    a,b,c=np.deg2rad([yaw,pitch,bank])
    ca,sa,cb,sb,cc,sc=cos(a),sin(a),cos(b),sin(b),cos(c),sin(c)
    forward=np.array([sa*cb,ca*cb,sb])
    starboard=np.array([ca,-sa,0.])
    top=np.cross(starboard,forward)
    return np.stack([cc*starboard-sc*top,cc*top+sc*starboard,forward],axis=1)
def view(sc,t):
    p=route(sc)(t); d=route(sc)(t,1)
    pos=p[:3].copy()
    axes=look(*p[3:6])
    # Low-amplitude air motion responds to the flight conditions. The camera has
    # a damped support, with no handheld shake.
    speed=np.linalg.norm(d[:3])
    env=(.26+.74*min(1.,speed/15.))*(.76+.24*cos(.29*t))
    pos+=axes@V([.011*sin(2.024*t)+.004*sin(5.1*t),.014*cos(1.732*t)+.006*sin(2.511*t),.008*cos(2.13*t)])*env
    b=look(p[3]+.049*sin(1.53*t)*env,p[4]+.075*cos(1.29*t)*env,p[5]+.116*cos(t*1.638)*env)
    return pos,b,p[-1]
def project(p,camera,ar=9./16.):
    pos,b,vf=camera
    q=(V(p)-pos)@b
    tan=math.tan(math.radians(vf)*.5)
    return np.stack([.5+.5*q[...,0]/(ar*tan*q[...,2]),.5-.5*q[...,1]/(tan*q[...,2]),q[...,2]],axis=-1)
def stats(sc):
    r=route(sc)
    t=np.linspace(0.,60.,3601)
    p=r(t);v=r(t,1);a=r(t,2)
    pathlen=np.sum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))
    z=p[:,2]
    print('Path',sc,round(pathlen,1),'m','altitude',round(z.min(),2),round(z.max(),2),'lowest at',t[np.argmin(z)],'speeds m/s',np.round(np.percentile(np.linalg.norm(v[:,:3],axis=1),[0,50,100]),1),'accel',round(np.linalg.norm(a[:,:3],axis=1).max(),2),'bank',np.max(abs(p[:,5])))
if __name__=='__main__':
    for i in range(1,6):
        if Path('controls/flight%d.json'%i).exists():stats(i)
