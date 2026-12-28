"""Linked camera studies in a second scene. All props are real meshes.
Reuse the animation rig and timing while keeping editorial set changes local.
No linked files or embedded code required after the project has been saved."""
import math,json
import bpy
from mathutils import Vector
import numpy as np
import cabinet
from blend_ocean import ocean
def reproject(o,design,sid):
    from blend_palette import panorama
    # Preserve the full horizon and both hemispheres. This is spherical
    # geometry with an azimuth remap, so the water reflects the same clouds.
    m=o.data=o.data.copy()
    m.name='原画机位 · 高积云'
    xyz=np.empty((len(m.vertices),3),'f4')
    m.vertices.foreach_get('co',xyz.ravel())
    x=np.arctan2(xyz[:,0],xyz[:,1])-math.radians(design['pose'][3])
    z=np.arctan2(xyz[:,2],np.hypot(xyz[:,0],xyz[:,1]))
    name,center,scale,pitch=design['clouds']
    u=(.5+(center-.5)/.837+np.arctan2(scale*np.sin(x),np.cos(x))/math.pi)%2.
    v=design.get('cloudToe',.933)-z*pitch
    idx=np.empty(len(m.loops),'i4')
    m.loops.foreach_get('vertex_index',idx)
    for attr,axis in [('Open',np.where(u>1.5,u-2.,u)),('Inland',np.where(u<.5,u+1.,u-1.))]:
        uv=np.stack([.0815+.837*axis,np.clip(1.-v,.003,.997)],axis=1)
        m.uv_layers[attr].data.foreach_set('uv',np.ascontiguousarray(uv[idx],'f4').ravel())
    def ss(a,b,t):
        val=np.clip((t-a)/(b-a),0.,1.)
        return val*val*(3.-2.*val)
    q=ss(.903,1.097,u)*(1.-ss(1.903,2.097,u))+(1.-ss(-.097,.097,u))
    a,b=design.get('cloudHaze',(-.061,.099))
    fade=np.column_stack([q,ss(.056,-.642,v),.945*(1.-ss(a,b,np.sin(z)))])
    m.attributes['Feather'].data.foreach_set('vector',np.ascontiguousarray(fade,'f4').ravel())
    if name!=['','vault','nimbus','spire','nimbus','spire'][sid]:
        m.materials[0]=panorama(sid,{'studySky':name})
    m.update()
