"""A zero-shutter print, directly from the companion camera and full environment.
The ocean, bake, rigging, cloud-space and four light fields match the motion shot.
"""
import os,sys,json,math,argparse,numpy as np,functools
from pathlib import Path
import cabinet,cabinet_print,land_render,landfall
from scipy.stats.qmc import Sobol
root=Path(__file__).resolve().parent
os.chdir(root)
def projection(ctx,sc,w,h,n,mode=0):
    t=landfall.timecode(sc)
    live=landfall.view(sc,t);fixed=cabinet.view(sc)
    for a,b in zip(live,fixed):
        assert np.max(np.abs(np.asarray(a)-np.asarray(b)))<.00005
    result=land_render.ClearPlate(ctx,sc,w,h,samples=n,angle=0.,mode=mode)
    assert result.tex.dtype=='f4'
    if n>=8 and not (n & (n-1)):
        z=Sobol(d=2,scramble=True,seed=270327+sc).random_base2(int(math.log2(n)))
        # Exactly centered strata keep the projected edges in their surveyed positions.
        result.coords[:,1:]=(np.floor(z*n)+.5)/n-.5
    result.weights[:]=1./n
    assert np.allclose(result.coords[:,0],0.)
    result.scene.render=functools.partial(result.scene.render,camera=fixed)
    return result
def export(sc,w,n,proof=''):
    if not proof:
        for file in ('radiance.npz','backlight.npz'):
            assert (landfall.directory(sc)/file).is_file()
        if sc in (3,4):assert (root/f'work/area{sc}/sunbounce_entry.npz').is_file()
    with_old=cabinet_print.projection
    try:
        cabinet_print.projection=projection
        cabinet_print.main(sc,w,n,proof,0)
    finally:
        cabinet_print.projection=with_old
    if not proof:
        meta=root/f'work/still{sc}.json'
        record=json.loads(meta.read_text(encoding='utf8'))
        record.update(camera='entry',frame=cabinet.frame(sc),exposure=0,rigid=True)
        meta.write_text(json.dumps(record,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('scene',type=int,choices=range(1,6))
    parser.add_argument('-w','--width',type=int,default=4320)
    parser.add_argument('-n','--samples',type=int,default=128)
    parser.add_argument('--proof',default='')
    args=parser.parse_args()
    export(args.scene,args.width,args.samples,args.proof)
