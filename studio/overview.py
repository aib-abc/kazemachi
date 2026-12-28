"""Top-down map from the world geometry, with a cutaway through the cavern.
+X east, +Y north.  The flight map is a separate render, not a video frame."""
from pathlib import Path
import argparse, os, json, subprocess, math, numpy as np
import render as r
from moderngl import BLEND, ONE
from film import ACCUM
base=Path(__file__).resolve().parent
os.chdir(base)
box={1:(24.,-21.,752.,24.2),2:(-21.,80.,725.,23.7),3:(3.,28.,664.,25.5),4:(18.,150.,613.,35.65),5:(0.,168.,948.,34.8)}
src=r.read
resolve='''#version 430
uniform sampler2D tex;
uniform int border;
in vec2 uv;
out vec4 output0;
void main(){
    ivec2 p=ivec2(gl_FragCoord.xy)+ivec2(border);
    p.y=textureSize(tex,0).y-1-p.y;
    vec4 c=texelFetch(tex,p,0);
    vec3 v=sqrt(max(c.rgb,vec3(.0))/max(c.a,.0001));
    output0=vec4(v,1.);
}
'''
profile='''
uniform sampler2D scene;
uniform vec2 screen;
in vec2 uv;
out vec4 color;
void main(){
    vec4 c=textureLod(scene,uv,0.);
    float Z=c.a;
    float o=0.;
    vec2 d=vec2(.853,.526);
    for(int j=0;j<16;j++){
        float r=1.74+float(j)*1.067;
        vec4 f=textureLod(scene,uv+r*d/screen,.68);
        o+=smoothstep(.15,.165*r+.33,Z-f.a)*(1.-smoothstep(1.7*r,5.*r,Z-f.a));
        d=mat2(-.737369,.675490,-.675490,-.737369)*d;
    }
    vec3 a=max(vec3(.0),c.rgb*(1.-.0263*o));
    float y=dot(a,vec3(.218,.713,.069));
    a=mix(vec3(y),a,1.124);
    a=(a-.451)*1.053+.452+vec3(.022,.034,.041)*(1.-smoothstep(.0,.426,y));
    vec3 delta=max(vec3(.0),a-.82);
    color=vec4(max(vec3(.0),min(a,vec3(.82))+delta/(1.+delta/.237)),1.);
}'''
def remap(path,raw=None):
    if raw is None:raw=src(path)
    if path=='post.frag':return profile
    if path=='light.glsl':
        raw=raw.replace('return vec4(xy+jitter*z,z*1.0000051-.125002,z);','return vec4(xy+jitter,z*.002-1.,1.);')
        raw=raw.replace('vec3 haze(vec3 c,vec3 d,float distance,float altitude){','vec3 haze(vec3 c,vec3 d,float distance,float altitude){return c;')
    if path=='object.frag':
        raw=raw.replace('vec3 delta=eye-worldP;', '''if(sc==5 && worldP.y<121. && worldP.z>10.4+1.73*sin(worldP.y*.11) && abs(worldP.x)<46.)discard;
        vec3 delta=vec3(.0001,.0003,102.-.145*worldP.z);''')
        raw=raw.replace('color=vec4(max(col,vec3(.0)),distance);','color=vec4(max(col,vec3(.0)),eye.z-worldP.z);')
    if path=='water.frag':
        raw=raw.replace('vec3 q=worldP-eye;','vec3 q=vec3(.031,-.027,-114.1);')
        raw=raw.replace('color=vec4(out0,d);','color=vec4(out0,eye.z-worldP.z);')
    return raw
