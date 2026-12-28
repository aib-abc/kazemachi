"""Reload and validate independently. Optionally render a local Cycles proof."""
import bpy,sys,os,numpy as np,json,time
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion
root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
sid=int(args[0]);options=set(args[1:])
test='test' in options
book=json.loads((root/'flightbook.json').read_text(encoding='utf8'))[sid]
config=json.loads((root/('work/area%d/world.json'%sid)).read_text(encoding='utf8'))
cache=Path(os.getenv('TIDE_CACHE',str(root/'work')))/('motion%d'%sid)
dst=Path(os.getenv('TIDE_PRINT',str(root.parent/'03_模型与相机')))
key='%02d_%s'%(sid,book['name'])+('_test' if test else '')
file=dst/(key+'.blend')
t0=time.monotonic()
bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
s=bpy.context.scene
cam=s.camera
assert (s.frame_start,s.frame_end,s.render.fps)==(1,3600,60)
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(2160,3840,100)
assert len(s.timeline_markers)==len(book['marks'])
assert {(m.name,m.frame) for m in s.timeline_markers}=={(txt,1+round(t*60.)) for t,txt in book['marks']}
folder=bpy.data.collections.get('12   航迹与镜头标记')
assert folder.hide_render and len(folder.objects)==1+len(book['marks'])
assert any(im.name.startswith('潮线') and im.packed_file for im in bpy.data.images)
assert all(ob.hide_render for ob in folder.objects)
assert cam.data.sensor_fit=='VERTICAL' and cam.data.sensor_height==36.
assert not bpy.data.libraries
packed=[]
for a in bpy.data.images:
    if a.source=='FILE' and a.type=='IMAGE':
        print(a.name,'stored',a.packed_file.size if a.packed_file else 'EXTERNAL',flush=True)
        assert a.packed_file and a.packed_file.size
        assert a.size[0] and a.size[1]
        packed.append(a.name)
assert not bpy.data.sounds and (s.sequence_editor is None or len(s.sequence_editor.sequences_all)==0)
assert len(s.objects)>20 and len(packed)>=6
expected=sum(g['triangles'] for g in config['groups'] if g['kind']!='surf')
ships=len([o for o in s.objects if '船长 m' in o])
if not test:
    assert int(s['静态与船体三角形'])==expected
    assert ships==len(config['moorings'])
    if sid==5:
        dragon=next(o for o in s.objects if '翼龙采样率' in o)
        assert len(dragon.data.shape_keys.key_blocks)==2701
        expected_pos=np.load(cache/'dragon_local.npy',mmap_mode='r')
        for n in [0,333,801,862,1205,2061,2699,2700]:
            s.frame_set(901+n)
            shape=dragon.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            xyz=np.empty(expected_pos.shape[1:],'f4');shape.vertices.foreach_get('co',xyz.ravel())
            mismatch=float(np.max(np.linalg.norm(xyz-expected_pos[n],axis=1)))
            print('Dragon',901+n,'time',dragon.data.shape_keys.eval_time,'key',dragon.data.shape_keys.key_blocks[n].frame,'deviation',mismatch,flush=True)
            assert mismatch<.000415,mismatch
for o in s.objects:
    if o.type=='MESH':
        assert len(o.data.vertices)>0 and len(o.data.polygons)>0
        assert all(m and m.use_nodes and any(n.type=='OUTPUT_MATERIAL' and n.inputs[0].is_linked for n in m.node_tree.nodes) for m in o.data.materials)
        if '三角形' in o:assert o['三角形']==len(o.data.polygons) and o.data.attributes.get('Pigment') is not None
with np.load(cache/'camera.npz') as raw:
    path=raw['path'];vfov=raw['vfov']
trajectory=next(o for o in folder.objects if '间隔' in o)
points=trajectory.data.splines[0].points
assert len(points)==3601
rawline=np.empty((len(points),4),'f4');points.foreach_get('co',rawline.ravel())
assert np.max(np.abs(rawline[:,:3]-path[:,1:4]))<.0001
for icon in folder.objects:
    if '对应帧' not in icon:continue
    k=icon['对应帧']-1
    assert np.max(np.abs(np.array(icon.location)-path[k,1:4]))<.0001
    assert np.max(np.abs(np.array(icon.rotation_quaternion)-path[k,4:8]))<.0001
