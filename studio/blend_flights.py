"""Build a script-free, packed Blender 4.2 scene from the true flight assets.
Run posepack.py in CPython first. Use the Blender command line in README."""
import sys,os,json,math,time,gc,shutil
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector,Quaternion
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
from blend_palette import pigment,panorama,Tree,lin,bitmap
from blend_ocean import ocean,annotation
args=sys.argv[sys.argv.index('--')+1:]
sid=int(args[0]);tags=set(args[1:])
data=ROOT/'work'/('area%d'%sid)
cache=Path(os.getenv('TIDE_CACHE',str(ROOT/'work')))/('motion%d'%sid)
output=Path(os.getenv('TIDE_PRINT',str(ROOT.parent/'03_模型与相机')))
output.mkdir(exist_ok=True,parents=True)
cfg=json.loads((data/'world.json').read_text(encoding='utf8'))
book=json.loads((ROOT/'flightbook.json').read_text(encoding='utf8'))[sid]
title=book['name']
jobname='%02d_%s'%(sid,title)
dest=output/(jobname+('_test' if 'test' in tags else '')+'.blend')
print('Preparing',jobname,bpy.app.version_string,flush=True)
clock=time.monotonic()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.name='潮汐之上 · '+title
scene.unit_settings.system='METRIC'
scene.render.fps=60
scene.render.fps_base=1.
scene.frame_start=1;scene.frame_end=3600
scene.frame_preview_start=1;scene.frame_preview_end=3600
scene.render.resolution_x=2160;scene.render.resolution_y=3840
scene.render.resolution_percentage=100
scene.render.film_transparent=False
scene.render.engine='CYCLES'
scene.cycles.samples=32;scene.cycles.use_denoising=True;scene.cycles.max_bounces=4
scene.cycles.diffuse_bounces=1;scene.cycles.glossy_bounces=2;scene.cycles.transparent_max_bounces=8
scene.cycles.preview_samples=12;scene.cycles.use_preview_denoising=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='16'
scene.render.filepath='//画面输出/'+jobname+'_'
scene.render.use_sequencer=True
scene.view_settings.view_transform='AgX'
try:scene.view_settings.look='AgX - High Contrast'
except TypeError:pass
scene.view_settings.exposure=.186
scene.render.use_motion_blur=False
scene.render.motion_blur_shutter=.414
scene.render.fps=60
scene['影片']='潮汐之上 · 穿越版'
scene['镜头']=book['cue']
scene['时基']='60 fps • 1–3600 • 9∶16'
scene['空间']='米 • +X 东 • +Y 北 • +Z 上'
scene['材质']='材质为 Blender 原生重建。最终云层、海岸飞沫、海水折射和后期请查看独立成片。'
class Gallery:
    def __init__(self):self.k={}
    def group(self,label):
        if label not in self.k:
            c=bpy.data.collections.new(label)
            scene.collection.children.link(c)
            c.color_tag='COLOR_%02d'%(1+len(self.k)%8)
            self.k[label]=c
        return self.k[label]
    def obj(self,label,name,data):
        ob=bpy.data.objects.new(name,data)
        self.group(label).objects.link(ob)
        return ob
G=Gallery()
ROOMS=['00   摄影机与太阳','01   云幕与海面','02   海骨与地标','03   海崖与山体','04   旧城与台阶','05   门廊与市集','06   草木与花藤','07   帆船与码头','08   海鸥与花雨','09   行人与船员','10   远岛与岸线','11   龙与海洞']
for j,room in enumerate(ROOMS):
    if j!=11 or sid==5:G.group(room)
lookup={'bone':2,'tower':2,'skull':2,'rock':3,'land':3,'bridge':5,'laundry':5,'street':4,'town':4,'prop':5,'plant':6,'pier':7,'boat':7,'far':10,'cave':11}
def setcurve(block,property,i,frames,vals,label='运动',kind='LINEAR'):
    act=block.animation_data_create()
    if act.action is None:act.action=bpy.data.actions.new(block.name+' · 时间轴')
    f=act.action.fcurves.new(data_path=property,index=i,action_group=label)
    pts=f.keyframe_points;pts.add(len(frames))
    pts.foreach_set('co',np.column_stack((frames,vals)).astype('f4').ravel())
    for p in pts:p.interpolation=kind
    f.update()
    return f
