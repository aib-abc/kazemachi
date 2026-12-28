"""Wavelets, V-shaped Kelvin wakes, hull contact shade and spar shadows.
The texture is in world metres in XY. Each boat draws only its own influence."""
import numpy as np, moderngl as gl
vertex='''#version 430
uniform vec2 center,axis;
uniform float length0,speed;
uniform vec3 coast;
out vec2 xy;
void main(){
    vec2 a=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    xy=mix(vec2(-1.93,-1.01),vec2(.78,1.),a);
    vec2 p=center+length0*(axis*xy.x+vec2(-axis.y,axis.x)*xy.y);
    gl_Position=vec4((p-coast.xy)*2./coast.z,.0,1.);
}'''
fragment='''#version 430
uniform float length0,speed,phase;
uniform vec2 axis;
uniform vec3 sun;
uniform int rig;
in vec2 xy;
out vec4 deets;
float aa(float x,float width){return exp(-x*x/(width*width));}
float seg(vec2 p,vec2 a,vec2 b,float r){
    vec2 q=p-a;vec2 d=b-a;
    vec2 off=q-d*clamp(dot(d,q)/dot(d,d),0.,1.);
    return exp(-dot(off,off)/(r*r));
}
void main(){
    vec2 p=xy;
    float side=abs(p.y);
    float x=p.x;
    float bow=abs(x-.021);
    float beam=.158*sqrt(max(.0,1.-pow(min(1.,bow*1.87),1.79)));
    float hull=length(vec2(1.9*x,5.89*p.y));
    float c=1.-smoothstep(1.02,1.97,hull);
    float edging=aa(hull-1.,.194);
    float run=.391-x;
    float noise=sin(phase*2.1+31.*run+sin(51.*p.y));
    float v=aa(side-run*.329-.063-.01*noise,.023+.036*max(0.,run));
    v*=smoothstep(-.07,.319,run)*(1.-smoothstep(.67,2.25,run));
    float wake=aa(side,.129+.037*abs(x))*smoothstep(.423,.568,-x)*(1.-smoothstep(.74,1.88,-x));
    wake*=.72+.24*noise;
    float choppy=(.245+.36*min(1.,speed*2.1))*(.81+.19*sin(phase*1.21+x*17.47));
    float foam=edging*.457+(v+wake)*choppy;
    vec2 l=-vec2(dot(axis,sun.xy),dot(vec2(-axis.y,axis.x),sun.xy))/max(.317,sun.z);
    float shade=seg(p,vec2(-.35,.0),vec2(.376,.0),.167);
    if(rig>0){
        shade+=seg(p,vec2(.032,.0),l*1.14+vec2(.034,.0),.0131)*.811;
        if(rig==1){
            vec2 a=vec2(-.416,.083)+l*.155,b=vec2(.498,.0)+l*.137;
            vec2 e=vec2(.031,.0)+l*1.138;
            vec2 ca=p-e;vec2 sa=a-e;vec2 sb=b-e;
            float den=sa.x*sb.y-sa.y*sb.x;
            float u=(ca.x*sb.y-ca.y*sb.x)/den;
            float v=(ca.y*sa.x-ca.x*sa.y)/den;
            float area=min(min(u,v),1.-u-v);
            shade+=.674*smoothstep(-.011,.019,area);
        }
    }
    deets=vec4(c,foam,shade,0.);
}'''
class Wakes:
    def __init__(self,parent,uni):
        self.ctx=ctx=parent.ctx
        self.uni=uni
        self.vessel=parent.vessel
        self.p=ctx.program(vertex_shader=vertex,fragment_shader=fragment)
        self.q=ctx.vertex_array(self.p,[])
        self.tex=ctx.texture((3072,3072),4,dtype='f1')
        self.tex.repeat_x=self.tex.repeat_y=False
        self.tex.filter=gl.LINEAR,gl.LINEAR
        self.fb=ctx.framebuffer([self.tex])
        self.uni(self.p,coast=parent.cfg['seaBox'],sun=parent.sun)
    def render(self,t):
        ctx=self.ctx
        ctx.disable(gl.DEPTH_TEST);ctx.enable(gl.BLEND)
        ctx.blend_func=gl.ONE,gl.ONE
        self.fb.use();self.fb.clear(0.,0.,0.,0.)
        for obj in self.vessel:
            x,y,yaw,L,style,v,seed=obj.d['params']
            self.uni(self.p,center=obj.pos[:2],axis=obj.ori[:2,0],length0=L,speed=v,phase=float(t+seed),rig=int(style))
            self.q.render(vertices=3)
        ctx.disable(gl.BLEND)
