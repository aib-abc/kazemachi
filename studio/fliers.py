"""Time-continuous volumetric cast. Wing motion is an articulated mesh.
The shutter linearly interpolates surfaces between 60 Hz poses in local space
and reapplies the exact analytic trajectory at every subframe."""
from surface import *
from beasts import dragon,dragon_path,gull
from airlife import airborne
from breeze import breeze
from campana import bells
from residents import occupants
def convert(arr):
    v,f=arr
    out=np.zeros((len(v),16),'f4')
    out[:,:6]=v[:,:6]
    out[:,6:8]=v[:,10:12]
    out[:,8:11]=v[:,6:9]
    out[:,11]=np.take([SOLID,SCALE,MEMBRANE,LAMP,FEATHER,PETAL,31,32],v[:,9].astype(int))
    return out,f
SCALE_WYVERN=1.173
@lru_cache(5)
def wingpose(i):
    v,f=convert(dragon(i/60.,True))
    v[:,:3]*=SCALE_WYVERN
    return v,f
def surfaceAt(t):
    frame=t*60.
    k=int(math.floor(frame))
    a,f=wingpose(k)
    if frame-k<.0001:return a,f
    b,_=wingpose(k+1)
    return a+(b-a)*(frame-k),f
def flying(t):
    v,f=surfaceAt(t)
    pos,rot=dragon_path(t)[:2]
    a=v.copy();a[:,:3]=a[:,:3]@rot.T+pos;a[:,3:6]=a[:,3:6]@rot.T
    return a,f
class Company:
    def __init__(self,parent,Draw):
        self.draw=Draw
        self.parent=parent
        self.live={}
        self.sc=parent.sc
    def show(self,tag,mesh,position=None,rotation=None):
        if tag not in self.live:
            self.live[tag]=self.draw(self.parent,dict(name=tag,kind='actor',cast=False),*mesh,dynamic=True)
        ob=self.live[tag]
        ob.vb.write(memoryview(np.ascontiguousarray(mesh[0])))
        ob.pos=V([0.,0.,0.]) if position is None else position
        ob.ori=I if rotation is None else rotation
        self.parent.actors.append(ob)
    def update(self,t):
        self.parent.actors.clear()
        airborne(self,self.sc,t)
        breeze(self,self.sc,t)
        if self.sc==1:bells(self,t)
        occupants(self,self.sc,t)
        if self.sc==5 and t>=15.:
            p,r=dragon_path(t)[:2]
            self.show('Wyvern',surfaceAt(t),p,r)