def move(o,p):
    o.rotation_mode='QUATERNION'
    for i in range(3):setcurve(o,'location',i,p[:,0],p[:,i+1],'轨迹')
    for i in range(4):setcurve(o,'rotation_quaternion',i,p[:,0],p[:,i+4],'姿态')
    if p.shape[1]>8:
        for i in range(3):setcurve(o,'scale',i,p[:,0],p[:,8],'出入场')
def visible(o,start,end):
    fr=[];k=[]
    if start>1:fr.extend([1,start]);k.extend([1,0])
    if end<3600:fr.extend([max(end,.1),end+1]);k.extend([0,1])
    if not fr:return
    for p in ['hide_render','hide_viewport']:setcurve(o,p,0,fr,k,'出入场','CONSTANT')
def camera():
    c=bpy.data.cameras.new('变焦镜头 · 竖向 36 mm')
    c.sensor_fit='VERTICAL';c.sensor_height=36.
    c.clip_start=.048;c.clip_end=11600.
    c.passepartout_alpha=1.;c.show_passepartout=True;c.display_size=1.2
    o=G.obj(ROOMS[0],'摄影机 · '+title,c)
    scene.camera=o
    with np.load(cache/'camera.npz') as md:
        p=md['path'];move(o,p)
        setcurve(c,'lens',0,p[:,0],md['lens'],'视角')
    for t,txt in book['marks']:
        f=1+int(round(t*60.))
        scene.timeline_markers.new(txt,frame=f)
    return o
def lamps():
    sc=bpy.data.worlds.new('漫反射 · 天光')
    sc.use_nodes=True
    sc.node_tree.nodes.get('Background').inputs[0].default_value=(.475,.668,1.,1.)
    sc.node_tree.nodes.get('Background').inputs[1].default_value=.551
    scene.world=sc
    for name,direction,strength,col,angular,shadows in [
      ('太阳 · 午后',cfg['sun'],4.91,(1.,.861,.692),1.52,True),
      ('大气环境 · 冷光',(-.24,-.57,.82),.223,(.537,.748,1.),26.6,False)]:
        lamp=bpy.data.lights.new(name,'SUN')
        lamp.energy=strength;lamp.angle=math.radians(angular);lamp.color=col;lamp.use_shadow=shadows
        d=Vector(direction).normalized()
        o=G.obj(ROOMS[0],name,lamp);o.location=d*300.
        o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    if sid==5:
        with np.load(cache/'camera.npz') as md:p=md['path']
        for k,t in enumerate([.8,4.2,7.41,10.68,13.97,16.6,19.9,22.21]):
            spot=bpy.data.lights.new('海水反光','POINT')
            spot.color=(.247,.662,1.) if k not in (3,7) else (.92,.826,.593)
            spot.energy=[316.,195.,214.,226.,318.,176.,241.,313.][k]
            spot.shadow_soft_size=4.34
            o=G.obj(ROOMS[0],'洞顶反光 %02d'%(k+1),spot)
            o.location=p[round(t*60.),1:4]+np.array([2.*math.cos(1.3*k),-.84,3.78])
def topology(name,points,f):
    tri=np.ascontiguousarray(f,dtype='i4')
    m=bpy.data.meshes.new(name)
    m.vertices.add(len(points))
    m.vertices.foreach_set('co',np.ascontiguousarray(points,'f4').ravel())
    m.loops.add(tri.size)
    m.loops.foreach_set('vertex_index',tri.ravel())
    m.polygons.add(len(tri))
    m.polygons.foreach_set('loop_start',np.arange(0,tri.size,tri.shape[1],dtype='i4'))
    m.update(calc_edges=True)
    return m
def attribute_uv(m,name,coords):
    layer=m.uv_layers.new(name=name,do_init=False)
    layer.data.foreach_set('uv',np.ascontiguousarray(coords,'f4').ravel())
def paintlayer(m,label,a):
    col=m.color_attributes.new(name=label,type='BYTE_COLOR',domain='POINT')
    c=np.ones((len(a),4),'f4');c[:,:3]=np.clip(a,0.,1.)
    col.data.foreach_set('color_srgb',c.ravel())
    return col