def bind(sid,scene,cam,rooms,gallery,mesh,wind,setcurve,tag,coast,testing=False):
    source=cabinet.folder(sid)
    info=json.loads(cabinet.config(sid).read_text(encoding='utf8'))
    assert info['design']==cabinet.get(sid)
    design=info['design']
    omissions=set(design.get('omit',[]))
    shifts=info['offsets']
    still=bpy.data.scenes.new('静帧 · 原画机位 · '+design['title'])
    still.use_fake_user=True
    still.world=scene.world
    still.unit_settings.system='METRIC'
    still.render.engine='CYCLES'
    for prop in ['samples','use_denoising','max_bounces','diffuse_bounces',
                 'glossy_bounces','transparent_max_bounces','preview_samples','use_preview_denoising']:
        setattr(still.cycles,prop,getattr(scene.cycles,prop))
    still.cycles.samples=64
    for prop in ['resolution_x','resolution_y','resolution_percentage','fps','fps_base','film_transparent','use_motion_blur']:
        setattr(still.render,prop,getattr(scene.render,prop))
    for prop in ['file_format','color_mode','color_depth']:
        setattr(still.render.image_settings,prop,getattr(scene.render.image_settings,prop))
    for prop in ['view_transform','look','exposure','gamma']:
        setattr(still.view_settings,prop,getattr(scene.view_settings,prop))
    still.render.use_sequencer=False
    still.render.filepath='//画面输出/'+tag+'_原画机位_'
    still.frame_start=info['frame']
    still.frame_end=info['frame']
    still.timeline_markers.new(design['title'],frame=info['frame'])
    coll={}
    def bucket(name):
        if name not in coll:
            d=bpy.data.collections.new('景 '+name)
            d.color_tag=gallery.k[name].color_tag
            still.collection.children.link(d)
            coll[name]=d
        return coll[name]
    lens=bpy.data.cameras.new('原画视场 · '+design['title'])
    lens.sensor_fit='VERTICAL';lens.sensor_height=36.
    lens.clip_start=.034;lens.clip_end=11600.
    lens.passepartout_alpha=1.;lens.show_passepartout=True;lens.display_size=.36
    lens.lens=18./math.tan(math.radians(info['vfov'])*.5)
    photo=bpy.data.objects.new('原画机位 · '+design['title'],lens)
    bucket(rooms[0]).objects.link(photo)
    photo.location=info['camera'];photo.rotation_mode='QUATERNION'
    photo.rotation_quaternion=info['orientation']
    still.camera=photo
    photo['垂直视场角']=info['vfov']
    moved=set()
    for room in rooms:
        if room not in gallery.k:continue
        for ob in list(gallery.k[room].objects):
            if ob is cam or ob==cam:continue
            name=ob.name
            num=int(name[:2]) if name[:2].isdigit() and name[2:4]=='  ' else None
            if num in omissions:continue
            idx=str(num) if '船长 m' in ob else name.split(' · ')[-1] if 'Crew' in name else None
            if idx in shifts:
                o=ob.copy();o.name='景 · '+name
                o.delta_location=(*shifts[idx],0.)
                o['对照位移']=idx
                moved.add(idx)
            elif '翼龙采样率' in ob and 'creature' in info:
                o=ob.copy();o.name='景 · '+name
                o.animation_data_clear()
                o.rotation_mode='QUATERNION'
                o.location=info['creature']['position']
                o.rotation_quaternion=info['creature']['rotation']
                o.hide_viewport=False;o.hide_render=False
                o['悬停帧']=info['frame']
            elif ob.type=='LIGHT' and name=='太阳 · 午后' and 'sun' in design:
                o=ob.copy();o.name='景 · '+name
                d=Vector(design['sun']).normalized()
                o.location=d*300.
                o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
            elif ob.constraints.get('围绕视点'):
                o=ob.copy();o.name='景 · '+name
                o.constraints['围绕视点'].target=photo
                if not len(o.modifiers):reproject(o,design,sid)
                if len(o.modifiers)>0:
                    for modifier in o.modifiers:
                        if modifier.type!='NODES':continue
                        group=modifier.node_group.copy()
                        modifier.node_group=group
                        group.name='原画机位 · 九列涌浪'
                        for node in group.nodes:
                            if node.bl_idname=='GeometryNodeObjectInfo' and node.inputs['Object'].default_value==cam:
                                node.inputs['Object'].default_value=photo
                    if (source/'tideline.png').exists():
                        # Slot overrides are local to this object and leave the
                        # camera-following mesh and the first sea untouched.
                        sea=ocean(sid,coast,source,setcurve)
                        sea.name='原画机位 · 近岸白沫'
                        o.material_slots[0].link='OBJECT'
                        o.material_slots[0].material=sea
                        still['近岸图']='独立'
                    else:
                        assert testing,'Bake the corresponding study shore map before the final build.'
                        still['近岸图']='校样'
            else:o=ob
            bucket(room).objects.link(o)
    if not testing:assert moved==set(shifts),str(set(shifts)-moved)
    # Temporarily create through the same mesh builder as the main film,
    # then detach the entire collection before the first evaluation.
    slot=len(rooms)
    rooms.append('13   原画机位专用布景')
    extra=gallery.group(rooms[slot])
    triangles=0
    for i,(d,v,f) in enumerate(cabinet.objects(sid)):
        assert d['triangles']==len(f) and len(v)==d['count']
        label='景 %02d  %s'%(i+1,d['name'])
        cloth=v[:,11]==16
        v[cloth,2]+=.31*v[cloth,12]
        obj=mesh(label,slot,v,f)
        obj['原画布景']=d['key'];obj['类别']=d['kind']
        if d["kind"]=="plant" and np.any((v[:,11]>=11)&(v[:,11]<=14)):wind(obj,v,11)
        if np.any(cloth):wind(obj,v,16)
        if np.any(v[:,11]==17):wind(obj,v,17)
        triangles+=len(f)
        del v,f
    still.collection.children.link(extra)
    scene.collection.children.unlink(extra)
    assert all('原画布景' not in o and '对照位移' not in o for o in scene.objects)
    still['布景三角形']=triangles
    still['对应原画']=tag
    still['说明']='静帧对照专用。与飞行场景共享部分网格、灯光、帆船和角色动画。'
    scene['原画机位']=still.name
    still.view_layers[0].objects.active=photo
    still.frame_set(info['frame'])
    scene.frame_set(1)
    assert bpy.context.scene==scene
    print('Still camera',still.name,'new triangles',triangles,'offsets',len(moved),'frame',info['frame'],flush=True)
    return still
