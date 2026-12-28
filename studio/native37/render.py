"""Tide • Flight. GPU renderer for a continuous, fully traversable environment.
Materials are brush-painted albedo maps. All opaque occlusion, depth and light
projection, wind deformation, waves, reflections, wakes and motion use scene space.
"""
import numpy as np, moderngl as gl, cv2, argparse, sys, os, time, json, math, subprocess
from pathlib import Path
from surface import V, UP, I, unit, smooth, grid, load_geo
from trajectory import view
from ships import sailpose
from lighting import ambient
from wake import Wakes
from weather import volume
from fliers import Company
cv2.setNumThreads(2)
quad='''#version 430
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}
'''
def make_context():
    ctx=gl.create_standalone_context(require=430)
    print(ctx.info['GL_RENDERER'],ctx.info['GL_VERSION'],flush=True)
    return ctx
def mat(pr,key,a):
    if key in pr:pr[key].write(np.asarray(a,'f4').T.copy().tobytes())
def uni(pr,**kw):
    for key,val in kw.items():
        if key in pr:
            if isinstance(val,(tuple,list,np.ndarray)):val=tuple(float(v) for v in val)
            elif isinstance(val,np.floating):val=float(val)
            pr[key].value=val
def read(path):
    return Path(path).read_text(encoding='utf8')+'\n'
def clamp(tex):
    tex.repeat_x=tex.repeat_y=False
    return tex
def setupTex(tex,level=8,aniso=1,repeat=False):
    if not repeat:clamp(tex)
    if level:
        tex.build_mipmaps(max_level=level)
        tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
        tex.anisotropy=aniso
    else:tex.filter=(gl.LINEAR,gl.LINEAR)
    return tex
def texmap(ctx,file,repeat=False):
    im=cv2.imread(str(file),cv2.IMREAD_UNCHANGED)
    if im is None:raise RuntimeError(str(file))
    im=cv2.cvtColor(im,cv2.COLOR_BGRA2RGBA if im.shape[2]==4 else cv2.COLOR_BGR2RGB)
    return setupTex(ctx.texture((im.shape[1],im.shape[0]),im.shape[2],im.tobytes()),8,4,repeat)
class Draw:
    def __init__(self,parent,d,v,f,dynamic=False):
        self.d=d;self.ctx=ctx=parent.ctx
        self.vb=ctx.buffer(v.tobytes(),dynamic=dynamic)
        self.ib=ctx.buffer(f.tobytes())
        self.data=[(self.vb,'3f 3f 2f 3f 1f 4f','pos','norm','uv_in','tint','matid','params')]
        self.geo=ctx.vertex_array(parent.ob,self.data,self.ib,skip_errors=True)
        if d['cast'] or d['kind'] in ('boat','actor'):
            self.shad=ctx.vertex_array(parent.sdp,self.data,self.ib,skip_errors=True)
        self.pos=V([0,0,0]); self.ori=I
    def draw(self,pr,shadow=False):
        uni(pr,offset=self.pos)
        mat(pr,'rotation',self.ori)
        if shadow:self.shad.render()
        else:self.geo.render()
