"""Audit the still-camera scene, including its links back to the flight."""
import bpy
import json,math
import numpy as np
from mathutils import Quaternion
def validate(root,sid,s,test,options):
    inv=json.loads((root/f'work/area{sid}/cabinet/inventory.json').read_text(encoding='utf8'))
    assert len(bpy.data.scenes)==(3 if '入画版' in s else 2) and not s.name.startswith('静帧')
    alt=bpy.data.scenes[s['原画机位']]
    cam=alt.camera
    assert cam and cam!=s.camera and cam.type=='CAMERA'
    assert alt.frame_start==alt.frame_end==inv['frame']
    assert alt.frame_current==inv['frame'],(alt.frame_current,inv['frame'])
    assert alt.render.fps==60 and (alt.render.resolution_x,alt.render.resolution_y)==(2160,3840)
    assert s.world==alt.world and not cam.animation_data and not cam.data.animation_data
    assert np.linalg.norm(np.asarray(cam.location)-inv['camera'])<.0001
    assert np.linalg.norm(np.asarray(cam.rotation_quaternion.to_matrix())-np.asarray(Quaternion(inv['orientation']).to_matrix()))<.00004
    assert abs(math.degrees(2.*math.atan(18./cam.data.lens))-inv['vfov'])<.0001
    assert s.camera.name not in alt.objects and cam.name not in s.objects
    detail={o['原画布景']:len(o.data.polygons) for o in alt.objects if '原画布景' in o}
    assert detail=={d['key']:d['triangles'] for d in inv['extra']}
    assert sum(detail.values())==alt['布景三角形']
    assert all('原画布景' not in o and '对照位移' not in o for o in s.objects)
    moved={o['对照位移']:o for o in alt.objects if '对照位移' in o}
    if not test:assert set(moved)==set(inv['offsets'])
    assert any(o.name in alt.objects for o in s.objects if o.type=='MESH')
    for idx,o in moved.items():
        delta=np.asarray(o.delta_location)
        assert np.linalg.norm(delta-(*inv['offsets'][idx],0.))<.0001
        src=s.objects.get(o.name[4:])
        assert src and src.data==o.data and src.animation_data.action==o.animation_data.action
        assert np.linalg.norm(np.asarray(src.delta_location))<.0001
    packed=[]
    for scene in (s,alt):
        followers=[o for o in scene.objects if o.constraints.get('围绕视点')]
        assert len(followers)==2
        assert all(o.constraints['围绕视点'].target==scene.camera for o in followers)
        sea=next(o for o in followers if o.modifiers)
        group=sea.modifiers[0].node_group
        who=next(n for n in group.nodes if n.bl_idname=='GeometryNodeObjectInfo')
        assert who.inputs['Object'].default_value==scene.camera
        images=[n.image for n in sea.material_slots[0].material.node_tree.nodes if n.type=='TEX_IMAGE']
        im=next(a for a in images if a.name.startswith('潮线'))
        assert im.packed_file and tuple(im.size)==(3072,3072)
        packed.append(im.name)
    if not test and 'proxy' not in options:
        assert packed[0]!=packed[1] and alt['近岸图']=='独立'
    for ob in alt.objects:
        if ob.name[:2].isdigit() and ob.name[2:4]=='  ':
            assert int(ob.name[:2]) not in inv['design'].get('omit',[])
    assert not any(o.type=='CURVE' for o in alt.objects)
    # Opening the companion composition and then the flight must restore
    # the original first camera and time in the active scene.
    win=bpy.context.window
    assert win.scene==s
    restore=s.frame_current
    win.scene=alt
    alt.frame_set(inv['frame'])
    dg=bpy.context.evaluated_depsgraph_get()
    dg.update()
    ref=np.array(cam.evaluated_get(dg).matrix_world.translation)
    print('Selected',win.scene.name,bpy.context.scene.name,alt.camera.name,cam.name,ref,tuple(cam.location),inv['camera'],flush=True)
    assert np.linalg.norm(ref-inv['camera'])<.0001,(ref,inv['camera'])
    if 'creature' in inv:
        wing=next(o for o in alt.objects if '悬停帧' in o)
        native=next(o for o in s.objects if '翼龙采样率' in o)
        assert wing.data==native.data and wing.animation_data is None
        actor=wing.evaluated_get(dg)
        assert not actor.hide_render and not actor.hide_viewport
        assert np.linalg.norm(np.asarray(actor.matrix_world.translation)-inv['creature']['position'])<.0001
        assert np.linalg.norm(np.asarray(actor.matrix_world.to_3x3())-np.asarray(Quaternion(inv['creature']['rotation']).to_matrix()))<.0001
        expected=np.asarray(wing.data.shape_keys.key_blocks[inv['frame']-901].data[37].co)
        assert np.linalg.norm(np.asarray(actor.data.vertices[37].co)-expected)<.001
    for o in followers:
        pos=np.array(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation)
        assert np.linalg.norm(pos[:2]-ref[:2])<.0001
    win.scene=s
    s.frame_set(restore)
    assert bpy.context.scene==s and bpy.context.scene.camera==s.camera
    print('Companion camera',cam.name,len(alt.objects),'objects',len(detail),'additional meshes',sum(detail.values()),'faces',packed,flush=True)
    return alt,dict(scene=alt.name,objects=len(alt.objects),frame=inv['frame'],camera=inv['camera'],
          vfov=inv['vfov'],shore=packed[1],setMeshCount=len(detail),setTriangles=sum(detail.values()),localOffsets=len(moved))
