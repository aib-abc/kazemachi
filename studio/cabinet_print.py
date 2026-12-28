"""The five independent companion views. Every frame is rendered from the linked
study geometry, in 3D, through the same BRDF, reflected water and atmosphere as
the motion picture. Zero shutter time, high precision spatial antialiasing.
For an 8 GB GPU, give each view its own process, e.g. python cabinet_print.py 3.
"""
from pathlib import Path
import argparse,json,sys,os,time,functools,math,subprocess as sp,hashlib
from contextlib import contextmanager
import numpy as np
import cabinet
import render
import film
BASE=cabinet.BASE

@contextmanager
def study(sc):
    config=f'work/area{sc}/world.json'
    rawread,rawload=render.read,render.load_geo
    cfg,offsets=cabinet.shifted(sc,json.loads(rawread(config)))
    inv=json.loads(cabinet.config(sc).read_text(encoding='utf8'))
    assert offsets==inv['offsets'] and inv['design']==cabinet.get(sc)
    # The alternative composition has its own shifted geometry and a different sun.
    cfg['studyLight']=True
    altered=json.dumps(cfg)
    # Reproject the entire painted hemisphere around the observer. A continuous
    # polar map shifts the thunderhead to its measured bearing above the town.
    d=inv['design']
    _,center,spread,pitch=d['clouds']
    src=rawread('light.glsl')
    lo=src.index('    float u=.573')
    hi=src.index('    return vec2(u,v);',lo)
    sky=src[:lo]+f"""    float delta=bearing-({math.radians(d['pose'][3]):.12f});
    float u={.5+(center-.5)/.837:.9f}+.318309886*atan({spread:.8f}*sin(delta),cos(delta));
    float v={d.get("cloudToe",.933):.8f}-elev*{pitch:.8f};
"""+src[hi:]
    if 'cloudHaze' in d:
        sky=sky.replace('-.033,.093,d.z', '%.8f,%.8f,d.z'%tuple(d['cloudHaze']))
    try:
        import sunprint,mineral
        render.read=lambda f:altered if f==config else sunprint.develop(f,sky if f=='light.glsl' else rawread(f),cfg)
        render.load_geo=lambda k,d:mineral.with_light(k,d,cabinet.load_geom(k,d,rawload))
        yield cfg
    finally:
        render.read,render.load_geo=rawread,rawload

def projection(ctx,sc,w,h,n,mode=0):
    with study(sc) as config:
        shutter=film.Shutter(ctx,sc,w,h,samples=n,angle=0.,mode=mode)
    if 'flight' in cabinet.get(sc):
        # Same articulated animation as in the film, seen on a different bank.
        show=shutter.scene.cast.show
        pose=cabinet.crossing(sc)
        def expose(tag,mesh,position=None,rotation=None):
            if tag=='Wyvern':position,rotation=pose
            return show(tag,mesh,position,rotation)
        shutter.scene.cast.show=expose
    chosen=cabinet.get(sc)['clouds'][0]
    if chosen!=['','vault','nimbus','spire','nimbus','spire'][sc]:
        old=shutter.scene.textures['skyMap']
        shutter.scene.textures['skyMap']=render.texmap(ctx,'tex/'+chosen+'.png')
        old.release()
    if n>=8:
        # Linear-light accumulation in full floating point. Isolate the
        # temporary atlas from the render engine's 16-bit buffers.
        shutter.plate.release()
        shutter.tex.release()
        shutter.tex=render.clamp(ctx.texture((w,h),4,dtype='f4'))
        shutter.plate=ctx.framebuffer([shutter.tex])
    if n>=16 and (n&(n-1))==0:
        from scipy.stats.qmc import Sobol
        strata=Sobol(d=2,scramble=True,seed=1276).random_base2(int(math.log2(n)))
        # Keep the low discrepancy pairings but center in each 1-D cell.
        shutter.coords[:,1:]=(np.floor(strata*n)+.5)/n-.5
    shutter.weights[:]=1./n
    shutter.scene.render=functools.partial(shutter.scene.render,camera=cabinet.view(sc))
    return shutter
def png(data,dest,width,height,thumb=None):
    dest.parent.mkdir(exist_ok=True,parents=True)
    tmp=dest.with_suffix('.writing.png')
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-y','-f','rawvideo','-pixel_format','rgb48le','-video_size',f'{width}x{height}','-i','pipe:0','-filter_threads','2','-vf','format=rgb48be','-frames:v','1','-threads','2','-compression_level','5',str(tmp)]
    sp.run(cmd,input=data,check=True)
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,pix_fmt,codec_name','-of','json',str(tmp)]))['streams'][0]
    assert (meta['codec_name'],meta['width'],meta['height'],meta['pix_fmt'])==('png',width,height,'rgb48be')
    dec=sp.Popen(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(tmp),'-filter_threads','2','-vf','format=rgb48le','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
    check=hashlib.sha256()
    for b in iter(lambda:dec.stdout.read(2**20),b''):check.update(b)
    assert not dec.wait() and check.digest()==hashlib.sha256(data).digest()
    tmp.replace(dest)
    if thumb:
        small=thumb.with_suffix('.writing.jpg')
        sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-i',str(dest),'-filter_threads','3','-vf','scale=864:1536:in_range=full:out_range=full:out_color_matrix=bt601:flags=lanczos+accurate_rnd+full_chroma_int,format=yuvj444p','-frames:v','1','-q:v','1','-threads','2',str(small)],check=True)
        small.replace(thumb)
    print('Verified',dest,dest.stat().st_size,'bytes',meta,check.hexdigest(),flush=True)
    return check.hexdigest()
def main(sc,w,n,proof='',mode=0):
    assert w%9==0
    h=(w//9)*16
    assert proof or (w==4320 and n>=32 and mode==0)
    ctx=render.make_context()
    start=time.monotonic()
    task=projection(ctx,sc,w,h,n,mode)
    t=(cabinet.frame(sc)-1)/60.
    data=task.render(t)
    assert ctx.error=='GL_NO_ERROR' and len(data)==w*h*6
    frame=np.frombuffer(data,np.uint16).reshape(h,w,3)
    assert frame[::8,::8].std()>2500.
    print('Spatial samples',n,'aperture time',t,'elapsed',round(time.monotonic()-start,2),flush=True)
    ctx.release()
    if proof:
        png(data,BASE/f'check/camera{sc}{proof}.png',w,h)
    else:
        dest=cabinet.photo_file(sc)
        digest=png(data,dest,w,h,cabinet.photo_file(sc,True))
        audit={'scene':sc,'title':cabinet.get(sc)['title'],'pixels':[w,h],'depth':16,'samples':n,'digestRGB48LE':digest,'design':cabinet.get(sc)}
        (BASE/f'work/still{sc}.json').write_text(json.dumps(audit,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':
    os.chdir(BASE)
    p=argparse.ArgumentParser()
    p.add_argument('scene',type=int)
    p.add_argument('-w',type=int,default=4320)
    p.add_argument('-n',type=int,default=64)
    p.add_argument('--proof',default='')
    p.add_argument('--mode',type=int,default=0)
    a=p.parse_args()
    main(a.scene,a.w,a.n,a.proof,a.mode)
