"""Render a continuous 60 second shot. Restartable 6 second picture rolls.
No transcoding, speed changes, inter-frame synthesis or missing end samples.
A successful join must preserve every packet hash, presentation time and frame."""
from pathlib import Path
import sys,os,json,subprocess as sp,time,hashlib,argparse,datetime
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
output=ROOT/'renders'
output.mkdir(exist_ok=True)
def fingerprint(scene,a):
    h=hashlib.sha256()
    directory=Path('work/area%d'%scene)
    names=[x for x in ROOT.iterdir() if x.suffix in ('.glsl','.vert','.frag')]
    for f in sorted(names)+[Path('film.py'),Path('render.py'),Path('trajectory.py'),Path('controls/flight%d.json'%scene),directory/'world.json']:
        h.update(f.read_bytes())
    bounce=directory/('sunbounce%s.npz'%os.environ.get('TIDE_BOUNCE',''))
    if scene in (3,4) and bounce.is_file():
        with bounce.open('rb') as inp:
            for chunk in iter(lambda:inp.read(4*1024**2),b''):h.update(chunk)
    h.update(str((a.samples,a.width,a.angle,a.cq,a.step,a.roll)).encode('utf8'))
    return h.hexdigest()
def inspect(source,frames,width):
    keys='stream=width,height,time_base,codec_tag_string,pix_fmt,start_time,duration,avg_frame_rate,r_frame_rate,nb_frames:packet=pts,duration,data_hash'
    ob=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_data_hash','sha256','-show_entries',keys,'-of','json',str(source)]))
    s=ob['streams'][0]
    assert s['codec_tag_string']=='hvc1' and s['pix_fmt']=='yuv420p10le',s
    assert s['width']==width and s['height']==round(16.*width/9.),s
    assert int(s['nb_frames'])==frames and abs(float(s['duration'])-frames/60.)<.0001,s
    assert s['avg_frame_rate']==s['r_frame_rate']=='60/1' and float(s['start_time'])==0 and s['time_base']=='1/30000',s
    p=sorted(ob['packets'],key=lambda v:v['pts'])
    assert len(p)==frames and all(frame['pts']==k*500 and frame['duration']==500 for k,frame in enumerate(p))
    assert all(x['data_hash'].startswith('SHA256:') for x in p)
    return [x['data_hash'] for x in p]
def render(i,a):
    label=a.tag+str(i)
    stamp=fingerprint(i,a)
    trunk=label+'_'+stamp[:10]+'_'
    target=output/(label+'.mp4')
    tmp=output/(label+'.joining.mp4')
    proof=output/(label+'.json')
    length=a.length
    n=a.roll
    assert length%n==0 and n%60==0
    if proof.exists() and target.exists():
        record=json.loads(proof.read_text(encoding='utf8'))
        if record['recipe']==stamp and record['frames']==length and record['hashes']==inspect(target,length,a.width):
            print('Verified existing',target,flush=True)
            return
    hashes=[];pieces=[]
    app=Path(a.runner) if a.runner else Path(sys.executable)
    assert app.exists(),app
    t0=time.monotonic();generated=0
    for start in range(0,length,n):
        tag=trunk+('%04d_'%start)
        piece=output/(tag+str(i)+'.mp4')
        pieces.append(piece)
        for trial in range(3):
            if piece.is_file():
                try:
                    hashes+=inspect(piece,n,a.width)
                    print('Reusing verified',piece.name,flush=True)
                    break
                except Exception as err:
                    print('Retrying unverified roll',err,flush=True)
            print('START',label,start,start+n,datetime.datetime.now().isoformat(),flush=True)
            cmd=[str(app.resolve()),'-u','film.py',str(i),'--start',str(start*a.step),'--count',str(n),'--step',str(a.step),'--tag',tag,'--fps','60','--angle',str(a.angle),'--width',str(a.width),'-s',str(a.samples),'--cq',str(a.cq),'--cool',str(a.cool)]
            code=sp.call(cmd)
            if code:
                print('Encoder return',code,'roll',start,'try',trial+1,flush=True)
                if trial==2:raise RuntimeError('Roll did not complete in three passes.')
                time.sleep(6.7)
                continue
            hashes+=inspect(piece,n,a.width)
            generated+=n
            break
        seconds=time.monotonic()-t0
        print('Verified roll',label,'completed %d/%d'%(start+n,length),'elapsed %.1fs'%seconds,'ETA %.1fs'%((length-start-n)*seconds/generated) if generated else '',flush=True)
    assert len(hashes)==length
    listing=output/(label+'_rolls.txt')
    listing.write_text('ffconcat version 1.0\n'+''.join('file %s\nduration %.6f\n'%(p.name,n/60.) for p in pieces),encoding='utf8')
    sp.run(['ffmpeg','-hide_banner','-v','error','-nostdin','-xerror','-y','-f','concat','-auto_convert','0','-safe','0','-i',str(listing),'-map','0:v:0','-c:v','copy','-tag:v','hvc1','-movflags','+faststart','-video_track_timescale','30000',str(tmp)],check=True)
    joined=inspect(tmp,length,a.width)
    assert hashes==joined,('Join modified packet data',[(k,v,joined[k]) for k,v in enumerate(hashes) if v!=joined[k]][:2])
    tmp.replace(target)
    proof.write_text(json.dumps(dict(recipe=stamp,frames=length,width=a.width,samples=a.samples,cq=a.cq,angle=a.angle,hashes=joined)),encoding='utf8')
    print('Verified joined',target,len(joined),'identical SHA-256 packet hashes, consecutive 1/60 second timestamps',target.stat().st_size,flush=True)
    if not a.keep:
        for p in pieces:
            assert p.parent==output and p.name.startswith(trunk) and p.suffix=='.mp4' and p!=target
            p.unlink()
        listing.unlink()
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('scene',nargs='+',type=int,choices=range(1,6))
    parser.add_argument('--runner',default='')
    parser.add_argument('--width',type=int,default=2160)
    parser.add_argument('--angle',type=float,default=149.)
    parser.add_argument('--step',type=float,default=1.)
    parser.add_argument('--samples','-s',type=int,default=37)
    parser.add_argument('--roll',type=int,default=360)
    parser.add_argument('--length',type=int,default=3600)
    parser.add_argument('--cq',type=int,default=12)
    parser.add_argument('--cool',type=int,default=77)
    parser.add_argument('--tag',default='plate')
    parser.add_argument('--keep',action='store_true')
    a=parser.parse_args()
    assert a.tag.isalnum()
    for number in a.scene:render(number,a)