def mesh(label,room,v,f,flip=True):
    # Preserve every triangle, including distant windows, battens, rods and rigging.
    # Normalise the winding for solid viewport mode, since GL draws both sides.
    name=label
    faces=np.ascontiguousarray(f,dtype='i4').copy()
    idx=v[faces[:,0],11].astype('i4')
    if flip:
        for start in range(0,len(faces),60000):
            sub=faces[start:start+60000]
            p=v[sub[:,0],:3];q=v[sub[:,1],:3];r=v[sub[:,2],:3]
            b=np.cross(q-p,r-p)
            mask=np.einsum('ij,ij->i',b,v[sub[:,0],3:6])<0
            sub[mask]=sub[mask,::-1]
    m=topology(name,v[:,:3],faces)
    kinds,mi=np.unique(idx,return_inverse=True)
    for j in kinds:m.materials.append(pigment(int(j)))
    m.polygons.foreach_set('material_index',np.ascontiguousarray(mi,dtype='i4').ravel())
    m.polygons.foreach_set('use_smooth',np.isin(idx,[4,5,10,13,14,15,16,17,18,22,23,25,26,28,30,31,32,33]))
    uv=v[faces,6:8].copy()
    for j in kinds:
        if j not in (4,5,15,18,28,30):continue
        loc=idx==j
        q=faces[loc]
        a=v[q,:3].copy()
        tr=18.616 if j==4 else (9.773 if j==5 else (19.73 if j==15 else 11.522))
        a/=tr
        a+=.047*np.sin(a[:,:,[1,2,0]]*3.87+a[:,:,[2,0,1]]*1.08)
        n=np.abs(v[q,3:6].sum(1)).argmax(1)
        u=np.where((n==0)[:,None],a[:,:,1]+.089*a[:,:,0],a[:,:,0]+np.where((n==1)[:,None],.111*a[:,:,1],.143*a[:,:,2]))
        w=np.where((n==2)[:,None],a[:,:,1]+.143*a[:,:,2],-a[:,:,2]+np.where((n==0)[:,None],.089*a[:,:,0],.111*a[:,:,1]))
        uv[loc]=np.stack([u,w],axis=-1)
    attribute_uv(m,'Canvas',uv)
    del uv
    paintlayer(m,'Pigment',v[:,8:11])
    work=v[:,8:11].copy()
    swatch={1:(.865,.796,.731),2:(.721,.671,.596),3:(.971,.581,.364),4:(.864,.856,.768),5:(.979,.931,.859),6:(.535,.375,.287),7:(.691,.622,.516),8:(.71,.659,.526),11:(.795,.207,.391),12:(.626,.3,.795),13:(.346,.515,.224),14:(.181,.318,.199),15:(.473,.565,.276),18:(.246,.319,.401),27:(.842,.777,.671),28:(.68,.638,.599),30:(.189,.281,.34)}
    for j in kinds:
        if j in swatch:work[v[:,11]==j]*=np.array(swatch[j],'f4')
    paintlayer(m,'建模预览色',work)
    m.color_attributes.active_color_index=1
    m.update()
    ob=G.obj(ROOMS[room],label,m)
    ob['三角形']=len(f)
    return ob

def add_basis(ob):
    k=ob.shape_key_add(name='基准',from_mix=False)
    k.interpolation='KEY_LINEAR'
    keys=ob.data.shape_keys;keys.name=ob.name+' · 姿态'
    return keys,k
def absolute(ob,shapes,fr,u=None):
    keys,k=add_basis(ob)
    keys.use_relative=False
    when=[k.frame]
    for h in range(1,len(shapes)):
        x=ob.shape_key_add(name='采样 %04d'%h,from_mix=False)
        if h%300==0:print('Morph',ob.name,h,round(time.monotonic()-clock,1),flush=True)
        x.interpolation='KEY_LINEAR'
        x.data.foreach_set('co',np.ascontiguousarray(shapes[h],'f4').ravel())
        when.append(x.frame)
    assert when[-1]>when[0]
    if u is None:setcurve(keys,'eval_time',0,np.linspace(fr[0],fr[-1],len(when)),when,'形态时间')
    else:
        # Repeated absolute cycles. Split at the exact wrap of the walking phase
        # rather than interpolating backwards across 31 poses between two keys.
        un=np.asarray(u)*.5
        at=[];val=[]
        for j,x in enumerate(un):
            if j and math.floor(x)>math.floor(un[j-1]):
                cross=fr[j-1]+(fr[j]-fr[j-1])*(math.floor(x)-un[j-1])/(x-un[j-1])
                if cross>fr[j-1]+.013:at.append(cross-.006);val.append(1.)
                if cross<fr[j]-.013:at.append(cross+.006);val.append(0.)
            at.append(fr[j]);val.append(x%1.)
        setcurve(keys,'eval_time',0,at,when[0]+(when[-1]-when[0])*np.array(val),'步态时间')
