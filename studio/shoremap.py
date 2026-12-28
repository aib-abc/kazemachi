"""Bake the film renderer's actual world-space shoreline distance field
for the native Blender materials. Red stores metres / 64, 16 bit non-color."""
from pathlib import Path
import os,sys
import numpy as np, json,subprocess as sp
from types import SimpleNamespace
from render import Frame,make_context,load_geo
os.chdir(Path(__file__).resolve().parent)
def shore(ctx,sc,study=False,entry=False):
    path=Path('work/area%d'%sc)
    cfg=json.loads((path/'world.json').read_text(encoding='utf8'))
    geometry=load_geo
    if study:
        import cabinet
        path=cabinet.folder(sc)
        cfg,_=cabinet.shifted(sc,cfg)
        geometry=lambda k,d:cabinet.load_geom(k,d,load_geo)
    if entry:
        import landfall
        cfg=landfall.world(sc)
        path=landfall.directory(sc)
        geometry=landfall.geom
    land=[]
    for g in cfg['groups']:
        if entry and (g['key'] in landfall.MOVES or g['kind']=='surf'):continue
        if g['kind']=='boat' or g['low'][2]>2.2 or g['high'][2]<-.12:continue
        vertices,faces=geometry(sc,g)
        visible=np.isin(vertices[:,11].astype(int),[4,2,5,18,28,30])
        if not np.any(visible):continue
        z=vertices[:,2][faces]
        clip=(z.min(1)<=2.2)&(z.max(1)>=-.12)
        if not np.any(clip):continue
        ids,indices=np.unique(faces[clip].ravel(),return_inverse=True)
        vb=ctx.buffer(vertices[ids].tobytes())
        ib=ctx.buffer(np.asarray(indices,'i4').tobytes())
        attrs=[(vb,'3f 3f 2f 3f 1f 4f','pos','norm','uv_in','tint','matid','params')]
        land.append(SimpleNamespace(d=g,data=attrs,ib=ib))
        del vertices,faces,ids,indices,z
    n=4096 if entry else 3072
    tex=Frame.littoral(SimpleNamespace(ctx=ctx,land=land),cfg['seaBox'],n)
    values=np.frombuffer(tex.read(),dtype='f2').reshape(n,n)
    assert np.isfinite(values).all() and values.min()==0. and values.max()>32.
    depth=np.clip(np.rint(values.astype('f4')*(65535./64.)),0,65535).astype('<u2')
    dest=path/'tideline.png'
    tmp=dest.with_suffix('.baking.png')
    sp.run(['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pixel_format','gray16le','-video_size',f'{n}x{n}','-i','pipe:0','-filter_threads','2','-vf','vflip,format=gray16be','-c:v','png','-frames:v','1','-threads','1',str(tmp)],input=depth.tobytes(),check=True)
    raw=sp.check_output(['ffmpeg','-v','error','-nostdin','-threads','1','-i',str(tmp),'-vf','vflip,format=gray16le','-f','rawvideo','pipe:1'])
    assert raw==depth.tobytes()
    tmp.replace(dest)
    print('Coast',sc,len(land),'groups',n,'samples per side',dest.stat().st_size,'bytes',ctx.error,flush=True)
    tex.release()
    for ob in land:ob.data[0][0].release();ob.ib.release()
if __name__=='__main__':
    ctx=make_context()
    args=sys.argv[1:]
    for sc in map(int,[x for x in args if x.isdigit()] or range(1,6)):shore(ctx,sc,'--study' in args,'--entry' in args)
    ctx.release()
