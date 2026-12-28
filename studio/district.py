"""Catalogue of all house plots in the four towns.

This pass runs the deterministic construction routines into an in-memory sink,
retains individual vertex spans and verifies that a run actually reproduces the
appointed building. It cannot move a single vertex on disk.
"""
from surface import *
import town,lanes,skeleton_set,harbor_set,crowns
def lotdata(sc):
    root=Path('work/area%d'%sc)
    cfg=json.loads((root/'world.json').read_text(encoding='utf8'))
    keys={g['name']:g for g in cfg['groups'] if g['kind']=='town'}
    bylot=[]
    class Memory:
        def __init__(self):
            self.sc=sc
        def save(self,g,kind,**kw):
            if kind!='town':return
            descriptor=keys[g.name]
            v,f=g.finish()
            arrays=np.load(root/(descriptor['key']+'.npz'))
            source=arrays['v']
            if len(v)!=len(source) or not np.array_equal(v[:,:3],source[:,:3]):
                raise ValueError('Different source for %s %s'%(g.name,descriptor['key']))
            assert np.array_equal(f,arrays['f'])
            for item in bylot:
                if item['name']==g.name:
                    item['key']=descriptor['key']
            print(sc,descriptor['key'],g.name,'geometry validated',len(v),flush=True)
    def house(g,p,w,d,z,rot,*a,**kw):
        item=dict(name=g.name,p=list(map(float,p)),w=float(w),d=float(d),h=float(z),a=float(rot),begin=g.n)
        town.house(g,p,w,d,z,rot,*a,**kw)
        item['end']=g.n
        bylot.append(item)
    scene=Memory()
    before=lanes.backdrop
    lanes.house=harbor_set.house=skeleton_set.house=house
    lanes.backdrop=lambda *args,**kwargs:None
    try:
        if sc==1:harbor_set.terrace(scene)
        if sc==2:skeleton_set.villages(scene)
        if sc>=3:
            lanes.mainrow(scene,sc)
            if sc==4:lanes.mainrow(scene,6,-103.3,88.27)
            lanes.outskirts(scene)
    finally:
        lanes.house=harbor_set.house=skeleton_set.house=town.house
        lanes.backdrop=before
    assert all('key' in q for q in bylot)
    print(sc,len(bylot),'plots',flush=True)
    (root/'parcels.json').write_text(json.dumps(bylot,ensure_ascii=False),encoding='utf8')
    return bylot
if __name__=='__main__':
    for i in map(int,sys.argv[1:] or range(1,5)):lotdata(i)
