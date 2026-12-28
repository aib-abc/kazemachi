"""Materialise the renderer for shots 03–05 into a separate working directory.
Shares the approved meshes and camera curves with the main studio. The older
shutter and shader set are isolated from the matching flights and shots 01–02."""
from pathlib import Path
import hashlib,json,os,sys,shutil,subprocess as sp
here=Path(__file__).resolve().parent
source=here/'native37'
work=here/'work/render37'
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as s:
        for chunk in iter(lambda:s.read(2**20),b''):h.update(chunk)
    return h.hexdigest()
def get(p):return json.loads(p.read_text(encoding='utf8'))
def recipe(scene):
    # Recompute the signed-off picture recipe using the original rolls.py order.
    names=[f for f in source.iterdir() if f.suffix in ('.glsl','.frag','.vert')]
    root=here/f'work/area{scene}'
    h=hashlib.sha256()
    for f in sorted(names)+[source/'film.py',source/'render.py',here/'trajectory.py',here/f'controls/flight{scene}.json',root/'world.json']:
        h.update(f.read_bytes())
    if scene in (3,4):
        with (root/'sunbounce.npz').open('rb') as f:
            for data in iter(lambda:f.read(2**22),b''):h.update(data)
    h.update(str((37,2160,149.,12,1.,360)).encode('utf8'))
    return h.hexdigest()
def materials():
    result={p.name:p for p in here.glob('*.py') if p.name not in {'camera_take37.py'}}
    for f in source.iterdir():
        if f.suffix in ('.py','.glsl','.vert','.frag'):result[f.name]=f
    for f in (here/'controls').glob('*.json'):result[f.relative_to(here).as_posix()]=f
    for item in get(source/'assets.json'):
        p=here/item
        p.resolve().relative_to(here)
        result[item]=p
    return result
def verify():
    for item,d in get(source/'assets.json').items():
        p=(here/item).resolve();p.relative_to(here)
        assert digest(p)==d,(p,'asset changed')
    for i in (3,4,5):
        meta=get(here/f'work/finalchecks/video{i}.json')
        assert recipe(i)==meta.get('editorialSource',meta['recipe']),i
        print('Approved 37-sample capture',i,recipe(i),flush=True)
def put(src,dst):
    if dst.exists():
        if digest(dst)==digest(src):return
        raise FileExistsError('Keep local edits or choose a new working copy: '+str(dst))
    dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,dst)
    assert digest(src)==digest(dst)
def stage():
    for name,p in materials().items():put(p,work/name)
    for sub in ('renders','check'):(work/sub).mkdir(parents=True,exist_ok=True)
    print('Capture directory',work,flush=True)
def pickup():
    for n in (3,4,5):
        src=work/'renders'/f'plate{n}.mp4'
        ref=get(src.with_suffix('.json'))
        assert ref['frames']==3600 and ref['samples']==37 and ref['width']==2160
        for f in (src,src.with_suffix('.json')):put(f,here/'renders/clean'/f.name)
if __name__=='__main__':
    os.chdir(here)
    if '--check' in sys.argv or len(sys.argv)==1:verify()
    if '--stage' in sys.argv:stage()
    if '--pickup' in sys.argv:pickup()
