"""Entry edition • five matching flights. Every exposure is rendered from
new camera samples, using the study geometry and additional physical supports.
"""
import math,json,os,sys,argparse,hashlib
from pathlib import Path
from types import SimpleNamespace
from contextlib import contextmanager
import numpy as np
import cabinet,cabinet_print,film,render,fliers,lighting
import landfall,entry_optics,entry_birds,longlight
from surface import V,rotation
from ships import sailpose
ROOT=landfall.ROOT
os.chdir(ROOT)
entry_birds.mount()

@contextmanager
def set_at(sc,survey=False):
    cfgfile='work/area%d/world.json'%sc
    cfg=json.loads(json.dumps(landfall.world(sc),ensure_ascii=False))
    # Mounted geometry casts into the moving shadow atlas. The parent class
    # builds its static shadows before the sequence starts.
    for d in cfg['groups']:
        if d['kind']=='far':
            d['cast']=True
        if d['key'] in landfall.MOVES:
            d['cast']=False
            d['kind']='actor'
    cfgstr=json.dumps(cfg)
    ambient=render.ambient
    old=os.environ.get('TIDE_BOUNCE')
    os.environ['TIDE_BOUNCE']='_entry'
    with cabinet_print.study(sc):
        read0=render.read
        try:
            render.read=lambda f:cfgstr if f==cfgfile else entry_optics.grade(f,read0(f),sc)
            import mineral
            render.load_geo=lambda k,d:mineral.with_light(k,d,landfall.geom(k,d))
            render.ambient=lambda parent,uni,n:ambient(parent,uni,54 if survey else 96)
            yield cfg
        finally:
            render.ambient=ambient
            if old is None:os.environ.pop('TIDE_BOUNCE',None)
            else:os.environ['TIDE_BOUNCE']=old

from optics import OceanGrid
class EntryFrame(OceanGrid,render.Frame):
    mirror_scale=.896
    moving_side=4096

    def littoral(self,coast,n):
        original=self.land
        self.land=[o for o in original if o.d['key'] not in landfall.MOVES and o.d['kind']!='surf']
        try:return super().littoral(coast,4096 if self.w>=850 else 2048)
        finally:self.land=original
    def depth(self,field,n):
        return super().depth(field,(8192 if n==6144 else 6144) if self.w>=850 else (4096 if n==6144 else 3072))
    def moving_Shadow(self,eye,axes,t):
        super().moving_Shadow(eye,axes,t)
        longlight.update(self,t)
    def __init__(self,ctx,sc,w,h,preview=0,high=False,export=False):
        if w<850:
            self.moving_side=2560
            self.mirror_scale=.625
        with set_at(sc,w<900) as scene:
            super().__init__(ctx,sc,w,h,preview,high,export)
        self.rigid=[ob for ob in self.static if ob.d['key'] in landfall.MOVES]
        self.static=[ob for ob in self.static if ob.d['key'] not in landfall.MOVES]
        self.land=[ob for ob in self.land if ob.d['key'] not in landfall.MOVES]
        longlight.start(self,w>=850)
        q=cabinet.get(sc)['clouds'][0]
        if q!=['','vault','nimbus','spire','nimbus','spire'][sc]:
            old=self.textures['skyMap']
            self.textures['skyMap']=render.texmap(ctx,'tex/'+q+'.png')
            old.release()
        if sc==1:
            self.skiff=SimpleNamespace(d={'params':[0.,0.,0.,7.216,0,2.17,213.41]})
            self.wake.vessel=self.vessel+[self.skiff]
        if sc==2:
            from cabinet_set import OFFSHORE
            assert len(OFFSHORE)==6
            self.keels=list(OFFSHORE)
            old=self.textures['farMap']
            self.textures['farMap']=render.texmap(ctx,'tex/nimbus.png')
            old.release()
        if sc==5:
            show=self.cast.show
            def expose(tag,mesh,position=None,rotation=None):
                if tag=='Wyvern':position,rotation=landfall.dragon(self.frame_time)
                return show(tag,mesh,position,rotation)
            self.cast.show=expose
        print('Entry',sc,'mounted',len(self.rigid),'reference frame',cabinet.frame(sc),ctx.error,flush=True)
    def animate(self,t):
        self.frame_time=t
        super().animate(t)
        for prop in self.rigid:
            prop.pos,prop.ori=landfall.mount(prop.d['key'],t)
            self.actors.append(prop)
        if self.sc==1:
            c,r=landfall.skiff(t)
            self.skiff.pos=c
            yaw=math.radians(1.814)
            self.skiff.ori=r@rotation(math.pi/2.-yaw)
            render.uni(self.sea,shipOrigin=c)
            render.mat(self.sea,'shipLocal',(r@rotation(-yaw)).T)
        if self.sc in (3,4,5):
            s=self.vessel[0]
            render.uni(self.sea,leadKeel=(*s.pos[:2],s.d['params'][3],math.atan2(s.ori[1,0],s.ori[0,0])))
        if self.sc==2:
            k=[]
            for j,(_,_,L,_) in enumerate(self.keels):
                p,r=landfall.reach(j,t)
                k.append((*p[:2],L,math.atan2(r[1,0],r[0,0])))
            for j in [19,27,28,29,30]:
                hull=self.vessel[j]
                k.append((*hull.pos[:2],hull.d['params'][3],math.atan2(hull.ori[1,0],hull.ori[0,0])))
            self.sea['farKeel'].write(np.asarray(k,'f4').tobytes())
    def render(self,t,*a,**kw):
        if not kw.get('camera'):kw['camera']=landfall.view(self.sc,t)
        return super().render(t,*a,**kw)