def plotted(owner,key,count):
    curves=owner.animation_data.action.fcurves
    out=[]
    for j in range(count):
        q=curves.find(key,index=j)
        assert q and len(q.keyframe_points)==len(path)
        out.append([q.evaluate(n) for n in range(1,len(path)+1)])
    return np.asarray(out,dtype='f8').T
assert len(path)==3601 and not cam.constraints and cam.parent is None and np.all(path[:,0]==np.arange(1,len(path)+1))
delta_cam=plotted(cam,'location',3)-path[:,1:4]
delta_q=plotted(cam,'rotation_quaternion',4)-path[:,4:8]
vf=2.*np.rad2deg(np.arctan(18./plotted(cam.data,'lens',1)[:,0]))
fc_error=[float(np.max(np.linalg.norm(d,axis=1))) for d in (delta_cam,delta_q)]+[float(np.max(np.abs(vf-vfov.ravel())))]
assert all(v<.0001 for v in fc_error),fc_error
print('Camera position, rotation and lens, 3600 frames and outgoing endpoint',fc_error,flush=True)
errs=[]
for frame in sorted(set([1,300,1801,3442,3600]+[1+round(t*60) for t,name in book['marks']])):
    s.frame_set(frame)
    p=cam.matrix_world.translation
    r=cam.matrix_world.to_quaternion()
    ref=path[frame-1]
    delta=(Vector(ref[1:4])-p).length
    rd=np.linalg.norm(np.asarray(r.to_matrix())-np.asarray(Quaternion(ref[4:8]).to_matrix()))
    fov=2.*np.rad2deg(np.arctan(18./cam.data.lens))
    errs.append((delta,rd,abs(fov-float(vfov[frame-1]))))
    assert delta<.001 and rd<.00004 and errs[-1][2]<.0001,(frame,errs[-1])
    assert all(np.isfinite(tuple(ob.location)).all() for ob in s.objects)
dmax=np.max(errs,axis=0)
report=dict(name=key,bytes=file.stat().st_size,scene=s.name,objects=len(s.objects),meshes=len(bpy.data.meshes),
          shipCount=ships,modelTriangles=int(s['静态与船体三角形']),frames=3600,rate=60,images=packed,
          tracks=len(bpy.data.sounds),actions=len(bpy.data.actions),shapeKeys=sum(len(z.key_blocks) for z in bpy.data.shape_keys),
          markerCount=len(s.timeline_markers),cameraSamplesChecked=len(errs),fcurveFramesChecked=3600,keyDifferences=fc_error,max_position_error_m=dmax[0],max_matrix_error=dmax[1],max_vfov_deg=dmax[2])
sys.path.insert(0,str(root))
from audit_study import validate
alt,report['referenceStudy']=validate(root,sid,s,test,options)
if 'entry' in options or '入画版' in s:
    from audit_entry import inspect_entry
    second,report['entry']=inspect_entry(root,sid,s,alt,cache,plotted,options)
print('AUDIT',json.dumps(report,ensure_ascii=False),flush=True)
(root/'work'/('blender%d%s.json'%(sid,'test' if test else 'proxy' if 'proxy' in options else ''))).write_text(json.dumps(report,indent=1,ensure_ascii=False),encoding='utf8')
if 'preview' in options or 'still' in options or 'approach' in options:
    stamp=next((float(x[1:]) for x in options if x.startswith('@')),[0,15.64,8.53,22.94,35.6,22.46][sid])
    if 'approach' in options:
        s=second
        bpy.context.window.scene=s
        s.frame_set(s['对应原画帧'])
    elif 'still' in options:
        s=alt
        bpy.context.window.scene=s
        s.frame_set(s.frame_start)
    else:s.frame_set(1+round(stamp*60))
    s.render.resolution_x=360;s.render.resolution_y=640
    s.render.resolution_percentage=100
    s.render.engine='CYCLES'
    s.cycles.samples=6
    s.cycles.max_bounces=1;s.cycles.transparent_max_bounces=8
    s.cycles.use_denoising=True;s.cycles.device='CPU'
    s.render.use_compositing=False
    s.render.filepath=str(root/'check'/('Blender%d_%04d.png'%(sid,round(stamp*100))))
    s.render.image_settings.color_depth='8'
    if 'still' in options:s.render.filepath=str(root/'check'/('Study%d.png'%sid))
    if 'approach' in options:s.render.filepath=str(root/'check'/('EntryNative%d.png'%sid))
    bpy.ops.render.render(write_still=True,scene=s.name)
print('ALL GOOD',round(time.monotonic()-t0,2),flush=True)