def morph(ob,base,arr,fr,coeff,title):
    keys,k=add_basis(ob)
    for h,delta in enumerate(arr):
        x=ob.shape_key_add(name=title+' %03d'%(h+1),from_mix=False)
        x.slider_min=-1.;x.slider_max=1.
        x.data.foreach_set('co',np.ascontiguousarray(base+delta,'f4').ravel())
        setcurve(keys,x.path_from_id('value'),0,fr,coeff[:,h],title)
def wind(ob,v,category):
    # The trigonometric wind waves of the original shader are decomposed into
    # sine/cosine pairs. A handful of editable shape keys can move all the vines.
    base=v[:,:3]
    face=(v[:,11]==category) if category in [16,17] else (v[:,11]>=11)&(v[:,11]<=14)
    if not np.any(face):return
    q=v[face];a=q[:,6];b=q[:,7];p=q[:,12:16]
    fr=np.arange(1.,3602.,3.)
    t=(fr-1.)/60.
    if ob.data.shape_keys is None:keys,k=add_basis(ob)
    else:keys=ob.data.shape_keys
    def band(label,phase,w,d):
        for j,(fn,other) in enumerate([(np.sin,np.cos),(np.cos,np.sin)]):
            pts=base.copy()
            pts[face]+=d*fn(phase[:,None])
            y=ob.shape_key_add(name=label+(' 甲' if j==0 else ' 乙'),from_mix=False)
            y.slider_min=-1.;y.slider_max=1.
            y.data.foreach_set('co',np.ascontiguousarray(pts,'f4').ravel())
            setcurve(keys,y.path_from_id('value'),0,fr,other(w*t),'阵风')
    if category==17:
        d=np.column_stack((p[:,2]*p[:,0],p[:,3]*p[:,0],np.zeros_like(a)))*.118
        band('帆腹',a*5.59-b*4.11+p[:,1],2.9,d)
    elif category==16:
        u=p[:,1]+a*6.99+b*2.56
        d=np.column_stack((p[:,2]*p[:,0],p[:,3]*p[:,0],np.zeros_like(a)))
        band('兜风',u,3.4,d*.54);band('纵褶',u*1.67+b*5.9,3.4*1.67,d*.32)
        band('垂边',u*2.78+a*3.71+math.pi/2,3.4*2.78,d*.16)
        band('卷角',u+a*3.,3.4,np.column_stack((np.zeros_like(a),np.zeros_like(a),-.293*p[:,0])))
    else:
        d=np.array([.045,.033,0.],dtype='f4')*(1.-np.minimum(1.,b))[:,None]
        band('海风',q[:,0]*.51+q[:,1]*.28,-2.17,d)
        band('颤叶',q[:,0]*1.71+q[:,2],-3.91,d*.43)
def extract(v,f,m):
    subset=f[m]
    unique,remap=np.unique(subset.ravel(),return_inverse=True)
    return v[unique],remap.reshape(-1,3).astype('i4')
