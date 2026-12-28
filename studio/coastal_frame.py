"""Render the original, faster line with the expanded offshore light field.
The camera timing, X/Y/Z of every actor, and wind share the original clock.
"""
from pathlib import Path
from contextlib import contextmanager
import os,json,math
import numpy as np
import render,entry_optics,sunprint,mineral,longlight
from optics import OceanGrid
root=Path(__file__).resolve().parent
def grade(file,s,sc):
    if file=='light.glsl':
        a=(root/'offshore_shadow.glsl').read_text(encoding='utf8')
        return s[:s.index('float shadow(')]+a+'\n'+s[s.index('vec2 diskUV('):]
    if file=='weather.glsl':
        return s.replace('j<22;','j<33;').replace('/22.;','/33.;')
    if file=='object.vert':
        return entry_optics.grade(file,sunprint.develop(file,s,{}),0)
    if file=='water.vert' or file=='water.frag':
        return entry_optics.grade(file,s,0)
    if file=='object.frag':
        s=s.replace('in vec4 fx;', 'in vec4 fx,innerArc;')
        # Match the stone finish of the camera studies. The original streets
        # already have a dedicated two-bounce bake and retain their own fill.
        mat=(root/'portrait_stone.glsl').read_text(encoding='utf8')
        stone=mat[mat.index('// Sun-bleached caps,'):]
        stone=stone.replace('if(mat==4 && P.z<60.)col+=c*vec3(.202,.153,.077)*smoothstep(.296,.886,n.x);','if(mat==4)col+=c*vec3(.153,.126,.064)*smoothstep(.296,.886,n.x)*(1.-smoothstep(47.,73.,P.z));')
        code="""vec3 beforeBounce=col;
if(sc==1 && bone){
    vec2 strata=vec2(P.x+.46*P.z,.49*P.z+.7*P.y);
    float outer=roughness(strata*.343);
    float gap=exp(-abs(sin(strata.y*1.289+4.681*outer))*6.77);
    col*=vec3(.998,.988,.984)*(.919+.174*outer-.072*gap);
}
if(mat==1 || mat==27 || mat==2){
    vec2 metric=P.xy+P.z*vec2(.451,.766);
    float cap=roughness(metric*.39);
    float salt=roughness(metric*1.63+1.161*cap);
    float damp=1.-smoothstep(.2,6.22,P.z+.514*cap);
    col*=mix(vec3(.982,.982,.98),vec3(.817,.887,.89),damp);
    col*=.923+.072*cap+.111*salt;
    col+=vec3(.026,.021,.019)*smoothstep(.681,.811,.653*salt+.347*cap)*litFactor;
}
""" + stone + """
col=mix(beforeBounce,col,sc==5?.671:(sc==2?.865:.931));
"""
        return sunprint.insert(s,'col=haze(col,-view,distance,altitude);',code)
    return s
@contextmanager
def lightfield(sc,full):
    key='work/area%d/world.json'%sc
    old,base,occlusion=render.read,render.load_geo,render.ambient
    raw=json.loads(old(key))
    for group in raw['groups']:
        if group['kind']=='far':group['cast']=True
    cfg=json.dumps(raw)
    def load(k,d):
        return mineral.with_light(k,d,base(k,d),'flight')
    try:
        render.read=lambda filename:cfg if filename==key else grade(filename,old(filename),sc)
        render.load_geo=load
        render.ambient=lambda actor,uni,n:occlusion(actor,uni,96 if full else 54)
        yield
    finally:
        render.read=old;render.load_geo=base;render.ambient=occlusion
class CoastalFrame(OceanGrid,render.Frame):
    original_route=True
    mirror_scale=.846
    moving_side=4096
    def __init__(self,ctx,sc,w,h,preview=0,high=False,export=False):
        if w<850:self.moving_side=2560;self.mirror_scale=.625
        with lightfield(sc,w>=850):
            super().__init__(ctx,sc,w,h,preview,high,export)
        longlight.start(self,w>=850)
    def depth(self,field,n):
        return super().depth(field,(8192 if n==6144 else 6144) if self.w>=850 else (4096 if n==6144 else 3072))
    def moving_Shadow(self,eye,axes,t):
        super().moving_Shadow(eye,axes,t)
        longlight.update(self,t)
