"""Cutless one-minute shots, chaptered 5-minute film, stereo masters and verification.
Every deliverable is built to a temporary file and promoted only after verification."""
from pathlib import Path
import json,sys,subprocess as sp,os,shutil,time,argparse,wave,contextlib
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
from edition import home,entry,edition,renderDir,workDir,bookPath
book=json.loads(bookPath.read_text(encoding='utf8'))
album='潮汐之上_'+edition
main=home/'01_全片'
parts=home/'02_独立飞行'
mixdir=home/'04_声音'
extras=home/'05_放映资料'
models=ROOT.parent/'03_模型与相机'
for p in [main,parts,parts/'4K',mixdir,mixdir/'分轨',extras,Path('renders'),Path('check')]:p.mkdir(exist_ok=True)
def pathvid(i,w):
    tail='4K60' if w==2160 else '1080p60'
    if i==0: return main/(album+'_'+tail+'.mp4')
    return (parts/'4K' if w==2160 else parts)/('%02d_%s_%s.mp4'%(i,book[i]['name'],tail))
def phone_audio(i):
    return renderDir/f'phones{i}.flac' if i else mixdir/(album+'_耳机空间声.flac')
def phone_video(i):
    if i==0:return main/(('潮汐之上' if entry else album)+'_耳机空间声_1080p60.mp4')
    return parts/'耳机版'/('%02d_%s_耳机空间声_1080p60.mp4'%(i,book[i]['name']))
def track(i,w):
    return Path(os.getenv('TIDE_PLATES',renderDir))/((('inlet' if entry else 'plate') if w==2160 else ('inletHD' if entry else 'hd'))+str(i)+'.mp4')
