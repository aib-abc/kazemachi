"""Native 9:16 OpenGL cinematography, temporal and spatial shutter sampling.
The shutter integrates linear-light samples, with a jittered projection.
Output is passed losslessly in 16-bit RGB to the 10-bit video encoder.
"""
from render import *
import signature
from trajectory import route as flightRoute
import datetime,gc,threading,queue
ACCUM='''#version 330
uniform sampler2D tex;
uniform float weight;
in vec2 uv;
out vec4 accum;
void main(){
    vec3 srgb=texelFetch(tex,ivec2(gl_FragCoord.xy),0).rgb;
    accum=vec4(srgb*srgb*weight,weight);
}'''
FINISH='''#version 330
uniform sampler2D tex;
uniform int height;
in vec2 uv;
layout(location=0) out uvec4 code;
void main(){
    ivec2 p=ivec2(gl_FragCoord.xy);
    p.y=height-p.y-1;
    vec4 data=texelFetch(tex,p,0);
    vec3 c=sqrt(max(data.rgb,vec3(.0))/max(data.a,.003));
    code=uvec4(vec4(clamp(c,0.,1.)*65535.+.5,65535.));
}'''
class Shutter:
    def __init__(self,ctx,sc,w,h,samples=5,angle=151.,mode=0,fps=60.):
        self.scene=Frame(ctx,sc,w,h,preview=mode,high=True)
        self.ctx=ctx
        self.sc=sc
        self.w=w
        self.h=h
        self.samples=samples
        self.angle=angle
        precision=getattr(self.scene,'full_exposure',False)
        self.tex=clamp(ctx.texture((w,h),4,dtype='f4' if precision else 'f2'))
        self.plate=ctx.framebuffer([self.tex])
        self.pack=ctx.texture((w,h),4,dtype='u2')
        self.output=ctx.framebuffer([self.pack])
        self.acc=ctx.program(vertex_shader=quad,fragment_shader=ACCUM)
        self.final=ctx.program(vertex_shader=quad,fragment_shader=FINISH)
        self.accpass=ctx.vertex_array(self.acc,[])
        self.finpass=ctx.vertex_array(self.final,[])
        uni(self.final,tex=0,height=h)
        # Fixed, centered stratification preserves static detail during a long dolly.
        seq={1:([0],[0]),2:([1,0],[0,1]),3:([0,2,1],[1,2,0]),4:([1,3,0,2],[0,1,2,3]),
             5:([1,4,2,0,3],[4,3,2,1,0]),6:([2,4,0,5,1,3],[0,5,3,2,1,4]),
             7:([3,0,5,2,6,1,4],[6,2,1,0,4,5,3]),8:([4,0,6,3,1,7,2,5],[1,4,3,6,0,5,2,7]),
             9:([4,2,7,0,5,8,3,6,1],[8,0,3,6,5,7,1,2,4])}
        if samples not in seq:
            n=np.arange(samples)
            px=n[(.61803398875*n+.17327).__mod__(1).argsort()].argsort()
            py=n[(.41421356237*n+.6348).__mod__(1).argsort()].argsort()
        else:px,py=seq[samples]
        s=lambda a:((np.array(a)+.5)/samples-.5)
        order=np.arange(samples)
        self.coords=np.stack([s(order)*angle/(360.*fps),s(px),s(py)],axis=1)
        if precision and samples>=13:
            from optics import strata
            self.coords[:,1:]=strata(samples)
        self.weights=1.-.293*(s(order)*2.)**4
        self.weights/=self.weights.sum()
    def render(self,t):
        ctx=self.ctx
        self.plate.use()
        self.plate.clear(0.,0.,0.,0.)
        # Shorten the exposure smoothly as nearby geometry crosses the frame.
        passages={1:[(14.,26.,.84),(30.,33.6,.78),(37.1,41.6,.83)],2:[(11.,16.,.84),(18.1,29.6,.77),(34.5,40.,.86)],3:[(10.,20.1,.83),(26.4,37.7,.804)],4:[(8.,22.4,.78),(27.,33.,.81),(38.,48.,.786)],5:[(4.1,18.9,.81),(26.8,30.,.884),(41.,47.,.83)]}
        trim=1.
        for a,b,v in passages[self.sc]:
            trim=min(trim,1.-(1.-v)*float(smooth(a-1.,a+.84,t)*smooth(b+1.,b-.84,t)))
        # A shorter exposure holds the specular edges on the fastest low passes.
        if self.sc!=5:
            height=float(flightRoute(self.sc)(t)[2])
            trim*=.706+.294*float(smooth(1.45,7.58,height))
        for (dt,x,y),k in zip(self.coords,self.weights):
            self.scene.render(float(np.clip(t+dt*trim,0.,60.)),fetch=False,jitter=(x,y))
            self.plate.use()
            self.scene.final.use(0)
            ctx.enable(gl.BLEND)
            ctx.blend_func=gl.ONE,gl.ONE
            uni(self.acc,tex=0,weight=float(k))
            self.accpass.render(vertices=3)
            ctx.disable(gl.BLEND)
        self.output.use()
        self.tex.use(0)
        self.finpass.render(vertices=3)
        return self.output.read(components=3,alignment=1,dtype='u2')
