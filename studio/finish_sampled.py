"""Sign previously rendered 37-sample picture masters, preserving every camera frame.
Read once. Split into UHD and Full HD immediately after the full-resolution credit.
No upscaling or frame synthesis. 8 and 10-bit encodes are independent."""
from pathlib import Path
import os,sys,json,subprocess as sp,time,hashlib
import signature,rolls,release as r
root=r.ROOT
os.chdir(root)
def read(p):return json.loads(p.read_text(encoding='utf8'))
def key(src,signature_data):
    h=hashlib.sha256()
    h.update(src['recipe'].encode())
    h.update('\n'.join(src['hashes']).encode('ascii'))
    h.update(signature_data['sha256'].encode())
    h.update(Path(__file__).read_bytes())
    return h.hexdigest()
def execute(i,src,dst,small,probe=0,cpu=False):
    signature.ensure()
    assert src.resolve()!=dst.resolve() and src.is_file()
    vf='[0:v]format=yuv420p10le,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,ass=filename=work/SmallDream.ass,split=2[a][b];[a]format=p010le[U];[b]zscale=w=1080:h=1920:filter=lanczos:param_a=3:dither=ordered,format=yuv420p[H]'
    cs=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv']
    end=['-movflags','+faststart','-video_track_timescale','30000']
    inp=['-threads','5'] if cpu else ['-c:v','hevc_cuvid']
    cap=['-frames:v',str(probe)] if probe else []
    # Match the full-master SPS and the HD closed, two-second GOP structure.
    cmd=['ffmpeg','-nostdin','-y','-hide_banner','-v','error','-xerror','-progress',str(dst.with_suffix('.progress')),'-stats_period','6',*inp,'-i',str(src),
        '-filter_complex_threads','5','-filter_complex',vf,
        '-map','[U]','-an',*cap,*cs,'-c:v','hevc_nvenc','-profile:v','main10','-preset','p7','-tune','hq','-rc','vbr','-cq','11','-b:v','0',
        '-maxrate:v','174M','-bufsize','288M','-g','120','-bf','3','-b_ref_mode','middle','-spatial-aq','1','-aq-strength','6','-temporal-aq','1','-tag:v','hvc1',*end,str(dst),
        '-map','[H]','-an',*cap,*cs,'-c:v','libx264','-preset','slow','-crf','14.1','-profile:v','high','-level:v','4.2','-threads','10',
        '-g','120','-bf','3','-refs','4','-x264-params','aq-mode=3:aq-strength=0.78:deblock=-1,-1:rc-lookahead=60:keyint=120:min-keyint=120:scenecut=0:open-gop=0',
        '-maxrate:v','48M','-bufsize','60M','-pix_fmt','yuv420p',*end,str(small)]
    print('Compose',i,src,flush=True)
    sp.run(cmd,check=True)
    for f,w in [(dst,2160),(small,1080)]:r.verify(f,probe or 3600,w,False)
def apply(i,src=None,probe=0):
    assert i in (3,4,5)
    u,h=r.track(i,2160),r.track(i,1080)
    if src is None:src=signature.clean(u)
    assert not r.entry
    info=read(src.with_suffix('.json'))
    assert info['width']==2160 and info['frames']==3600 and info['samples']==37 and info['cq']==12
    assert info['hashes']==rolls.inspect(src,3600,2160)
    stamp=signature.marked_info()
    code=key(info,stamp)
    log=u.with_suffix('.json')
    if not probe and log.exists() and h.is_file() and u.is_file():
        meta=read(log)
        if meta['recipe']==code and meta['credit']==stamp and meta['hashes']==rolls.inspect(u,3600,2160):
            r.verify(h,3600,1080,False)
            print('Previously verified',u,flush=True)
            return
        raise RuntimeError('This output already belongs to a different picture. Select a fresh output directory.')
    f=u.with_suffix('.finishing.mp4' if not probe else '.proof.mp4')
    g=h.with_suffix('.finishing.mp4' if not probe else '.proof.mp4')
    begin=time.monotonic()
    try:execute(i,src,f,g,probe)
    except sp.CalledProcessError:
        execute(i,src,f,g,probe,cpu=True)
    if probe:
        print('Probe approved',probe,time.monotonic()-begin,flush=True)
        return
    report=dict(info,recipe=code,editorialSource=info['recipe'],sourceCQ=12,finish='native37',credit=stamp,cq=11,edition='flight',hashes=rolls.inspect(f,3600,2160))
    assert not set(report['hashes']).intersection(info['hashes'])
    f.replace(u);g.replace(h)
    log.write_text(json.dumps(report,ensure_ascii=False),encoding='utf8')
    forward=r.workDir/'finalchecks'/('video%d.json'%i)
    forward.parent.mkdir(parents=True,exist_ok=True)
    if log.resolve()!=forward.resolve():forward.write_bytes(log.read_bytes())
    print('Verified 3600 frames',u.name,h.name,round(time.monotonic()-begin,1),flush=True)
if __name__=='__main__':
    if '--ssd' in sys.argv:
        import shelter
        os.environ.update(TIDE_PLATES=str(shelter.init()/'制作源文件/cache/entry/studio/renders'),TIDE_SSD='1')
    if '--probe' in sys.argv:apply(3,probe=90)
    else:
        for n in [int(t) for t in sys.argv[1:] if t.isdigit()] or [3,4,5]:
            apply(n)
            if '--hd' in sys.argv:
                r.chapter(n,(1080,),prebuilt=True)
                print('HD released',n,flush=True)
        if '--full' in sys.argv:
            r.film((1080,))
            print('HD released 0',flush=True)