class Frame:
    def __init__(self,ctx,sc,w,h,preview=0,high=False,export=False):
        self.sc=sc;self.ctx=ctx;self.w=w;self.h=h;self.mode=preview
        self.export=export;self.high=high
        self.cfg=c=json.loads(read('work/area%d/world.json'%sc))
        diffuse=Path('work/area%d/sunbounce%s.npz'%(sc,os.environ.get("TIDE_BOUNCE","")))
        indirect=(sc in (3,4) and not c.get('studyLight',False) and not preview and diffuse.is_file())
        self.sun=sun=unit(c['sun'])
        sx=unit(np.cross(UP,sun));sy=np.cross(sun,sx)
        mk=lambda a:(*a[:2],float(a[-2]) if len(a)>3 else 19.,a[-1])
        self.shadowfields=[mk(c['shadow']),mk(c['near'])]
        ver='#version 430\n'
        common=read('light.glsl')
        ocean=common+read('sea.glsl')
        oshader=read('object.frag')
        if indirect:
            mark='vec3 col=occl*light;'
            assert oshader.count(mark)==1
            oshader=read('lane_bounce.glsl')+oshader.replace(mark,mark+"""
    if(!botanical){
        vec3 indirect=borrowedLight(P,n);
        float receive=1.-.694*sat(litFactor*illum);
        col=sqrt(max(vec3(0.),col*col+occl*occl*indirect*receive));
    }
""")
        self.ob=ctx.program(vertex_shader=ver+common+read('object.vert'),fragment_shader=ver+common+oshader)
        self.sdp=ctx.program(vertex_shader=ver+'#define SHADOW\n'+common+read('object.vert'),fragment_shader=ver+common+read('shadow.frag'))
        self.sky=ctx.program(vertex_shader=quad,fragment_shader=ver+common+read('sky.frag'))
        self.sea=ctx.program(vertex_shader=ver+ocean+read('water.vert'),fragment_shader=ver+ocean+read('water.frag'))
        self.post=ctx.program(vertex_shader=quad,fragment_shader=ver+common+read('weather.glsl')+read('post.frag'))
        self.skyp=ctx.vertex_array(self.sky,[])
        self.postp=ctx.vertex_array(self.post,[])
        self.static=[Draw(self,d,*load_geo(sc,d)) for d in c['groups']]
        self.actors=[]
        self.cast=Company(self,Draw)
        self.vessel=[o for o in self.static if o.d['kind']=='boat']
        self.land=[o for o in self.static if o.d['kind']!='boat']
        self.delta=(.5 if high else .52)
        small=tuple(int(math.ceil(x*self.delta/2)*2) for x in (w,h))
        self.mirror=setupTex(ctx.texture(small,4,dtype='f2'),0)
        self.reflection=ctx.framebuffer([self.mirror],ctx.depth_renderbuffer(small))
        self.surface=setupTex(ctx.texture((w,h),4,dtype='f2'),8)
        self.field=ctx.framebuffer([self.surface],ctx.depth_renderbuffer((w,h)))
        self.final=clamp(ctx.texture((w,h),4,dtype='f2' if high else 'f1'))
        self.output=ctx.framebuffer([self.final])
        self.init_ocean()
        randomdata=np.random.default_rng(197).integers(0,256,size=(512,512,4),dtype=np.uint8)
        self.textures={k:texmap(ctx,'tex/'+f+'.png',False) for k,f in [('skyMap',['','vault','nimbus','spire','nimbus','spire'][sc]),('farMap',['','nimbus','spire','nimbus','vault','vault'][sc]),('surfaceMap','surfaces'),('rockMap','strata'),('wallMap','town'),('foliageMap','leaves')]}
        if sc==5:self.textures['dragonMap']=texmap(ctx,'tex/aurea.png')
        else:self.textures['dragonMap']=self.textures['surfaceMap']
        self.textures['randoms']=setupTex(ctx.texture((512,512),4,randomdata.tobytes()),0,repeat=True)
        self.textures['shoal']=self.littoral(c['seaBox'],3072)
        self.textures['mirrorMap']=self.mirror
        self.wake=Wakes(self,uni)
        self.textures['wakeMap']=self.wake.tex
        self.textures['shadow0']=self.textures['shadow1']=self.textures['probes']=None
        self.textures['vapour']=volume(ctx)
        self.sunX=sx;self.sunY=sy
        dyn=self.textures['shadowMoving']=clamp(ctx.depth_texture((2560,2560)))
        dyn.compare_func='<='
        dyn.filter=gl.LINEAR,gl.LINEAR
        self.moving=ctx.framebuffer(depth_attachment=dyn)
        if indirect:
            with np.load(diffuse) as vol:
                field=vol["light"]
                dims=tuple(reversed(field.shape[:3]))
                step=float(vol["spacing"])
                for k,name in [(0,"returnedSun"),(4,"returnedDir")]:
                    tex=ctx.texture3d(dims,4,np.ascontiguousarray(field[...,k:k+4]).tobytes(),dtype='f1')
                    tex.repeat_x=tex.repeat_y=tex.repeat_z=False
                    tex.filter=gl.LINEAR,gl.LINEAR
                    self.textures[name]=tex
                uni(self.ob,gridBase=vol["origin"],gridSpan=np.asarray(dims)*step,pitchRoad=float(vol["slope"]),sideStep=step)
                print("Diffuse volume",dims,int(vol["points"]),"points",int(vol["bounces"]),"bounces",flush=True)
                del field
        self.bind={k:i+1 for i,k in enumerate(self.textures)}
        for pr in [self.ob,self.sdp,self.sky,self.sea,self.post]:
            uni(pr,sc=sc,sun=sun,sx=sx,sy=sy,coast=c['seaBox'],shade0=self.shadowfields[0],shade1=self.shadowfields[1],skyTurn=c['sky'],mode=preview,screen=(w,h),ratio=w/h,scene=0,**self.bind)
        self.textures['foliageMap'].use(self.bind['foliageMap'])
        for j,field in enumerate(self.shadowfields):
            self.textures['shadow%d'%j]=self.depth(field,6144 if j==0 else 4096)
        self.textures['probes']=ambient(self,uni,48)
        # Hemisphere probe integration borrows the light program. Restore sunlight.
        uni(self.sdp,sun=sun,sx=sx,sy=sy)
        print('Ready',sc,len(self.static),'groups',w,h,ctx.error,flush=True)
    def init_ocean(self):
        ctx=self.ctx
        # A logarithmic skirt continues to the same 20km marine horizon.
        r=np.concatenate([np.linspace(.012,.68,34,endpoint=False),np.linspace(.68,10.,226,endpoint=False),
                          np.geomspace(10.,43.,231,endpoint=False),np.geomspace(43.,128.,87,endpoint=False),
                          np.geomspace(128.,20841.,124)])[:,None]
        na=804
        phi=np.linspace(0.,math.tau,na)[None]
        xy=np.stack([r*np.cos(phi),r*np.sin(phi)],-1).astype('f4')
        self.waterv=ctx.buffer(xy.tobytes())
        self.wateri=ctx.buffer(grid(na,len(r)).tobytes())
        self.water=ctx.vertex_array(self.sea,[(self.waterv,'2f','planar')],self.wateri)
    def littoral(self,coast,n):
        ctx=self.ctx
        pr=ctx.program(vertex_shader='''#version 430
        uniform vec3 coast;in vec3 pos; in float matid;
        out float elev;flat out int material;
        void main(){
            gl_Position=vec4((pos.xy-coast.xy)*2./coast.z,0.,1.);
            elev=pos.z;material=int(matid+.5);
        }''',fragment_shader='''#version 430
        in float elev;flat in int material;
        out float c;
        void main(){
            if(elev<-.12||elev>2.2)discard;
            if(material==4||material==2||material==5||material==18||material==28||material==30)c=1.;else discard;
        }''')
        uni(pr,coast=coast)
        target=ctx.texture((n,n),1)
        plate=ctx.framebuffer([target])
        plate.use();plate.clear(0.,0.,0.,1.)
        ctx.disable(gl.DEPTH_TEST|gl.BLEND|gl.CULL_FACE)
        for o in self.land:
            if o.d['low'][2]>2.2 or o.d['high'][2]<-.12:continue
            vao=ctx.vertex_array(pr,o.data,o.ib,skip_errors=True)
            vao.render();vao.release()
        mask=np.frombuffer(plate.read(components=1,alignment=1),np.uint8).reshape(n,n)
        dist=cv2.distanceTransform((mask<127).astype(np.uint8),cv2.DIST_L2,5)*float(coast[2]/n)
        dist=np.minimum(dist,400.).astype('f2')
        plate.release();pr.release();target.release()
        return setupTex(ctx.texture((n,n),1,dist.tobytes(),dtype='f2'),7)
    def depth(self,field,n):
        ctx=self.ctx
        shadow=clamp(ctx.depth_texture((n,n)))
        shadow.compare_func='<='
        shadow.filter=gl.LINEAR,gl.LINEAR
        plate=ctx.framebuffer(depth_attachment=shadow)
        plate.use();plate.clear(depth=1.)
        ctx.enable(gl.DEPTH_TEST)
        uni(self.sdp,ortho=field,t=0.)
        for o in self.land:
            if o.d['cast']:o.draw(self.sdp,True)
        plate.release()
        return shadow
    def animate(self,t):
        self.cast.update(t)
        for obj in self.vessel:
            obj.pos,obj.ori=sailpose(obj.d['params'],t)
    def moving_Shadow(self,eye,axes,t):
        # Stabilized orthographic map for wing, pennant, mast and rigging shadows.
        center=eye+axes[:,2]*38.
        width=206.
        dx,dy=self.sunX,self.sunY
        step=width/2560.
        for a in (dx,dy):
            x=float(center@a)
            center+=a*(round(x/step)*step-x)
        f=(*center,width)
        self.moving.use(); self.moving.clear(depth=1.)
        self.ctx.enable_only(gl.DEPTH_TEST)
        uni(self.sdp,ortho=f,t=float(t))
        for ob in self.vessel:
            delta=ob.pos-center
            if max(abs(delta@dx),abs(delta@dy))<width*.5+1.45*ob.d['params'][3]:ob.draw(self.sdp,True)
        for ob in self.actors:ob.draw(self.sdp,True)
        self.ctx.disable(gl.DEPTH_TEST)
        for a in (self.ob,self.sea):uni(a,movingField=f)
    def draw(self,eye,axes,focal,t,jitter,reflected=0,amount=1.):
        ctx=self.ctx
        p=self.reflection if reflected else self.field
        p.use();p.clear(0.,0.,0.,1.,depth=1.)
        params=dict(eye=eye,rightV=axes[:,0],upV=axes[:,1],forwardV=axes[:,2],focal=focal,jitter=jitter,t=float(t),reflection=reflected,reflectionAmount=amount)
        ctx.disable(gl.DEPTH_TEST|gl.BLEND|gl.CULL_FACE)
        uni(self.sky,**params)
        self.skyp.render(vertices=3)
        ctx.enable(gl.DEPTH_TEST)
        uni(self.ob,**params)
        for obj in self.static:obj.draw(self.ob)
        for obj in self.actors:obj.draw(self.ob)
        if not reflected:
            uni(self.sea,**params)
            self.water.render()
        ctx.disable(gl.DEPTH_TEST)
    def render(self,t,fade=1.,fetch=True,jitter=(0.,0.),camera=None):
        eye,axes,vf=camera if camera is not None else view(self.sc,t)
        focal=1./math.tan(math.radians(vf)*.5)
        self.animate(t)
        self.wake.render(t)
        self.moving_Shadow(eye,axes,t)
        for k,tex in self.textures.items():tex.use(self.bind[k])
        jitter=(jitter[0]*2./self.w,jitter[1]*2./self.h)
        amount=1.-smooth(16.,52.,eye[2])
        if amount>.001:
            flip=V([1.,1.,-1.])
            self.draw(eye*flip,axes*flip[:,None],focal,t,jitter,reflected=1)
        self.draw(eye,axes,focal,t,jitter,amount=float(amount))
        self.surface.build_mipmaps(max_level=8)
        self.output.use();self.surface.use(0)
        uni(self.post,eye=eye,rightV=axes[:,0],upV=axes[:,1],forwardV=axes[:,2],focal=focal,t=float(t),fade=float(fade))
        self.postp.render(vertices=3)
        if fetch:return self.output.read(components=3,alignment=1,dtype='f2' if self.high else 'f1')
    def rgb(self,t,camera=None):
        a=np.frombuffer(self.render(t,camera=camera),np.float16 if self.high else np.uint8).reshape(self.h,self.w,3)[::-1]
        if self.high:a=np.clip(a*255.+.5,0,255).astype('u1')
        return a.copy()
