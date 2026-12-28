"""Diffuse surface integration on the original FPV sets, including their raised
ribs and full-length cave. Share the integrator with the companion flights."""
from pathlib import Path
import os,sys,json,argparse,gc
import relight,surface
root=Path(__file__).resolve().parent
def folder(sc):
    path=root/'work'/f'area{sc}'/'flight'
    path.mkdir(exist_ok=True)
    return path
def world(sc):
    return json.loads((folder(sc).parent/'world.json').read_text(encoding='utf8'))
def bake(scenes,n,threads):
    relight.world=world;relight.directory=folder
    relight.geom=surface.load_geo;relight.MOVES=set()
    relight.test()
    for reverse in (False,True):
        for i in scenes:
            cache=folder(i)/('reverse.json' if reverse else 'returns.json')
            print('Side',int(reverse),i,flush=True)
            if cache.exists():
                cfg=json.loads(cache.read_text(encoding='utf8'))
                if cfg['samples']==n and os.getenv('TIDE_REUSE')=='1':
                    print('Kept',cache,flush=True)
                    continue
            relight.calc(i,n,threads,reverse)
            gc.collect()
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('scenes',nargs='+',type=int,choices=range(1,6))
    parser.add_argument('-n',type=int,default=448)
    parser.add_argument('--workers',type=int,default=2)
    p=parser.parse_args()
    bake(p.scenes,p.n,p.workers)
