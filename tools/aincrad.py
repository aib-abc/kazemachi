"""Pack the four local Aincrad SourceArt exports into compact runtime meshes.
Run python tools/aincrad.py /path/to/Aincrad/UE5/SourceArt. Requires numpy.
This only reads the triangle meshes written by the supplied Blender exporter.
"""
from pathlib import Path
import struct, gzip, zlib, sys, json
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
MAPS={'castle':'01_Castle','origin':'02_Town','cabin':'03_Cabin','labyrinth':'04_Labyrinth'}

def read_mesh(path,chunk):
    raw=path.read_bytes()
    assert raw.startswith(b'Kaydara FBX Binary') and struct.unpack_from('<I',raw,23)[0]==7400
    def nodes(offset,limit):
        while offset+13<=limit:
            end,count,nbytes,length=struct.unpack_from('<3IB',raw,offset)
            if end==0:break
            assert offset<end<=len(raw)
            start=offset+13
            yield raw[start:start+length].decode('ascii'),(start+length,nbytes,end)
            offset=end
    def find(node,name):
        i,b,end=node
        return next(value for key,value in nodes(i+b,end) if key==name)
    def array(node):
        i,b,_=node
        kind=chr(raw[i]);num,encoding,size=struct.unpack_from('<III',raw,i+1)
        data=raw[i+13:i+13+size]
        if encoding:data=zlib.decompress(data)
        return np.frombuffer(data,{'i':'<i4','d':'<f8','f':'<f4'}[kind],num)
    root=(27,0,len(raw))
    geom=find(find(root,'Objects'),'Geometry')
    pos=array(find(geom,'Vertices')).reshape(-1,3)
    idx=array(find(geom,'PolygonVertexIndex')).reshape(-1,3).copy()
    assert np.all(idx[:,2]<0) and np.all(idx[:,:2]>=0)
    idx[:,2]=~idx[:,2]
    mat=array(find(find(geom,'LayerElementMaterial'),'Materials'))
    if len(mat)==1:mat=np.repeat(mat,len(idx))
    assert len(mat)==len(idx)==chunk['triangles']
    assert np.allclose(pos.min(0),chunk['lo'],atol=.001) and np.allclose(pos.max(0),chunk['hi'],atol=.001)
    assert mat.min()>=0 and mat.max()<len(chunk['slots'])
    return pos,idx,mat

def pack(folder,key):
    scene=json.loads((folder/'scene.json').read_bytes())
    out=ROOT/'game'/'realms'/('ain-'+key+'.bin')
    out.parent.mkdir(exist_ok=True)
    info={'views':scene['cameras'],'chunks':[]}
    parts=[]
    for c in scene['chunks']:
        p,idx,mat=read_mesh(folder/(c['tag']+'.fbx'),c)
        # Split only at paint boundaries and quantize in the local chunk bounds.
        palette=[scene['materials'][s] for s in c['slots']]
        count=len(palette)
        unique,tri=np.unique((idx*count+mat[:,None]).ravel(),return_inverse=True)
        v=p[unique//count][:,[0,2,1]]*[1,1,-1]
        lo=v.min(0)
        span=np.maximum(v.max(0)-lo,.00001)
        colors=np.array([np.sqrt(np.clip(m['base'],0,1)) for m in palette])
        light=np.array([np.clip(max(m['emission'])/3,0,1) for m in palette])
        rgba=np.column_stack((colors,light))[unique%count]
        parts.extend([np.rint((v-lo)/span*65535).astype('<u2').tobytes(),
                      np.rint(rgba*255).astype('u1').tobytes(),
                      tri.astype('<u4' if len(v)>65535 else '<u2').tobytes()])
        info['chunks'].append([len(v),len(tri),lo.tolist(),span.tolist(),c['label']])
    header=json.dumps(info,ensure_ascii=False).encode()
    with gzip.GzipFile(str(out),'wb',compresslevel=6,mtime=0) as f:
        f.write(struct.pack('<I',len(header))+header)
        for part in parts:f.write(part)
    print(key,out.stat().st_size)

if __name__=='__main__':
    for key,name in MAPS.items():pack(Path(sys.argv[1])/name,key)
