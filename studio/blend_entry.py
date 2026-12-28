"""Native Blender reconstruction of the second continuous camera for every set.
The scene shares meshes only where their animation and shading agree. Position
changes and flight-specific actions use separate datablocks or local overrides.
This file is executed only when building the project, never on open.
"""
import bpy, os, sys, re, json, math
import numpy as np
from pathlib import Path
from mathutils import Vector
from blend_ocean import annotation,ocean
ROOT=Path(__file__).resolve().parent

def build(sid,scene,still,rooms,G,mesh,wind,setcurve,move,morph,visible,coast,cache,testing=False):
    job=cache/'entry'
    source=ROOT/'work'/f'area{sid}'/'landfall'
    info=json.loads((job/'actorbook.json').read_text(encoding='utf8'))
    rank=info['delta']
    book=json.loads((ROOT/'landbook.json').read_text(encoding='utf8'))[sid]
    data=json.loads((source/'inventory.json').read_text(encoding='utf8'))
    name=book['name']
    group=bpy.data.scenes.new('入画版 · '+name)
    group.use_fake_user=True
    group.world=scene.world
    group.unit_settings.system='METRIC'
    group.render.engine='CYCLES'
    group.frame_start=1;group.frame_end=3600
    group.frame_preview_start=1;group.frame_preview_end=3600
    for prop in ['samples','use_denoising','max_bounces','diffuse_bounces','glossy_bounces',
                 'transparent_max_bounces','preview_samples','use_preview_denoising']:
        setattr(group.cycles,prop,getattr(scene.cycles,prop))
    for prop in ['resolution_x','resolution_y','resolution_percentage','fps','fps_base','film_transparent','use_motion_blur','use_sequencer']:
        setattr(group.render,prop,getattr(scene.render,prop))
    group.render.motion_blur_shutter=151./360.
    for prop in ['file_format','color_mode','color_depth']:
        setattr(group.render.image_settings,prop,getattr(scene.render.image_settings,prop))
    for prop in ['view_transform','look','exposure','gamma']:
        setattr(group.view_settings,prop,getattr(scene.view_settings,prop))
    group.render.filepath='//画面输出/入画_'+name+'_'
    group['影片']='潮汐之上 · 入画版'
    group['镜头']=book['cue']
    group['时基']=scene['时基'];group['空间']=scene['空间']
    group['材质']=scene['材质']
    group['对应原画帧']=info['lensFrame']
    group['静态与船体三角形']=info['static']
    group['船舶数量']=info['count']
    scene['入画版']=group.name
    photo=still.camera
    table={}
    def bucket(tag):
        if tag not in table:
            room=bpy.data.collections.new('画 '+tag)
            room.color_tag='COLOR_%02d'%(1+len(table)%8)
            group.collection.children.link(room)
            table[tag]=room
        return table[tag]
    c=bpy.data.cameras.new('入画 · 竖向 36 mm')
    c.sensor_fit='VERTICAL';c.sensor_height=36.
    c.clip_start=.036;c.clip_end=11600.
    c.passepartout_alpha=1.;c.show_passepartout=True;c.display_size=.73
    cam=bpy.data.objects.new('入画 · '+name,c)
    bucket(rooms[0]).objects.link(cam)
    group.camera=cam
    with np.load(job/'camera.npz') as md:
        p=md['path']
        move(cam,p)
        setcurve(c,'lens',0,p[:,0],md['lens'],'垂直视角')
    for t,label in book['marks']:group.timeline_markers.new(label,frame=1+round(t*60))
    moved=set();mounted=set()
    for col in still.collection.children:
        target=bucket(col.name.removeprefix('景 '))
        for ob in col.objects:
            if ob==photo or ob.name.startswith('海鸥 · '):continue
            key=ob.get('原画布景','')
            label=ob.name.removeprefix('景 · ')
            test=re.match(r'(\d+)  ',label)
            idx=(str(int(test[1])) if test and '船长 m' in ob else label.split(' · ')[-1] if 'Crew' in label else None)
            if idx in rank:
                moved.add(idx)
                o=ob.copy();o.name='画 · '+label
                o.delta_location=Vector(ob.delta_location)+Vector((*rank[idx],.0))
                o['新航位']=idx
            elif key in info['props']:
                o=ob.copy();o.name='画 · '+label
                o.animation_data_clear()
                with np.load(job/(key+'.npz')) as md:move(o,md['path'])
                o['随船运动']=key
                mounted.add(key)
            elif '翼龙采样率' in ob:
                o=ob.copy()
                o.name='画 · 逐日 · 追翼'
                o.animation_data_clear()
                if '悬停帧' in o:del o['悬停帧']
                with np.load(job/'wyvern.npz') as md:
                    p=md['path']
                    move(o,p);visible(o,p[0,0],p[-1,0])
            elif ob.constraints.get('围绕视点'):
                o=ob.copy();o.name='画 · '+label
                o.constraints['围绕视点'].target=cam
                if len(o.modifiers)>0:
                    for mod in o.modifiers:
                        if mod.type!='NODES':continue
                        nodes=mod.node_group.copy()
                        mod.node_group=nodes
                        nodes.name='入画 · 九列涌浪'
                        for node in nodes.nodes:
                            if node.bl_idname=='GeometryNodeObjectInfo' and node.inputs['Object'].default_value==photo:
                                node.inputs['Object'].default_value=cam
                    if (source/'tideline.png').is_file():
                        sea=ocean(sid,coast,source,setcurve)
                        sea.name='入画 · 潮池、浅滩与白沫'
                        o.material_slots[0].link='OBJECT'
                        o.material_slots[0].material=sea
                        group['近岸图']='独立'
                    else:
                        assert testing,'Run shoremap.py --entry'
                        group['近岸图']='校样'
            else:o=ob
            target.objects.link(o)
    if not testing:
        assert set(rank)==moved,(moved,rank)
        assert mounted==set(info['props'])
    group['随船运动数']=len(mounted)
    # Add the reverse façades, lamp gallery, rocky guidance reefs and western
    # arch as separate editable assemblies, never as one welded duplicate.
    def tag(label):
        rooms.append(label)
        col=G.group(label)
        return len(rooms)-1,col
    def relink(col):
        group.collection.children.link(col)
        scene.collection.children.unlink(col)
    slot,col=tag('画 14   门楼、岩台与西岬')
    for d in data['props']:
        if d['kind']=='surf':continue
        key=d['key']
        with np.load(source/(key+'.npz')) as a:v=a['v'];f=a['f']
        assert len(f)==d['triangles']
        cloth=v[:,11]==16
        v[cloth,2]+=.31*v[cloth,12]
        obj=mesh('画 · '+d['name'],slot,v,f)
        obj['连续布景']=key;obj['类别']=d['kind']
        if np.any((v[:,11]>=11)&(v[:,11]<=14)):wind(obj,v,11)
        if np.any(cloth):wind(obj,v,16)
        if np.any(v[:,11]==17):wind(obj,v,17)
        del v,f
    if len(col.objects):
        relink(col)
    else:
        scene.collection.children.unlink(col)
        bpy.data.collections.remove(col)
    slot,col=tag('画 15   随行鸥群')
    with np.load(job/'gull.npz') as gull:
        v=gull['v'];f=gull['f'];b=gull['delta']
        for file in sorted(job.glob('gull??_??.npz')):
            with np.load(file) as d:
                p=d['path']
                o=mesh('画 · 海鸥 · '+file.stem[4:],slot,v,f)
                move(o,p);visible(o,p[0,0],p[-1,0])
                morph(o,v[:,:3],b,p[:,0],d['weight'],'拍翼')
    group['同行海鸥']=len(col.objects)
    relink(col)
    group.sync_mode='NONE'
    annotation(group,job,book)
    group.view_layers[0].objects.active=cam
    group.frame_set(info['lensFrame'])
    scene.frame_set(1)
    print('Entry flight',group.name,len(group.objects),'objects',len(mounted),'mounted on hulls',len(rank),'further displacements',flush=True)
    return group
