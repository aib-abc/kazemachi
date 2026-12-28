"""Attach baked secondary lighting to unused slots of per-vertex data.
Slot 15 in [5,6] marks an enhanced mineral surface for the fragment shader.
This is read only during lighting, never as a mesh transform.
"""
from pathlib import Path
from functools import lru_cache
import os,numpy as np,hashlib,json
root=Path(__file__).resolve().parent
@lru_cache(5)
def field(sc,group='landfall'):
    folder=root/'work'/('area%d'%sc)/group
    path=folder/'radiance.npz'
    if not path.exists() or os.getenv('TIDE_REFLECT','1')=='0':return {},{}
    info=json.loads((folder/'returns.json').read_text(encoding='utf8'))
    assert info['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
    with np.load(path) as h:
        data={key:h[key] for key in h.files}
    assert set(data)==set(r['key'] for r in info['groups'])
    digests={r['key']:r['mesh'] for r in info['groups']}
    back=folder/'backlight.npz'
    if back.exists():
        control=json.loads((folder/'reverse.json').read_text(encoding='utf8'))
        assert control['sha256']==hashlib.sha256(back.read_bytes()).hexdigest()
        assert control['orientation']==-1 and control['lights']==info['lights']
        assert digests=={r['key']:r['mesh'] for r in control['groups']}
        with np.load(back) as h:
            assert set(h.files)==set(data)
            for key,item in list(data.items()):
                data[key]=item.astype('u2')*256+h[key]
    return data,digests
def with_light(sc,d,arrays,group='landfall'):
    v,f=arrays
    store,sig=field(sc,group)
    key=d['key']
    if key in store:
        assert hashlib.sha256(np.ascontiguousarray(v[:,:6],'f4').tobytes()).hexdigest()==sig[key],('Changed; recompute mineral light',sc,key)
        k=store[key]
        mask=np.isin(v[:,11].astype('i4'),[4,5,18,28,30])
        assert k.shape==(len(v),4)
        if k.dtype==np.uint16:
            # Two 8-bit hemispheres occupy one integer-valued float. The
            # vertex shader separates the bytes before raster interpolation.
            v[mask,12:16]=k[mask].astype('f4')
            v[mask,15]+=65536.
        else:
            v[mask,12:16]=k[mask].astype('f4')/255.
            v[mask,15]+=5.
    return v,f