def meta(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_type,codec_name,codec_tag_string,nb_frames,width,height,sample_rate,channels,channel_layout,pix_fmt,duration,start_time,r_frame_rate,avg_frame_rate,color_range,color_space,color_transfer,color_primaries,time_base,bit_rate:stream_disposition=default:stream_tags=handler_name:chapter=start_time,end_time:chapter_tags=title','-of','json',str(p)]))
def verify(p,n,w,audio=True,chapters=False):
    m=meta(p)
    v=next(q for q in m['streams'] if q['codec_type']=='video')
    assert int(v['nb_frames'])==n and v['width']==w and v['height']==round(16*w/9) and abs(float(v['duration'])-n/60.)<.0006,m
    assert float(v['start_time'])==0 and v['avg_frame_rate']==v['r_frame_rate']=='60/1',m
    assert v['color_space']=='bt709' and v['color_range']=='tv',m
    if audio or w==1080:assert v['color_transfer']==v['color_primaries']=='bt709',m
    assert v['pix_fmt']==('yuv420p10le' if w==2160 else 'yuv420p') and v['codec_tag_string']==('hvc1' if w==2160 else 'avc1'),m
    if audio:
        a=next(q for q in m['streams'] if q['codec_type']=='audio')
        assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2 and abs(float(a['duration'])-n/60.)<.0006,m
        assert float(a['start_time'])==0,m
    if chapters:
        assert len(m['chapters'])==5 and all(float(x['start_time'])==i*60 and float(x['end_time'])==(i+1)*60 for i,x in enumerate(m['chapters'])),m
    return m
def run(argv):
    sp.run(list(map(str,['ffmpeg','-nostdin','-hide_banner','-v','error','-y','-xerror',*argv])),check=True)
def export(p,argv,n,w,audio=True,chapters=False):
    internal=os.getenv('TIDE_SSD','0')=='1'
    if internal:
        from shelter import clone,stage,init
        dest=stage(p) if p.parent!=ROOT/'renders' and 'renders' not in p.parts else init()/'制作源文件'/'cache'/p.name
        dest.parent.mkdir(parents=True,exist_ok=True)
    else: dest=p
    dest.parent.mkdir(exist_ok=True,parents=True)
    tmp=dest.with_name(dest.stem+'.writing'+dest.suffix)
    start=time.monotonic()
    run([*argv,'-movflags','+faststart+write_colr','-video_track_timescale','30000',tmp])
    verify(tmp,n,w,audio,chapters)
    tmp.replace(dest)
    if internal:
        clone(dest,p)
        verify(p,n,w,audio,chapters)
        if 'renders' in p.parts:dest.unlink()
    print('OK',p.name,round(p.stat().st_size/1.e6,2),'MB in',round(time.monotonic()-start,1),'seconds',flush=True)
def fresh(path,*sources):
    return path.is_file() and all(path.stat().st_mtime>=s.stat().st_mtime for s in sources)
def hd(i,source,target):
    if fresh(target,source):verify(target,3600,1080,False);return
    # Time-stable ordered dither at video-range Rec.709. No change of cadence.
    print('HD',source,flush=True)
    vf='setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709,zscale=w=1080:h=1920:filter=lanczos:param_a=3:dither=ordered,format=yuv420p'
    export(target,['-threads','3','-filter_threads','3','-i',source,'-an','-vf',vf,
      '-c:v','libx264','-preset','slow','-crf','14.1','-profile:v','high','-level:v','4.2','-threads','5',
      '-g','120','-bf','3','-refs','4','-x264-params','aq-mode=3:aq-strength=0.78:deblock=-1,-1:rc-lookahead=60:keyint=120:min-keyint=120:scenecut=0:open-gop=0',
      '-maxrate:v','48M','-bufsize','60M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv'],3600,1080,False)
def muxargv(w,name):
    header=['-bsf:v','hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv'] if w==2160 else []
    return [*header,'-map','0:v:0','-map','1:a:0','-c:v','copy','-tag:v','avc1' if w==1080 else 'hvc1','-c:a','aac','-b:a','320k','-ac','2','-ar','48000','-metadata','title='+name,'-metadata','album=潮汐之上 · '+edition,'-metadata:s:a:0','language=und','-metadata:s:a:0','handler_name=Stereo · 48 kHz']
def theatreargs():
    # A second switchable track on the long UHD release only.
    return ['-map','3:a:0','-c:a:1','aac','-b:a:1','512k','-ac:a:1','6','-ar:a:1','48000',
        '-disposition:a:0','default','-disposition:a:1','0','-metadata:s:a:1','language=und',
        '-metadata:s:a:1','handler_name=Surround 5.1 · 48 kHz','-metadata:s:a:1','title=Surround 5.1']
def earargs(ordinal=1,source=2):
    tag=':a:'+str(ordinal)
    return ['-map',str(source)+':a:0','-c'+tag,'aac','-b'+tag,'320k','-ac'+tag,'2','-ar'+tag,'48000',
        '-disposition'+tag,'0','-metadata:s'+tag,'language=und','-metadata:s'+tag,'handler_name=Headphones · Binaural',
        '-metadata:s'+tag,'title=Headphones · Binaural']
def phone_mux(label):
    base=muxargv(1080,label+' · 耳机空间声')
    base[base.index('handler_name=Stereo · 48 kHz')]='handler_name=Headphones · Binaural'
    return base
def verifytheatre(p,n,headphone=False):
    stream=[q for q in meta(p)['streams'] if q['codec_type']=='audio']
    expected=[2]+([6] if n==18000 else [])+([2] if headphone else [])
    assert [q['channels'] for q in stream]==expected,stream
    assert [q['disposition']['default'] for q in stream]==[1]+[0]*(len(expected)-1),stream
    if n==18000:assert stream[1]['channel_layout']=='5.1'
    if headphone:assert stream[-1]['tags']['handler_name']=='Headphones · Binaural'
    assert all(float(q['start_time'])==0 and q['sample_rate']=='48000' and q['codec_name']=='aac' and abs(float(q['duration'])-n/60.)<.0006 for q in stream),stream
    return stream
def chapter(i,widths=(2160,1080),prebuilt=False):
    src=track(i,2160)
    verify(src,3600,2160,False)
    wav=renderDir/('mix%d.wav'%i)
    ears=phone_audio(i)
    for w in widths:
        which=track(i,w)
        if w==1080:
            if prebuilt:verify(which,3600,1080,False)
            else:hd(i,src,which)
        dst=pathvid(i,w)
        multi=w==2160 and ears.is_file()
        inputs=['-i',ears] if multi else []
        opts=['-disposition:a:0','default',*earargs()] if multi else []
        if not fresh(dst,which,wav,*([ears] if multi else [])):
            export(dst,['-i',which,'-i',wav,*inputs,*muxargv(w,book[i]['name']),*opts],3600,w)
        else:verify(dst,3600,w)
        if multi:verifytheatre(dst,3600,True)
        if w==1080 and ears.is_file():
            alt=phone_video(i)
            if not fresh(alt,which,ears):
                export(alt,['-i',which,'-i',ears,*phone_mux(book[i]['name'])],3600,w)
            else:verify(alt,3600,w)
def film(widths=(1080,2160)):
    chap=workDir/'flights.txt'
    lines=[';FFMETADATA1','title='+album]
    for i in range(1,6):
        lines.extend(['[CHAPTER]','TIMEBASE=1/1000','START='+str((i-1)*60000),'END='+str(i*60000),'title=%02d   %s'%(i,book[i]['name'])])
    chap.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    for w in widths:
        clips=[track(i,w) for i in range(1,6)]
        for f in clips:verify(f,3600,w,False)
        manifest=clips[0].parent/('join_'+str(w)+'.txt')
        manifest.write_text('ffconcat version 1.0\n'+''.join('file '+f.name+'\nduration 60.000\n' for f in clips),encoding='utf-8')
        dst=pathvid(0,w)
        surround=mixdir/(album+'_5.1.flac')
        optional=w==2160 and surround.is_file()
        inputs=['-i',surround] if optional else []
        opts=theatreargs() if optional else []
        binaural=phone_audio(0)
        extra=optional and binaural.is_file()
        if extra:
            inputs.extend(['-i',binaural])
            opts.extend(earargs(2,4))
        export(dst,['-f','concat','-safe','0','-i',manifest,'-i',mixdir/(album+'_混音.wav'),'-f','ffmetadata','-i',chap,*inputs,
            '-map_chapters','2',*muxargv(w,'潮汐之上 · '+edition),*opts],18000,w,True,True)
        if optional:verifytheatre(dst,18000,extra)
        if w==1080 and binaural.is_file():
            export(phone_video(0),['-f','concat','-safe','0','-i',manifest,'-i',binaural,'-f','ffmetadata','-i',chap,
                '-map_chapters','2',*phone_mux('潮汐之上' if entry else '潮汐之上 · '+edition)],18000,w,True,True)

def sound():
    import numpy as np
    from scipy.io import wavfile as sf
    labels=['score','air','cast']
    names=['01_配乐','02_海风与环境','03_动作与回声']
    paths=[mixdir/'分轨'/(n+'.wav') for n in names]+[mixdir/(album+'_混音.wav')]
    tmp=[p.with_name(p.stem+'.writing'+p.suffix) for p in paths]
    rng=np.random.default_rng(82751)
    with contextlib.ExitStack() as stack:
        wf=[stack.enter_context(wave.open(str(f),'wb')) for f in tmp]
        for w in wf:
            w.setnchannels(2);w.setsampwidth(3);w.setframerate(48000)
        for i in range(1,6):
            x=[sf.read(workDir/('fl%d_%s.wav'%(i,n)),mmap=True)[1] for n in labels]
            ref=sf.read(renderDir/('mix%d.wav'%i),mmap=True)[1]
            assert len(ref)==60*48000 and all(len(a)==len(ref) for a in x)
            for k in range(0,len(ref),48000):
                sl=slice(k,k+48000)
                z=[np.rint(8388608.*q[sl].astype('f8')+rng.random(q[sl].shape)-rng.random(q[sl].shape)).astype('<i4') for q in x]
                z.append(sum(z))
                assert np.max(np.abs(z[-1]-8388608.*ref[sl]))<5.61
                for w,u in zip(wf,z):
                    assert int(np.max(np.abs(u)))<8388608
                    w.writeframesraw(u.view('u1').reshape(-1,4)[:,:3].tobytes())
            print('Printed',i,flush=True)
    for a,b in zip(tmp,paths):
        with wave.open(str(a),'rb') as w:
            assert w.getnframes()==14400000 and w.getsampwidth()==3 and w.getframerate()==48000
        a.replace(b)
    with contextlib.ExitStack() as stack:
        inp=[stack.enter_context(wave.open(str(f),'rb')) for f in paths]
        for k in range(300):
            vals=[]
            for w in inp:
                raw=np.frombuffer(w.readframes(48000),dtype='u1').reshape(-1,3)
                u=np.zeros((96000,4),'u1')
                u[:,1:]=raw
                vals.append(u.view('<i4').astype('i8')>>8)
            assert np.array_equal(sum(vals[:3]),vals[3])
    print('Checks passed, 14,400,000 stereo samples · 24 bits · 0 LSB stem null',flush=True)
    run(['-i',paths[-1],'-ac','2','-ar','48000','-c:a','libmp3lame','-b:a','320k','-id3v2_version','3','-metadata','title=潮汐之上 · '+edition,'-metadata','album=电影混音',mixdir/(album+'_混音.mp3')])
if __name__=='__main__':
    for item in sys.argv[1:]:
        if item=='sound':sound()
        elif item=='film':film()
        elif item=='all':
            sound()
            for i in range(1,6):chapter(i)
            film()
        elif item.startswith('4k'):chapter(int(item[2:]),[2160])
        elif item.startswith('hd'):chapter(int(item[2:]),[1080])
        else:chapter(int(item))

