"""Read the packed project back and evaluate both the camera and its rig."""
import bpy,sys,math,numpy as np,os,json
from pathlib import Path
from mathutils import Quaternion
def inspect_entry(root,sid,scene,still,cache,plotted,options):
    g=bpy.data.scenes[scene['入画版']]
    assert len(bpy.data.scenes)==3 and g!=scene and g!=still
    assert (g.render.fps,g.frame_start,g.frame_end,g.render.resolution_x,g.render.resolution_y)==(60,1,3600,2160,3840)
    cam=g.camera
    assert cam!=still.camera and cam.type=='CAMERA' and cam.data.sensor_fit=='VERTICAL'
    assert cam.name not in scene.objects and scene.camera.name not in g.objects
    assert not cam.constraints and not cam.parent
    book=json.loads((root/'landbook.json').read_text(encoding='utf8'))[sid]
    job=cache/'entry'
    info=json.loads((job/'actorbook.json').read_text(encoding='utf8'))
    folder=g.collection.children['画 12   航迹与镜头标记']
    assert len(folder.objects)==len(book['marks'])+1 and folder.hide_render
    assert {(x.name,x.frame) for x in g.timeline_markers}=={(label,1+round(t*60)) for t,label in book['marks']}
    with np.load(job/'camera.npz') as data:
        path=data['path'];vfov=data['vfov']
    trajectory=next(o for o in folder.objects if '间隔' in o)
    points=trajectory.data.splines[0].points
    assert len(points)==3601
    line=np.empty((len(points),4),'f4');points.foreach_get('co',line.ravel())
    assert np.max(np.abs(line[:,:3]-path[:,1:4]))<.0001
    d=plotted(cam,'location',3)-path[:,1:4]
    q=plotted(cam,'rotation_quaternion',4)-path[:,4:8]
    fv=2.*np.rad2deg(np.arctan(18./plotted(cam.data,'lens',1)[:,0]))
    curves=[float(np.max(np.linalg.norm(a,axis=1))) for a in (d,q)]+[float(np.max(np.abs(fv-vfov.ravel())))]
    assert all(v<.0001 for v in curves)
    assert '入画版' in g.name and g['对应原画帧']==info['lensFrame']
    assert g['静态与船体三角形']==info['static'] and g['船舶数量']==info['count']
    assert not bpy.data.sounds and (g.sequence_editor is None or len(g.sequence_editor.sequences_all)==0)
    followers=[o for o in g.objects if o.constraints.get('围绕视点')]
    assert len(followers)==2 and all(o.constraints['围绕视点'].target==cam for o in followers)
    sea=next(o for o in followers if o.modifiers)
    group=sea.modifiers[0].node_group
    who=next(n for n in group.nodes if n.bl_idname=='GeometryNodeObjectInfo')
    assert who.inputs['Object'].default_value==cam
    assert sum(1 for n in group.nodes if n.label.startswith('波长'))==9
    images=[n.image for n in sea.material_slots[0].material.node_tree.nodes if n.type=='TEX_IMAGE']
    im=next(a for a in images if a.name.startswith('潮线'))
    test='proxy' in options or 'test' in options
    if not test:assert im.packed_file and tuple(im.size)==(4096,4096)
    with (root/'work'/f'area{sid}'/'landfall'/'inventory.json').open(encoding='utf8') as f:
        inv=json.load(f)
    expected={x['key']:x['triangles'] for x in inv['props'] if x['kind']!='surf'}
    new={o['连续布景']:int(o['三角形']) for o in g.objects if '连续布景' in o}
    assert expected==new,(expected,new)
    if not test:
        assert set(info['delta'])=={o['新航位'] for o in g.objects if '新航位' in o}
        assert len(info['ships'])==sum(1 for o in g.objects if '船长 m' in o)
        count=sum(int(o.get('三角形',0)) for o in g.objects if o.type=='MESH' and (o.name[:2].isdigit() or '原画布景' in o or '连续布景' in o or '船长 m' in o))
        assert count==info['static'],(count,info['static'])
    assert g['同行海鸥']==len(list(job.glob('gull??_??.npz')))
    assert not any(o.name.startswith('海鸥 · ') for o in g.objects)
    mounts={o['随船运动']:o for o in g.objects if '随船运动' in o}
    assert set(mounts)==set(info['props'])
    for key,ob in mounts.items():
        with np.load(job/(key+'.npz')) as v:z=v['path']
        assert np.max(abs(plotted(ob,'location',3)-z[:,1:4]))<.0001
        assert np.max(abs(plotted(ob,'rotation_quaternion',4)-z[:,4:8]))<.0001
    win=bpy.context.window
    win.scene=still
    still.frame_set(info['lensFrame'])
    graph=bpy.context.evaluated_depsgraph_get();graph.update()
    refmat=still.camera.evaluated_get(graph).matrix_world.copy()
    if sid==5:
        hold=next(o for o in still.objects if '翼龙采样率' in o)
        portrait=hold.evaluated_get(graph).matrix_world.copy()
    win.scene=g
    assert bpy.context.scene==g and g.camera==cam
    ts=sorted({1,247,1613,2367,3196,3600,*[1+round(t*60) for t,l in book['marks']]})
    errors=[]
    for t in ts:
        g.frame_set(t)
        graph=bpy.context.evaluated_depsgraph_get();graph.update()
        c=cam.evaluated_get(graph).matrix_world
        xyz=np.array(c.translation);R=np.array(c.to_quaternion().to_matrix())
        ref=path[t-1]
        err=np.linalg.norm(xyz-ref[1:4]);rms=np.linalg.norm(R-np.array(Quaternion(ref[4:8]).to_matrix()))
        assert err<.00015 and rms<.00007,(t,err,rms)
        errors.append((err,rms))
        if sid==5:
            drake=next(o for o in g.objects if '翼龙采样率' in o)
            drake=drake.evaluated_get(graph)
            if t>=901:
                with np.load(job/'wyvern.npz') as packet:pose=packet['path'][t-901]
                assert not drake.hide_render and not drake.hide_viewport
                assert np.linalg.norm(np.array(drake.matrix_world.translation)-pose[1:4])<.00015
                assert np.linalg.norm(np.array(drake.matrix_world.to_3x3())-np.array(Quaternion(pose[4:8]).to_matrix()))<.0001
            else:assert drake.hide_render
    g.frame_set(info['lensFrame'])
    graph=bpy.context.evaluated_depsgraph_get();graph.update()
    lens=cam.evaluated_get(graph)
    assert np.linalg.norm(np.array(lens.matrix_world)-np.array(refmat))<.0002
    assert abs(still.camera.data.lens-lens.data.lens)<.0002
    for ob in mounts.values():assert np.linalg.norm(np.array(ob.evaluated_get(graph).matrix_world)-np.eye(4))<.0002
    if sid==5:
        dragon=next(o for o in g.objects if '翼龙采样率' in o)
        hold=next(o for o in still.objects if '翼龙采样率' in o)
        assert dragon.data==hold.data
        assert np.linalg.norm(np.array(dragon.evaluated_get(graph).matrix_world)-np.array(portrait))<.0002
    win.scene=scene
    scene.frame_set(1)
    print('Continuous second camera, animated optics, matching frame, cast and shore OK',flush=True)
    return g,dict(name=g.name,totalObjects=len(g.objects),boats=info['count'],meshTriangles=info['static'],markers=len(g.timeline_markers),
        shore=im.name,matchFrame=info['lensFrame'],sampleCount=3600,errors=curves,matricesChecked=len(ts),maxPositionError=float(max(a[0] for a in errors)),
        mounted=len(mounts),gulls=int(g['同行海鸥']),editionTriangles=sum(new.values()),independentSound=False)
