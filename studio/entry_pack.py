"""Bake the additional five Blender cameras and hero motion in sidecar data."""
import sys,math,json,os,csv,numpy as np
from pathlib import Path
from posepack import pose_dir,save,path,camera,flocks
import entry_birds,landfall as lf,cabinet,residents
from surface import V
entry_birds.mount()
book=json.loads((lf.ROOT/'landbook.json').read_text(encoding='utf8'))
def bake(sc):
    base=pose_dir(sc)/'entry'
    base.mkdir(exist_ok=True,parents=True)
    camera(sc,base,lf,book,'入画飞行数据')
    flocks(sc,base)
    cfg=lf.world(sc)
    raw=json.loads((base0(sc)/'world.json').read_text(encoding='utf8'))
    iso=cabinet.shifted(sc,raw,False)[0]
    origin=lf.timecode(sc)
    ts=np.arange(3601,dtype='f8')/60.
    props=[g['key'] for g in cfg['groups'] if g['key'] in lf.MOVES]
    for key in props:
        h,R=zip(*(lf.mount(key,t) for t in ts))
        p=path(ts,h,R)
        match=p[round(origin*60)]
        assert np.linalg.norm(match[1:4])<1.e-5 and abs(abs(match[4])-1.)<1.e-5
        save(base/(key+'.npz'),path=p)
    if sc==5:
        t=ts[900:]
        h,R=zip(*(lf.dragon(u) for u in t))
        save(base/'wyvern.npz',path=path(t,h,R))
    extra={}
    ordinals=[k for k,d in enumerate(raw['groups'],1) if d['kind']=='boat']
    assert len(ordinals)==len(cfg['moorings'])
    boatdata={}
    for k,p in enumerate(cfg['moorings']):
        off=np.array(p[:2])-iso['moorings'][k][:2]
        key=str(ordinals[k])
        boatdata[key]=p
        if np.max(abs(off))<1.e-6:continue
        extra[key]=off.tolist()
        for j,(ship,*_) in enumerate(residents.CREW.get(sc,[])):
            if k==ship:extra['Crew%02d'%j]=off.tolist()
    with np.load(base/'camera.npz') as cam:
        row=cam['path'][round(origin*60)]
        ref=json.loads(cabinet.config(sc).read_text(encoding='utf8'))
        assert np.allclose(row[1:4],ref['camera'],atol=2.e-5)
        assert abs(abs(np.dot(row[4:8],ref['orientation']))-1)<.00001
        assert abs(cam['vfov'][round(origin*60)]-ref['vfov'])<.00001
    checks=dict(lensFrame=cabinet.frame(sc),sid=sc,props=props,delta=extra,ships=boatdata,count=len(cfg['moorings'])+({1:1,2:6}.get(sc,0)),static=sum(g['triangles'] for g in cfg['groups'] if g['kind']!='surf'))
    (base/'actorbook.json').write_text(json.dumps(checks,indent=1,ensure_ascii=False),encoding='utf8')
    print('Baked',sc,len(props),len(extra),checks['static'],'faces',flush=True)
def base0(i):return lf.directory(i).parent
if __name__=='__main__':
    for sc in list(map(int,sys.argv[1:])) or range(1,6):bake(sc)