def run(sc,height,tiles,samples,whole=False):
    assert height%(tiles*4)==0
    entry=os.getenv('TIDE_ENTRY','0')=='1'
    if entry:
        charts={1:(18.,-7.,723.,15.633333333333),2:(-12.,169.,739.,8.533333333333),3:(1.4,49.,698.,22.93333333333),4:(-7.,111.,626.,35.6),5:(0.,156.,948.,39.38)}
        cx,cy,side,tm=charts[sc]
    else:cx,cy,side,tm=box[sc]
    if whole:side=3540.;cx=0.;cy=0.
    plan=base.parent/('06_入画版' if entry else '')/'05_放映资料'/'航图'
    plan.mkdir(exist_ok=True,parents=True)
    width=height*3//4
    w,h=width//tiles,height//tiles
    edge=28
    pitch=side/height
    w0,h0=w+edge*2,h+edge*2
    ctx=r.make_context()
    if entry:
        import land_render,entry_optics
        grade=entry_optics.grade
        try:
            entry_optics.grade=lambda file,src,sc:remap(file,grade(file,src,sc))
            scene=land_render.EntryFrame(ctx,sc,w0,h0,high=True)
        finally:entry_optics.grade=grade
    else:
        import coastal_frame
        grade=coastal_frame.grade
        try:
            coastal_frame.grade=lambda file,src,sc:remap(file,grade(file,src,sc))
            scene=coastal_frame.CoastalFrame(ctx,sc,w0,h0,high=True)
        finally:coastal_frame.grade=grade
    eye=np.array([cx,cy,543.],'f4')
    cam=(eye,np.diag([1,1,-1]).astype('f4'),2.*math.degrees(math.atan(h0*pitch*.5)))
    color=r.clamp(ctx.texture((w0,h0),4,dtype='f4'))
    canvas=ctx.framebuffer([color])
    out=ctx.framebuffer([ctx.texture((w,h),4)])
    gather=ctx.program(vertex_shader=r.quad,fragment_shader=ACCUM)
    emit=ctx.program(vertex_shader=r.quad,fragment_shader=resolve)
    paint=ctx.vertex_array(gather,[])
    export=ctx.vertex_array(emit,[])
    r.uni(gather,tex=0,weight=1./samples)
    r.uni(emit,tex=0,border=edge)
    # Orthographic tile shift in individual raster pixels, with an occlusion border.
    def jitter(phi):
        n=np.arange(samples)
        return ((phi*n+.671)%1.).argsort().argsort()/samples-.5+.5/samples
    offsets=list(zip(jitter(.61803398875),jitter(.41421356237)))
    target=plan/('%02d_%s.jpg'%(sc,'外岛' if whole else '海湾'))
    if height<2048:target=base/'check'/(('mapIn%d.jpg' if entry else 'map%d.jpg')%sc)
    tmp=target.with_name(target.stem+'.writing.jpg')
    cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s:v','%dx%d'%(width,height),'-i','pipe:0','-threads','2','-frames:v','1','-q:v','1','-pix_fmt','yuvj444p',str(tmp)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as pp:
        for j in range(tiles):
            stripe=np.empty((h,width,3),'u1')
            for i in range(tiles):
                canvas.use();canvas.clear(0.,0.,0.,0.)
                tx=(tiles-1-i*2)*w*.5;ty=(j*2+1-tiles)*h*.5
                for x,y in offsets:
                    scene.render(tm,fetch=False,camera=cam,jitter=(tx+x,ty+y))
                    canvas.use();scene.final.use(0)
                    ctx.enable(BLEND);ctx.blend_func=ONE,ONE
                    paint.render(vertices=3)
                    ctx.disable(BLEND)
                out.use();color.use(0);export.render(vertices=3)
                stripe[:,i*w:(i+1)*w,:]=np.frombuffer(out.read(components=3,alignment=1),dtype='u1').reshape(h,w,3)
                print('tile',i,j,ctx.error,flush=True)
            pp.stdin.write(stripe.tobytes())
        pp.stdin.close()
        assert pp.wait()==0
    tmp.replace(target)
    if height>=2048:
        obj=dict(x=cx,y=cy,meters=side,epoch=tm,w=width,h=height,path=target.relative_to(base.parent).as_posix())
        target.with_suffix('.json').write_text(json.dumps(obj,ensure_ascii=False),encoding='utf8')
    print('PLAN',target,width,height,target.stat().st_size,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('scene',type=int)
    p.add_argument('--height',type=int,default=4800)
    p.add_argument('--tiles',type=int,default=3)
    p.add_argument('-s',type=int,default=15)
    p.add_argument('--whole',action='store_true')
    a=p.parse_args()
    run(a.scene,a.height,a.tiles,a.s,a.whole)
