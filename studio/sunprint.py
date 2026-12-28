"""Additional optics for the static reference views.
Apply material-dependent pool reflections and warm bounce lighting inside the
two alley sets. Outside, shallow footings transition quickly to the deep sea.
No screen-space reference paintings or mattes are used for these studies.
"""
from pathlib import Path
def insert(src,target,code):
    assert src.count(target)==1,target
    return src.replace(target,code+'\n    '+target)
def sea_marks(cfg):
    # Moorings come from the same pose solver as the rigged vessels. Remote
    # skiffs are anchored far past the foam field of the flying camera.
    from cabinet_set import OFFSHORE
    from ships import sailpose
    from cabinet import frame
    from math import atan2
    poses=list(OFFSHORE)
    for j in (19,27,28,29,30):
        pars=cfg['moorings'][j]
        pos,r=sailpose(pars,(frame(2)-1)/60.)
        poses.append((pos[0],pos[1],pars[3],atan2(r[1,0],r[0,0])))
    const=',\n        '.join('vec4(%.7f,%.7f,%.7f,%.9f)'%s for s in poses)
    code=Path(__file__).with_name('distant_sails.glsl').read_text(encoding='utf8')
    return code.replace('INSERT_KEELS',const).replace('NUMBER_OF_KEELS',str(len(poses)))

def develop(file,src,cfg):
    root=Path(__file__).resolve().parent
    if file=='object.vert':
        src=src.replace('out vec4 fx;', 'out vec4 fx,innerArc;')
        return insert(src,'worldP=animate(pos,matid,uv_in,params);',"""
    innerArc=fx;
    if(params.w>=65536.){
        vec4 code=params-vec4(.0,.0,.0,65536.);
        fx=floor(code/256.)*(1./255.)+vec4(.0,.0,.0,5.);
        innerArc=mod(code,256.)*(1./255.)+vec4(.0,.0,.0,5.);
    }
""")
    if file=='object.frag':
        src=src.replace('in vec4 fx;', 'in vec4 fx,innerArc;')
        return insert(src,'col=haze(col,-view,distance,altitude);',
                      (root/'portrait_stone.glsl').read_text(encoding='utf8'))
    if file=='water.frag':
        water=(root/'portrait_water.glsl').read_text(encoding='utf8')
        if cfg['scene']==2:water+='\n'+sea_marks(cfg)
        return insert(src,'color=vec4(out0,d);',water)
    if file=='light.glsl':
        return insert(src,'c+=.023*vec3(1.,.921,.719)*smoothstep(.34,.848,c.r);',"""
    float vapor=smoothstep(.117,.591,c.r);
    vec3 glass=mix(vec3(.506,.705,.874),vec3(.289,.496,.703),smoothstep(.06,.631,d.z));
    float value=(sc==1?.49:(sc==3?.368:(sc==4?.295:.262)));
    c=mix(c,glass,value*(1.-vapor));
    if(sc==1 || sc==2)c+=vec3(.045,.009,-.016)*vapor;
    if(sc==5)c=c*vec3(.943,.968,1.02);
""")
    if file=='post.frag':
        return insert(src,'c=shoulder(max(vec3(.003),c));',"""
    // Disperse highlights in the emulsion. Retain local brushwork at all
    // scales by expanding the contrast of midtones in the blue shadows.
    vec3 body=textureLod(scene,uv,detail+1.579).rgb;
    float low=lum(c);
    float roots=1.-smoothstep(.13,.46,low);
    vec3 acutance=clamp(base.rgb-body,-.148,.157);
    c+=acutance*(.115+.223*roots);
    if(sc==1||sc==2)c=mix(vec3(lum(c)),c,.913);
    if(sc==3||sc==4){
        c+=vec3(.024,.008,-.012)*smoothstep(.086,.47,low);
        c*=vec3(1.003,.974,.918)*(.935+.102*smoothstep(.104,.419,low));
    }
    if(sc==5){
        float interior=1.-smoothstep(47.,108.,z);
        c-=vec3(.047,.049,.039)*interior*(.3+.7*roots);
        c+=vec3(.003,.024,.069)*roots;
        c=mix(c,vec3(.005,.032,.064),.072*roots);
    }
""")
    return src