def town():
    total=0
    selected={'bone','boat','far','plant','tower','rock','skull','cave','prop','street','town'}
    for j,g in enumerate(cfg['groups']):
        kind=g['kind'];key=g['key'];label='%02d  %s'%(j+1,g['name'])
        if kind=='surf':continue
        if 'test' in tags and (kind not in selected or g['count']>340000):continue
        if 'test' in tags:selected.discard(kind)
        with np.load(data/(key+'.npz')) as raw:v,f=raw['v'],raw['f']
        assert len(f)==g['triangles'] and len(v)==g['count']
        total+=len(f)
        room=lookup.get(kind,4)
        if kind=='boat':
            o=mesh(label,room,v,f)
            o['船长 m']=g['params'][3]
            with np.load(cache/(key+'.npz')) as motion:move(o,motion['path'])
            wind(o,v,17)
        else:
            mat=v[f[:,0],11]
            plant=(mat>=11)&(mat<=14)
            cloth=mat==16
            other=~(plant|cloth)
            if np.any(other):
                a,b=(v,f) if np.all(other) else extract(v,f,other)
                o=mesh(label,room,a,b)
                o['类别']=kind
                if np.any(a[:,11]==17):wind(o,a,17)
                del a,b
            if np.any(plant):
                a,b=(v,f) if np.all(plant) else extract(v,f,plant)
                o=mesh(label+' · 风动',room if room==10 else 6,a,b)
                wind(o,a,11)
                del a,b
            if np.any(cloth):
                a,b=extract(v,f,cloth)
                a[:,2]+=.31*a[:,12]
                o=mesh(label+' · 晾布',5,a,b)
                wind(o,a,16)
                del a,b
        del v,f
        if j%8==0:
            gc.collect()
            print('Set',j,kind,total,'faces',round(time.monotonic()-clock,2),'s',flush=True)
    scene['静态与船体三角形']=total
def characters():
    if sid==1:
        for h,nm in enumerate(['潮钟 · 铜身与横木','潮钟 · 摆舌']):
            with np.load(cache/('bell%d.npz'%h)) as d:
                o=mesh(nm,2,d['v'],d['f'])
                move(o,d['path'])
    if sid==5:
        with np.load(cache/'dragon.npz') as d:
            v=d['v'];f=d['f'];p=d['path']
            stream=np.load(cache/'dragon_local.npy',mmap_mode='r')
            assert stream.shape==(2701,len(v),3)
            v[:,:3]=stream[0]
            ob=mesh('逐日 · 赤铜翼龙',11,v,f)
            move(ob,p);visible(ob,p[0,0],p[-1,0])
            absolute(ob,stream,p[[0,-1],0])
            ob['翼龙采样率']=60
            ob['形态帧总数']=len(stream)
            print('Wyvern',len(v),len(f),len(stream),'native samples',flush=True)
            del stream
    for file in sorted(cache.glob('person_*.npz')):
        name=file.stem[7:]
        key='船员' if name.startswith('Crew') else ('旅人' if 'Wayfarer' in name else '居民')
        with np.load(file) as d,np.load(cache/(str(d['cycle'])+'.npz')) as cycle:
            p=d['path']
            o=mesh(key+' · '+name,9,cycle['v'],cycle['f'])
            move(o,p)
            absolute(o,cycle['shapes'],p[:,0],d['u'])
    with np.load(cache/'gull.npz') as gull:
        v=gull['v'];f=gull['f'];b=gull['delta']
        for file in sorted(cache.glob('gull??_??.npz')):
            with np.load(file) as d:
                p=d['path']
                o=mesh('海鸥 · '+file.stem[4:],8,v,f)
                move(o,p)
                visible(o,p[0,0],p[-1,0])
                morph(o,v[:,:3],b,p[:,0],d['weight'],'拍翼')
    for file in sorted(cache.glob('petal*.npz')):
        with np.load(file) as d:
            o=mesh('飞花 · '+file.stem[5:],8,d['v'],d['f'],False)
            span=d['span']
            visible(o,*span)
            absolute(o,d['shapes'],span)
    print('Cast ready',round(time.monotonic()-clock,1),'s',flush=True)


def grid_faces(nx,ny,reverse=False):
    i=np.arange(nx*ny,dtype='i4').reshape(ny,nx)[:-1,:-1].ravel()
    f=np.stack([i,i+1,i+1+nx,i+nx],axis=1)
    return f if not reverse else np.ascontiguousarray(f[:,::-1])
def ss(a,b,x):
    y=np.clip((x-a)/(b-a),0.,1.)
    return y*y*(3.-2.*y)
def follow(o,z=True):
    s=o.constraints.new('COPY_LOCATION')
    s.name='围绕视点'
    s.target=cam
    s.use_z=z