ClearPlate=film.Shutter

film.Frame=EntryFrame
film.Shutter=ClearPlate
film.flightRoute=landfall.route

def survey(sc,a):
    ctx=render.make_context()
    t=a.times or np.arange(.0,59.99,a.every).tolist()
    w=a.width;h=round(w*16/9.)
    if a.sheet>0:
        frame=EntryFrame(ctx,sc,w,h)
        images=[]
        for j,u in enumerate(t):
            im=frame.rgb(u)
            images.append(render.cv2.resize(im,(a.sheet,round(16*a.sheet/9)),interpolation=render.cv2.INTER_AREA))
            if a.stills:render.cv2.imwrite(f'check/{a.tag}{sc}_{u:06.2f}.png',im[:,:,::-1])
        render.sheet(images,'check/%s%d.jpg'%(a.tag,sc),a.columns,a.sheet,['%.2f'%u for u in t])
    else:
        task=ClearPlate(ctx,sc,w,h,a.samples,a.angle)
        for u in t:
            data=task.render(u)
            assert len(data)==w*h*6
            cabinet_print.png(data,ROOT/'check'/f'{a.tag}{sc}_{u:06.2f}.png',w,h)
    assert ctx.error=='GL_NO_ERROR'
    ctx.release()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('sc',type=int,choices=range(1,6))
    p.add_argument('--start',type=float,default=0.)
    p.add_argument('--step',type=float,default=1.)
    p.add_argument('--count',type=int,default=3600)
    p.add_argument('--fps',type=int,default=60)
    p.add_argument('--angle',type=float,default=151.)
    p.add_argument('--width','-w',type=int,default=2160)
    p.add_argument('--samples','-s',type=int,default=47)
    p.add_argument('--cq',type=int,default=11)
    p.add_argument('--tag',type=str,default='inlet')
    p.add_argument('--mode','-m',type=int,default=0)
    p.add_argument('--h264',action='store_true')
    p.add_argument('--cool',type=int,default=77)
    p.add_argument('--resume',action='store_true')
    p.add_argument('--survey',action='store_true')
    p.add_argument('--stills',action='store_true')
    p.add_argument('--times','-t',type=float,nargs='+')
    p.add_argument('--every','-e',type=float,default=1.)
    p.add_argument('--sheet',type=int,default=0)
    p.add_argument('--columns',type=int,default=6)
    a=p.parse_args()
    if a.survey:survey(a.sc,a)
    else:
        if a.width>=2160 and a.sc in [3,4]:
            assert (ROOT/f'work/area{a.sc}/sunbounce_entry.npz').exists()
        film.encode(a.sc,a)
