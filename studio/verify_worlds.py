"""Validate the asset graphs and optional archive manifest. Read-only, stdlib only."""
from pathlib import Path
import os,hashlib,json,sys
here=Path(__file__).resolve().parent
os.chdir(here)
def parse(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))
def digest(name):
    h=hashlib.sha256()
    with Path(name).open('rb') as f:
        for block in iter(lambda:f.read(4*1024**2),b''):h.update(block)
    return h.hexdigest()
def check():
    archive=here.parent/'SHA256.json'
    verified={}
    if archive.is_file():
        manifest=parse(archive)
        for k,sha in manifest.items():
            path=(here/k).resolve()
            path.relative_to(here)
            verified[path]=digest(path)
            if verified[path]!=sha: raise ValueError('Changed or incomplete source file '+k)
        print('Source files checked',len(verified))
    worlds=parse('work/geometry_report.json')
    count=0;faces=0
    for j in range(1,6):
        root=here/'work'/('area%d'%j)
        world=parse(root/'world.json')
        report=worlds[str(j)]
        blender=parse('work/blender%d.json'%j)
        assert report['world']==digest(root/'world.json')
        geom=world['groups']
        assert len(geom)==len(report['sha'])
        for g in geom:
            path=root/(g['key']+'.npz')
            sha=verified.get(path) or digest(path)
            if sha!=report['sha'][g['key']]:raise ValueError('Unexpected geometry '+str(path))
        assert sum(x['triangles'] for x in geom if x['kind']!='surf')==blender['modelTriangles']==report['blend']
        assert len(world['moorings'])==blender['shipCount']
        mainlight=root/'flight'
        sides=[]
        for desc,table,orientation in [('returns','radiance',1),('reverse','backlight',-1)]:
            field=parse(mainlight/(desc+'.json'))
            file=mainlight/(table+'.npz')
            assert field['sha256']==(verified.get(file) or digest(file))
            assert field['orientation']==orientation and field['sc']==j
            assert field['vertices']*field['samples']==field['rays'] and field['samples']>=448
            assert field['vertices']>200000
            assert sum(g['rays'] for g in field['groups'])==field['rays']
            lengths={g['key']:g['count'] for g in geom}
            assert all(lengths[g['key']]==g['span'] for g in field['groups'])
            sides.append({g['key']:g['mesh'] for g in field['groups']})
        assert sides[0]==sides[1]
        if j in (3,4):
            sections=parse(root/'chisel.json')
            assert len(sections)==j-2 and all(q['sha256']==report['sha'][q['carved']] for q in sections)
            assert all(any(g['key']==q['carved'] and g['triangles']==q['triangles'] for g in geom) for q in sections)
            returned=report['diffuse']
            volume=root/'sunbounce.npz'
            assert returned['sha256']==(verified.get(volume) or digest(volume))
            assert returned['points']>1000000 and returned['spacing']==.3125
            assert returned['bounces']==2 and returned['directions']==512
            print(j,returned['points'],'directional light samples',flush=True)
        assert blender['fcurveFramesChecked']==3600 and max(blender['keyDifferences'])<1e-4
        assert len(parse(f'controls/flight{j}.json'))>1
        study=root/'cabinet'
        if study.is_dir():
            inventory=parse(study/'inventory.json')
            assert inventory['design']==parse('controls/cameos.json')[j]
            assert all((study/(item['key']+'.npz')).is_file() for item in inventory['extra'])
            if 'referenceStudy' in blender:
                camera=blender['referenceStudy']
                assert camera['frame']==inventory['frame'] and camera['camera']==inventory['camera']
                assert camera['setTriangles']==sum(x['triangles'] for x in inventory['extra'])
                assert camera['localOffsets']==len(inventory['offsets'])
                assert (study/'tideline.png').is_file()
                stamp=here/f'work/still{j}.json'
                if stamp.exists():
                    still=parse(stamp)
                    assert still['design']==inventory['design'] and still['pixels']==[4320,7680]
                    assert still['depth']==16 and still['samples']>=32
        if 'entry' in blender:
            ramp=root/'landfall'
            motion=blender['entry']
            shot=parse(f'work/landfall{j}.json')
            assert blender['tracks']==0 and not motion['independentSound']
            assert motion['sampleCount']==3600 and motion['matchFrame']==inventory['frame']==shot['motion']['matchFrame']
            assert max(motion['errors'])<.0001 and motion['maxPositionError']<.00015
            assert motion['shore'] in blender['images'] and motion['shore']!=camera['shore']
            assert shot['rate']>=120 and shot['motion']['minSpeed']>0
            assert abs((motion['matchFrame']-1)/60.-shot['motion']['match'])<.000001
            fleet=parse(f'work/entry_navigation{j}.json')
            assert fleet['hulls']==motion['boats']==blender['shipCount']+{1:1,2:6}.get(j,0)
            assert not fleet['pair'] and not fleet['coast']
            extra=parse(ramp/'inventory.json')['props']
            omit=inventory['design'].get('omit',[])
            current=[z for k,z in enumerate(geom,1) if k not in omit]+inventory['extra']+extra
            counts={d['key']:d['count'] for d in current}
            assert len(counts)==len(current)
            assert sum(d['triangles'] for d in current if d['kind']!='surf')==motion['meshTriangles']
            assert all((ramp/(g['key']+'.npz')).is_file() for g in extra)
            assert (ramp/'echo.npz').stat().st_size>40000
            assert (ramp/'tideline.png').is_file()
            assert len(parse(f'controls/approach{j}.json'))>3
            if j in (3,4):
                assert (root/'sunbounce_entry.npz').is_file()
                assert (ramp/'lighting.json').is_file()
            rays=0
            for settings,vol in [('returns','radiance'),('reverse','backlight')]:
                light=parse(ramp/(settings+'.json'))
                data=ramp/(vol+'.npz')
                assert light['sha256']==(verified.get(data) or digest(data))
                assert light['samples']>=256 and light['sc']==j
                assert light['vertices']>200000 and light['vertices']*light['samples']==light['rays']
                assert all(d['span']==counts[d['key']] for d in light['groups'])
                assert sum(d['rays'] for d in light['groups'])==light['rays']
                rays+=light['rays']
            print('Alternate',j,motion['matchFrame'],motion['meshTriangles'],'triangles',rays,'secondary rays',flush=True)
        count+=len(geom);faces+=report['blend']
        print('Verified',blender['name'],len(geom),'batches',blender['modelTriangles'],'triangles',blender['shipCount'],'boats',flush=True)
    print('Verified',count,'batches',faces,'mesh triangles, excluding the sea, spray and independent animated characters.')
if __name__=='__main__':check()