def cyclorama():
    nx,ny=513,124
    x,z=np.meshgrid(np.linspace(-math.pi,math.pi,nx),np.linspace(-.741,math.pi*.5-.001,ny))
    x=x.ravel();z=z.ravel()
    p=np.column_stack([np.sin(x)*np.cos(z),np.cos(x)*np.cos(z),np.sin(z)])*6800.
    f=grid_faces(nx,ny)
    m=topology('云谷 · 双天幕',p,f)
    u=.573+x/math.pi+cfg['sky']
    if sid==3:u+=.026+.047*np.sin(2*x)
    if sid==4:u-=.044
    if sid==1:u+=.016
    u=(u-.0021)%2.
    v=.933-z*[0.,1.237,1.351,2.19,1.71,1.59][sid]
    a=np.where(u>1.5,u-2.,u)
    b=np.where(u<.5,u+1.,u-1.)
    ty=np.clip(1.-v,.003,.997)
    attribute_uv(m,'Open',np.stack([.0815+.837*a,ty],axis=1)[f])
    attribute_uv(m,'Inland',np.stack([.0815+.837*b,ty],axis=1)[f])
    q=ss(.903,1.097,u)*(1.-ss(1.903,2.097,u))+(1.-ss(-.097,.097,u))
    fade=np.column_stack([q,ss(.056,-.642,v),.945*(1.-ss(-.061,.099,np.sin(z)))])
    mask=m.attributes.new(name='Feather',type='FLOAT_VECTOR',domain='POINT')
    mask.data.foreach_set('vector',np.ascontiguousarray(fade,'f4').ravel())
    m.materials.append(panorama(sid,cfg))
    paintlayer(m,'天空',np.array([.256,.541,.794])[None,:]+.591*fade[:,2:])
    o=G.obj(ROOMS[1],'全景天幕 · 远云',m)
    o.visible_shadow=False;o.visible_diffuse=False
    o.hide_select=True
    follow(o)
