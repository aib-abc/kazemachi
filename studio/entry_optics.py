"""Composition-aware sky mapping and moving water returns for the five new flights.
Coordinates are world-space. A point on a facade keeps its bounce light whether
the camera is just inside the doorway or approaching from the opposite side.
"""
from pathlib import Path
import math,re
from cabinet import get
from landfall import timecode
ROOT=Path(__file__).resolve().parent

def sky(src,sc):
    # The central cone is identical to the study. A Hermite extension beyond
    # the left and right of the matching view restores horizon angular scale.
    spec=get(sc)
    _,center,scale,pitch=spec['clouds']
    aa=.374
    d=math.atan2(scale*math.sin(aa),math.cos(aa))
    m=scale/(math.cos(aa)**2+(scale*math.sin(aa))**2)
    tail=math.pi-aa
    p=min(pitch,[0,1.72,1.686,1.935,1.916,1.425][sc])
    extra=f"""
    float a0=atan(sin(delta),cos(delta));
    float theta=abs(a0);
    if(theta>{aa:f}){{
        float x=(theta-{aa:f})/{tail:.9f};
        float y2=x*x;
        float y3=x*y2;
        float ext={d:.9f}*(1.-3.*y2+2.*y3)+3.141592654*(3.*y2-2.*y3)+{tail*m:.9f}*(x+y3-2.*y2)+{tail*.931:.9f}*(y3-y2);
        u={.5+(center-.5)/.837:.9f}+sign(a0)*.318309886*ext;
    }}
    float altCone=smoothstep(.335,1.461,theta);
    v=mix(v,.933-elev*{p:.9f},altCone);
    u-=.000113*(t-{timecode(sc):.9f})*(.76+.4*v);
"""
    assert src.count('    return vec2(u,v);')==1
    return src.replace('    return vec2(u,v);',extra+'    return vec2(u,v);')

def grade(f,src,sc):
    if f=='light.glsl':
        src=sky(src,sc)
        file=(ROOT/'offshore_shadow.glsl').read_text(encoding='utf8')
        return src[:src.index('float shadow(')]+file+'\n'+src[src.index('vec2 diskUV('):]
    if f=='object.vert':
        return src.replace('uniform vec4 ortho;','uniform vec4 ortho; uniform float shadowAspect;').replace(
            'gl_Position=vec4(p*2.,1.);','p.y*=1.+shadowAspect; gl_Position=vec4(p*2.,1.);')
    if f=='weather.glsl':
        weather=(ROOT/'entry_weather.glsl').read_text(encoding='utf8')
        return src[:src.index('void airspace(')].replace('/22.;','/33.;').replace('j<22;','j<33;')+weather
    if f=='object.frag':
        # The matching studies employed a local reflector. For a moving camera
        # keep it tied to the door, and let the second bounce do most of the work.
        if sc in (3,4):
            src=src.replace('float through=P.y-eye.y;',f'float through=P.y-({get(sc)["pose"][1]:.7f});')
            src=src.replace('col=mix(originalCol,col,lift);','col=mix(originalCol,col,.744*lift*(1.-smoothstep(13.,32.,abs(P.x))));')
        src=src.replace('if(distance<5. && mat==6)col*=vec3(.694,.741,.801);',
           'if(mat==6)col*=mix(vec3(.694,.741,.801),vec3(1.),smoothstep(4.2,10.5,distance));')
        src=src.replace('if(mat==4 && P.z<60.)col+=c*vec3(.202,.153,.077)*smoothstep(.296,.886,n.x);','if(mat==4)col+=c*vec3(.202,.153,.077)*smoothstep(.296,.886,n.x)*(1.-smoothstep(47.,73.,P.z));')
        return src
    if f=='water.vert':
        return src.replace('float d=length(planar);','float d=length(vec3(planar,max(.0,eye.z-4.)*.831));')
    if f=='water.frag':
        # Match the radial displacement LOD to the elevation of the lens and
        # preserve isle reflections behind the distant marine haze.
        src=src.replace('swell(baseXY,length(baseXY-eye.xy))','swell(baseXY,length(vec3(baseXY-eye.xy,max(.0,eye.z-4.)*.831)))')
        src=src.replace('distanceSea,marine);','distanceSea*mix(vec3(.623,.763,.807),vec3(1.),sat(.132+shade)),marine);')
    if f=='water.frag' and sc==1:
        # Solve the skiff's submerged section in its moving local frame. Waves
        # pass outside the planking, never through the floor under the thwarts.
        src='uniform mat3 shipLocal; uniform vec3 shipOrigin;\n'+src
        src=src.replace('    vec3 q=worldP-eye;',"""
    if(distance(worldP.xy,shipOrigin.xy)<4.3){
        vec3 loc=shipLocal*(worldP-shipOrigin);
        float s=(loc.y+3.68)/7.216;
        if(s>.0 && s<1.){
            float U=loc.y/3.68;
            float toe=-.423+.333*abs(U*U*U);
            float rail=.513+.242*U*U+.094*loc.y/3.61;
            float h=clamp((loc.z-toe)/(rail-toe),0.,1.);
            float w=.028+.962*pow(max(0.,sin(s*3.141593)),.813)*(1.047-.213*s);
            float y0=.041+.959*pow(sin(1.52367*h),.936);
            if(loc.z>toe && abs(loc.x)<w*y0*(1.-.064*h*h*h)-.012)discard;
        }
    }
    vec3 q=worldP-eye;""")
    if f=='water.frag' and sc in (3,4,5):
        i=src.index('if(sc==3||sc==4||sc==5){\n    // Diffraction from the sailboat')
        j=src.index('    if(sc==5){\n        float pool=',i)
        src='uniform vec4 leadKeel;\n'+src[:i]+(ROOT/'sail_path.glsl').read_text(encoding='utf8')+'\n'+src[j:]
    if f=='water.frag' and sc==2:
        # The far glints follow the moving hull each time the shutter opens.
        begin=src.index('    const vec4 keels[')
        end=src.index('    float lightSail',begin)
        src=src[:begin]+src[end:]
        return 'uniform vec4 farKeel[11];\n'+src.replace('vec4 ship=keels[k];','vec4 ship=farKeel[k];').replace('float range0=length(rel);','float range0=max(.001,length(rel));')
    return src