def sheet(arr,path,n=5,width=225,labels=None):
    h=round(width*16/9)
    out=np.full(((h+3)*math.ceil(len(arr)/n),n*(width+3),3),19,'u1')
    for i,im in enumerate(arr):
        x=i%n*(width+3);y=i//n*(h+3)
        img=cv2.resize(im,(width,h),interpolation=cv2.INTER_AREA)
        if labels is not None:
            cv2.putText(img,str(labels[i]),(5,21),cv2.FONT_HERSHEY_DUPLEX,.523,(0,0,0),3,cv2.LINE_AA)
            cv2.putText(img,str(labels[i]),(5,21),cv2.FONT_HERSHEY_DUPLEX,.523,(255,255,255),1,cv2.LINE_AA)
        out[y:y+h,x:x+width]=img
    cv2.imwrite(str(path),out[:,:,::-1])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('sc',type=int)
    p.add_argument('-t',nargs='+',type=float,default=[0.,10.,16.,19.25,26.,31.,39.,43.,50.,59.])
    p.add_argument('-w',type=int,default=414)
    p.add_argument('--tag',type=str,default='try')
    p.add_argument('--mode','-m',type=int,default=0)
    p.add_argument('--every','-e',type=float,default=0.)
    p.add_argument('--cols',type=int,default=5)
    p.add_argument('--size',type=int,default=210)
    a=p.parse_args()
    if a.every:a.t=np.arange(0.,60.,a.every)
    ctx=make_context()
    f=Frame(ctx,a.sc,a.w,round(a.w*16/9),a.mode)
    folder=Path('check')
    start=time.perf_counter()
    ims=[]
    for t in a.t:
        im=f.rgb(t)
        name=a.tag+str(a.sc)+'_%04d.png'%round(t*100)
        print(name,round(time.perf_counter()-start,2),ctx.error,flush=True)
        cv2.imwrite(str(folder/name),im[:,:,::-1])
        ims.append(cv2.resize(im,(a.size,round(a.size*16/9)),interpolation=cv2.INTER_AREA))
    sheet(ims,folder/(a.tag+str(a.sc)+'.jpg'),a.cols,a.size,['%.2f'%t for t in a.t])
    print('Total %.3fs'%(time.perf_counter()-start))