def encoder(w,h,fps,target,cq,hd=False):
    prefix=['ffmpeg','-hide_banner','-v','error','-y','-threads','3','-f','rawvideo','-pixel_format','rgb48le','-video_size','%dx%d'%(w,h),'-framerate',str(fps),'-i','pipe:0','-filter_threads','4','-an']
    cs=['-vf','scale=iw:ih:in_range=full:out_range=limited:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format='+('yuv420p' if hd else 'p010le'),'-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709']
    if hd:codec=['-c:v','libx264','-threads','5','-preset','veryfast','-crf','14','-g',str(fps*2)]
    else:codec=['-c:v','hevc_nvenc','-profile:v','main10','-preset','p7','-tune','hq','-rc','vbr','-cq',str(cq),'-b:v','0','-maxrate:v','174M','-bufsize','288M','-g',str(fps*2),'-bf','3','-b_ref_mode','middle','-spatial-aq','1','-aq-strength','6','-temporal-aq','1','-tag:v','hvc1']
    tail=['-movflags','+faststart','-video_track_timescale','30000',str(target)]
    if signature.kind() and not hd:return signature.pair(prefix,cs,codec,tail)
    return prefix+cs+codec+tail
def verify(f,n):
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,duration,codec_name,pix_fmt,nb_frames','-of','json',str(f)]))
    s=meta['streams'][0]
    if int(s['nb_frames'])!=n:raise RuntimeError('Invalid number of frames in '+str(f))
    return s
def encode(sc,arg):
    w=arg.width
    h=int(round(w*16/9))
    start=arg.start
    n=arg.count
    stride=arg.step
    out=Path('renders')/(arg.tag+'%d.mp4'%sc)
    tmp=out.with_name(out.stem+'.encoding.mp4')
    if out.exists() and arg.resume:
        s=verify(out,n)
        if s['width']==w and s['height']==h and not signature.kind():
            print('Verified existing',out,flush=True);return
    ctx=make_context()
    shutter=Shutter(ctx,sc,w,h,arg.samples,arg.angle,arg.mode,arg.fps)
    pipe=subprocess.Popen(encoder(w,h,arg.fps,tmp,arg.cq,arg.h264),stdin=subprocess.PIPE,bufsize=-1)
    work=queue.Queue(2)
    broken=[]
    def sender():
        try:
            while True:
                buf=work.get()
                if buf is None:break
                pipe.stdin.write(buf)
                del buf
        except Exception as e:broken.append(e)
        finally:
            try:pipe.stdin.close()
            except Exception:pass
    t=threading.Thread(target=sender,daemon=True)
    t.start()
    def push(x):
        while not broken:
            try:
                work.put(x,timeout=.2)
                return
            except queue.Full:pass
        raise broken[0]
    st=time.perf_counter()
    lastlog=st
    checktime=st
    coastTime=0.
    cool=arg.cool
    try:
        for i in range(n):
            ft=(start+i*stride)/arg.fps
            raw=shutter.render(ft)
            if len(raw)!=w*h*6:raise RuntimeError('Unexpected framebuffer layout.')
            push(raw)
            del raw
            if cool:
                if time.perf_counter()>=checktime:
                    checktime=time.perf_counter()+14.71
                    try:
                        temp=int(subprocess.check_output(['nvidia-smi','--query-gpu=temperature.gpu','--format=csv,noheader,nounits'],timeout=4,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)).splitlines()[0])
                        # Rate limiting changes wall clock time only. No system settings are modified.
                        coastTime=max(.015,min(.54,coastTime+min(.107,max(-.093,(temp-cool)*.0171))))
                        print('temperature',temp,'idle',round(coastTime,3),flush=True)
                    except Exception:coastTime=.092
                time.sleep(coastTime)
            now=time.perf_counter()
            if i in [0,4,14,n-1] or now-lastlog>29. or (i+1)%60==0:
                speed=(i+1)/(now-st)
                print(datetime.datetime.now().strftime('%H:%M:%S'),out.stem,'%d/%d  %.2f fps   %.1fs left'%(i+1,n,speed,(n-i-1)/speed),flush=True)
                lastlog=now
        push(None)
        t.join()
        if pipe.wait() or broken:raise RuntimeError('Encoder error '+str(broken))
        info=verify(tmp,n)
        if signature.kind() and not arg.h264:
            mate=signature.clean(tmp)
            assert verify(mate,n)==info
            dest=signature.clean(out)
            mate.replace(dest)
            print('Clean master',dest,flush=True)
        tmp.replace(out)
        print('Verified',out,info,flush=True)
    finally:
        if pipe.poll() is None:pipe.terminate()
        del shutter
        ctx.release()
        gc.collect()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('shots',nargs='*',type=int,default=[1,2,3,4,5])
    p.add_argument('--start',type=float,default=0.)
    p.add_argument('--step',type=float,default=1.)
    p.add_argument('--count',type=int,default=3600)
    p.add_argument('--fps',type=int,default=60)
    p.add_argument('--angle',type=float,default=149.)
    p.add_argument('--width','-w',type=int,default=2160)
    p.add_argument('--samples','-s',type=int,default=23)
    p.add_argument('--cq',type=int,default=13)
    p.add_argument('--tag',type=str,default='plate')
    p.add_argument('--mode','-m',type=int,default=0)
    p.add_argument('--h264',action='store_true')
    p.add_argument('--cool',type=int,default=0)
    p.add_argument('--resume',action='store_true')
    a=p.parse_args()
    if (signature.kind() or os.getenv('TIDE_CINEMA')=='1') and a.mode==0:
        from coastal_frame import CoastalFrame
        Frame=CoastalFrame
    for i in a.shots:encode(i,a)