def seawater():
    # Camera-following water grid. Its near cells are hand-sized and its outer
    # cells reach to the horizon. Nine world-space phase functions keep crests
    # fixed to the bay as the sampling mesh glides underneath the camera.
    t=np.linspace(-1.,1.,577)
    u=np.abs(t)
    x=t*22.39+np.sign(t)*(51.*u**2+139.*u**5+5527.*u**14)
    xx,yy=np.meshgrid(x,x)
    p=np.stack([xx,yy,np.zeros_like(xx)],axis=2).reshape(-1,3)
    f=grid_faces(len(x),len(x))
    m=topology('海面 · 径向采样',p,f)
    m.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=np.bool_))
    m.materials.append(ocean(sid,cfg['seaBox'],data,setcurve))
    paintlayer(m,'海面色',np.broadcast_to(np.array([.076,.476,.574],dtype='f4'),p.shape))
    o=G.obj(ROOMS[1],'海 · 交叉涌浪',m)
    follow(o,False)
    ng=bpy.data.node_groups.new('潮汐 · 九列涌浪','GeometryNodeTree')
    ng.interface.new_socket(name='几何',in_out='INPUT',socket_type='NodeSocketGeometry')
    ng.interface.new_socket(name='几何',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    g=Tree(ng)
    src=g.node('NodeGroupInput','输入',-734,534)
    end=g.node('NodeGroupOutput','输出',1917,538)
    pos=g.node('GeometryNodeInputPosition','局部坐标',-1123,107)
    who=g.node('GeometryNodeObjectInfo','相机位置',-1116,-106)
    who.inputs['Object'].default_value=cam
    coords=g.vec('ADD',-847,85,pos.outputs['Position'],who.outputs['Location'],'世界坐标')
    clock=g.node('GeometryNodeInputSceneTime','帧',-1115,-469)
    tm=g.smath('SUBTRACT',-862,-466,clock.outputs['Frame'],1.)
    seconds=g.smath('DIVIDE',-646,-464,tm,60.,'秒')
    sep=g.node('ShaderNodeSeparateXYZ','海域',-635,97)
    g.feed(coords,sep.inputs[0])
    if sid==5:
        damp=g.node('ShaderNodeMapRange','洞内衰减',-291,339)
        g.feed(sep.outputs['Y'],damp.inputs[0])
        for j,d in enumerate([63.,168.,.49,.85]):damp.inputs[j+1].default_value=d
    # Dispersion and amplitude use the film's metre-based swell table. The
    # two slowly translated noise fields add a gentle shear to the crests.
    values=[]
    field=coords
    state=1.24 if sid==5 else .83
    loc=g.vec('LENGTH',-1752,844,pos.outputs['Position'])
    def attenuate(lo,hi,x,y):
        rng=g.node('ShaderNodeMapRange','近海细浪',x,y)
        rng.clamp=True;rng.interpolation_type='SMOOTHSTEP'
        g.feed(loc,rng.inputs[0])
        for k,d in enumerate([lo,hi,1.,0.]):rng.inputs[k+1].default_value=d
        return rng.outputs[0]
    bow=attenuate(18.,64.,-1470,796)
    shore=attenuate(13.,36.,-1249,808)
    for j,(k,dx,dy,strength) in enumerate([(.069,.019,-.041,2.43),(.193,.037,-.142,.713)]):
        y0=-1196-1083*j
        scroll=g.vec('MULTIPLY',-1785,y0,seconds,(dx,dy,0.),'风向')
        uv=g.vec('MULTIPLY',-1785,y0-215,field,(k,k,0.),'波群坐标')
        uv=g.vec('ADD',-1541,y0,scroll,uv)
        noise=g.node('ShaderNodeTexNoise','相位扰动',-1324,y0)
        noise.noise_dimensions='3D'
        g.feed(uv,noise.inputs['Vector'])
        noise.inputs['Scale'].default_value=1.
        noise.inputs['Detail'].default_value=1.5
        off=g.vec('SUBTRACT',-1090,y0,noise.outputs['Color'],(.5,.5,.5))
        off=g.vec('MULTIPLY',-878,y0,off,(strength,strength,0.))
        field=g.vec('ADD',-647,y0,off,field)
    swells=[(.312,.95,7.53,.121,1.3),(-.692,.722,4.91,.082,.783),(.151,-.988,2.89,.058,.582),(.921,.391,1.685,.032,3.407),(-.542,-.84,.974,.012,4.807),
            (-.213,.977,2.261,.059,1.18),(.591,-.807,1.349,.037,2.412),(.413,.911,.791,.016,4.21),(-.573,.82,.529,.0074,1.17)]
    early=g.smath('MULTIPLY',-878,805,bow,state*.58)
    early=g.smath('ADD',-637,790,early,1.,'近浪振幅')
    for j,(dx,dy,L,A,P) in enumerate(swells):
        k=2.*math.pi/L
        y=-114-j*363
        d=g.vec('DOT_PRODUCT',-399,y,field if j<5 else coords,(dx*k,dy*k,0.),'波长 %.3f m'%L)
        w=g.smath('MULTIPLY',-193,y-166,seconds,-math.sqrt(9.807*k))
        a=g.smath('ADD',5,y,d,w)
        a=g.smath('ADD',213,y,a,P)
        b=g.smath('SINE',411,y,a)
        level=g.smath('MULTIPLY',615,y,b,A*.884*(1. if j<5 else state))
        scale=early if j<5 else (bow if j<7 else shore)
        values.append(g.smath('MULTIPLY',842,y,level,scale))
    h=values[0]
    for j,k in enumerate(values[1:]):h=g.smath('ADD',1081+j*97,-321-j*367,h,k)
    if sid==5:h=g.smath('MULTIPLY',1958,-504,h,damp.outputs[0])
    l=g.vec('LENGTH',838,258,pos.outputs['Position'])
    fall=g.node('ShaderNodeMapRange','消隐至远海',1135,297)
    g.feed(l,fall.inputs[0])
    for j,val in enumerate([190.,362.,1.,0.]):fall.inputs[j+1].default_value=val
    total=g.smath('MULTIPLY',1353,168,h,fall.outputs[0])
    displace=g.node('ShaderNodeCombineXYZ','水面高度',1555,230)
    g.feed(total,displace.inputs['Z'])
    new=g.node('GeometryNodeSetPosition','海浪',1701,531)
    g.feed(src.outputs[0],new.inputs['Geometry'])
    g.feed(displace.outputs[0],new.inputs['Offset'])
    g.feed(new.outputs[0],end.inputs[0])
    mod=o.modifiers.new('海浪 · 世界坐标','NODES');mod.node_group=ng
def presentation():
    img=bpy.data.images.load(str(ROOT/'source'/('%d.png'%sid)))
    img.name='参考原画 · '+title
    img.use_fake_user=True;img.pack()
    note=bpy.data.texts.new('请先读我 · '+title)
    note.write('潮汐之上  /  '+title+'  ·  '+book['en']+'\n\n'+book['cue']+'\n\n')
    note.write('竖屏 2160 × 3840　·　60 fps　·　1—3600 帧　·　一个镜头\n')
    note.write('小键盘 0 进入或离开相机，右上角可切换叠加层，时间轴上设有镜头标记。\n')
    note.write('画面默认用实体模式便于检查模型，切到渲染模式可检查材质。可用左/右方向键逐帧检查。相机、船只、风、行人和鸟群都能单独修改。\n')
    note.write('着色器、海水、灯光、天幕采用原生节点重建。最终影片使用独立的渲染管线，体积云、反射、飞沫与后期光效请对照对应 MP4。\n')
    note.write('飞行动画保留海鸥、角色和水面波动。布料以周期形态键驱动，海浪采用几何节点，可在修改器中查看。\n')
    note.write('在大纲视图点亮「12   航迹与镜头标记」集合的眼睛，可从相机外观察三维航线与竖幅视锥。该集合不参与渲染。\n')
    note.write('在顶栏的场景菜单中选择「静帧 · 原画机位」，即可查看与原画对应的 3D 布景。该场景只有一帧，共享部分网格与动作。修改共享数据会同时影响两处。选回「潮汐之上」继续飞行。\n')
    if '入画版' in scene:
        comp=bpy.data.scenes[scene['入画版']]
        note.write('「'+comp.name+'」是第二条完整的 60 秒航线。第 '+str(comp['对应原画帧'])+' 帧经过参考机位。三套场景共享部分网格，修改共享材质前可按需创建单用户副本。\n')
        note.write('入画版的飞行路线在「画 12   航迹与镜头标记」集合中。\n')
    note.write('参考原画与场景贴图均已内嵌，本公开版不含音频。无需联网，也无需运行外部 Python。\n\n')
    for t,txt in book['marks']:note.write('%04d f     %06.3f s     %s\n'%(1+int(round(t*60)),t,txt))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.camera=cam;sp.clip_start=.042;sp.clip_end=11900.
                sp.use_local_camera=False
                sp.overlay.show_overlays=False;sp.show_gizmo=False
                sp.shading.type='SOLID'
                sp.shading.light='STUDIO'
                sp.shading.color_type='VERTEX'
                sp.shading.show_object_outline=False
                sp.shading.show_specular_highlight=False
                sp.shading.show_cavity=True
                sp.shading.cavity_type='WORLD'
                sp.region_3d.view_perspective='CAMERA'
                sp.region_3d.view_camera_zoom=9.5
                sp.region_3d.view_distance=20.
            if area.type=='TEXT_EDITOR':area.spaces.active.text=note
            if area.type=='IMAGE_EDITOR' and area.spaces.active.mode=='VIEW' and screen.name.startswith('UV'):
                area.spaces.active.image=img
    bpy.context.view_layer.objects.active=cam
    cam.select_set(True)
    scene.frame_set(1)
    bpy.ops.file.pack_all()
    print('Scene',sid,len(bpy.data.objects),'objects',len(bpy.data.meshes),'meshes',len(bpy.data.actions),'actions',flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False,check_existing=False)
    print('SAVED',dest,dest.stat().st_size,round(time.monotonic()-clock,2),'s',flush=True)
cam=camera()
lamps()
cyclorama()
seawater()
town()
characters()
scene.sync_mode='NONE'
annotation(scene,cache,book)
from blend_study import bind
study=bind(sid,scene,cam,ROOMS,G,mesh,wind,setcurve,jobname,cfg['seaBox'],'test' in tags or 'proxy' in tags)
if 'entry' in tags:
    import blend_entry
    entry_scene=blend_entry.build(sid,scene,study,ROOMS,G,mesh,wind,setcurve,move,morph,visible,cfg['seaBox'],cache,'test' in tags or 'proxy' in tags)
presentation()

