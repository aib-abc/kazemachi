"""Render a continuous 60 second shot. Restartable 6 second picture rolls.
No transcoding, speed changes, inter-frame synthesis or missing end samples.
A successful join must preserve every packet hash, presentation time and frame."""
from pathlib import Path
import sys,os,json,subprocess as sp,time,hashlib,argparse,datetime
import signature
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
output=ROOT/'renders'
output.mkdir(exist_ok=True)
def fingerprint(scene,a):
    h=hashlib.sha256()
    directory=Path('work/area%d'%scene)
    names=[x for x in ROOT.iterdir() if x.suffix in ('.glsl','.vert','.frag')]
    if signature.kind():
        names.extend(Path(f) for f in ('optics.py','longlight.py','mineral.py','entry_optics.py','sunprint.py','signature.py'))
        if not a.landfall:
            names.extend([Path('coastal_frame.py'),directory/'tideline.png'])
            for f in ('radiance.npz','backlight.npz','returns.json','reverse.json'):
                assert (directory/'flight'/f).is_file()
                names.append(directory/'flight'/f)
            names.extend(Path('tex').glob('*.png'))
            for d in json.loads((directory/'world.json').read_text(encoding='utf8'))['groups']:
                mesh=directory/(d['key']+'.npz')
                h.update(mesh.name.encode('utf8'))
                with mesh.open('rb') as stream:
                    for q in iter(lambda:stream.read(2**21),b''):h.update(q)
    if a.landfall:
        names.extend([ROOT/item for item in ('landfall.py','entry_birds.py','land_render.py','entry_optics.py','longlight.py','sunprint.py','mineral.py','cabinet.py','cabinet_print.py','ships.py','fliers.py','lighting.py','beasts.py','cabinet_set.py','controls/wyrm.json','controls/approach%d.json'%scene)])
        names.extend(directory/sub/'inventory.json' for sub in ('landfall','cabinet'))
        names.extend(Path('tex').glob('*.png'))
        names.append(Path('controls/cameos.json'))
        if a.width>=2160:assert all((directory/'landfall'/name).is_file() for name in ['radiance.npz','backlight.npz','returns.json','reverse.json']),scene
        for file in ('surface','breeze','campana','anatomy','wake','weather','residents','gardens','airlife','lighting','landings','district'):
            if Path(file+'.py').exists():names.append(Path(file+'.py'))
        groups=json.loads((directory/'world.json').read_text(encoding='utf8'))['groups']
        for info in groups:
            mesh=directory/(info['key']+'.npz')
            h.update(mesh.name.encode('utf8'))
            with mesh.open('rb') as stream:
                for q in iter(lambda:stream.read(2**21),b''):h.update(q)
        for sub in ('landfall','cabinet'):
            for mesh in sorted((directory/sub).glob('*.npz')):
                h.update(mesh.name.encode('utf8'))
                with mesh.open('rb') as stream:
                    for q in iter(lambda:stream.read(2**21),b''):h.update(q)
    for f in sorted(names)+[Path('film.py'),Path('render.py'),Path('trajectory.py'),Path('controls/flight%d.json'%scene),directory/'world.json']:
        h.update(f.read_bytes())
    bounce=directory/('sunbounce%s.npz'%('_entry' if a.landfall else os.environ.get('TIDE_BOUNCE','')))
    if a.landfall and scene in (3,4) and a.width>=2160:assert bounce.is_file(),bounce
    if scene in (3,4) and bounce.is_file():
        with bounce.open('rb') as inp:
            for chunk in iter(lambda:inp.read(4*1024**2),b''):h.update(chunk)
    h.update(str((a.samples,a.width,a.angle,a.cq,a.step,a.roll)).encode('utf8'))
    if signature.kind():
        h.update(Path('signature.py').read_bytes())
        h.update(signature.ensure().encode('ascii'))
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
def assemble(target,pieces,n,hashes,width):
    listing=target.with_name(target.stem+'_rolls.txt')
    tmp=target.with_suffix('.joining.mp4')
    assert all(p.parent==target.parent for p in pieces)
    listing.write_text('ffconcat version 1.0\n'+''.join('file %s\nduration %.6f\n'%(p.name,n/60.) for p in pieces),encoding='utf8')
    sp.run(['ffmpeg','-hide_banner','-v','error','-nostdin','-xerror','-y','-f','concat','-auto_convert','0','-safe','0','-i',str(listing),'-map','0:v:0','-c:v','copy','-tag:v','hvc1','-movflags','+faststart','-video_track_timescale','30000',str(tmp)],check=True)
    result=inspect(tmp,len(hashes),width)
    assert result==hashes,'Joining changed video packets'
    return tmp,listing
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
            if signature.kind():
                companion=signature.clean(target)
                assert record['credit']==signature.marked_info()
                assert json.loads(companion.with_suffix('.json').read_text(encoding='utf8'))['hashes']==inspect(companion,length,a.width)
            print('Verified existing',target,flush=True)
            return
    hashes=[];pieces=[];twins=[]
    def validate(piece):
        data=inspect(piece,n,a.width)
        if signature.kind():
            other=inspect(signature.clean(piece),n,a.width)
            assert all(h!=z for h,z in zip(data,other))
            twins.extend(other)
        hashes.extend(data)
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
                    validate(piece)
                    print('Reusing verified',piece.name,flush=True)
                    break
                except Exception as err:
                    print('Retrying unverified roll',err,flush=True)
            print('START',label,start,start+n,datetime.datetime.now().isoformat(),flush=True)
            cmd=[str(app.resolve()),'-u',('land_render.py' if a.landfall else 'film.py'),str(i),'--start',str(start*a.step),'--count',str(n),'--step',str(a.step),'--tag',tag,'--fps','60','--angle',str(a.angle),'--width',str(a.width),'-s',str(a.samples),'--cq',str(a.cq),'--cool',str(a.cool)]
            code=sp.call(cmd)
            if code:
                print('Encoder return',code,'roll',start,'try',trial+1,flush=True)
                if trial==2:raise RuntimeError('Roll did not complete in three passes.')
                time.sleep(6.7)
                continue
            validate(piece)
            generated+=n
            break
        seconds=time.monotonic()-t0
        print('Verified roll',label,'completed %d/%d'%(start+n,length),'elapsed %.1fs'%seconds,'ETA %.1fs'%((length-start-n)*seconds/generated) if generated else '',flush=True)
    assert len(hashes)==length
    tmp,listing=assemble(target,pieces,n,hashes,a.width)
    joined=hashes
    info=dict(recipe=stamp,frames=length,width=a.width,samples=a.samples,cq=a.cq,angle=a.angle,edition='entry' if a.landfall else 'flight',hashes=joined)
    if signature.kind():
        assert len(twins)==length
        assert all(a1!=b1 for a1,b1 in zip(hashes,twins))
        dst=signature.clean(target)
        companion,manifest=assemble(dst,[signature.clean(z) for z in pieces],n,twins,a.width)
        companion.replace(dst)
        dst.with_suffix('.json').write_text(json.dumps(dict(info,hashes=twins,clean=True)),encoding='utf8')
        info['credit']=signature.marked_info()
        print('Verified clean master',dst,len(twins),'frames',flush=True)
    tmp.replace(target)
    proof.write_text(json.dumps(info,ensure_ascii=False),encoding='utf8')
    print('Verified joined',target,len(joined),'identical SHA-256 packet hashes, consecutive 1/60 second timestamps',target.stat().st_size,flush=True)
    if not a.keep:
        for p in pieces:
            assert p.parent==output and p.name.startswith(trunk) and p.suffix=='.mp4' and p!=target
            p.unlink()
            if signature.kind():signature.clean(p).unlink()
        if signature.kind():manifest.unlink()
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
    parser.add_argument('--landfall',action='store_true')
    parser.add_argument('--tag',default='')
    parser.add_argument('--keep',action='store_true')
    parser.add_argument('--watermark',action='store_true',help='Write a marked master and a separate unmarked master.')
    a=parser.parse_args()
    if a.watermark:os.environ['TIDE_MARK']='1'
    if not a.tag:a.tag='inlet' if a.landfall else 'plate'
    assert a.tag.isalnum()
    for number in a.scene:render(number,a)
