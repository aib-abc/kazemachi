// Four fixed directional-light cascades. The two outer cascades reach
// the farther side of the archipelago. The boat projection covers even
// outlying schooners that are beyond the stabilized close-up frustum.
uniform sampler2DShadow shadowBanks,shadowIsles,shadowFleet;
uniform vec4 cascadeBanks,cascadeIsles,fleetField;
uniform float fleetScale;
uniform vec2 atlasStride;
float distantShade(sampler2DShadow atlas,vec3 q,vec2 radius){
    vec2 a=radius*vec2(.735,.32), b=radius*vec2(-.32,.735);
    vec2 e=radius*vec2(.97,-.385),f=radius*vec2(.385,.97);
    float d=texture(atlas,q)*2.;
    d+=texture(atlas,q+vec3(a,0.))+texture(atlas,q-vec3(a,0.));
    d+=texture(atlas,q+vec3(b,0.))+texture(atlas,q-vec3(b,0.));
    d+=texture(atlas,q+vec3(e,0.))+texture(atlas,q-vec3(e,0.));
    d+=texture(atlas,q+vec3(f,0.))+texture(atlas,q-vec3(f,0.));
    return d*.1;
}
float box(vec3 uvz){return max(max(abs(uvz.x-.5),abs(uvz.y-.5)),abs(uvz.z-.5));}
float shadow(vec3 p,float nd){
    vec3 q0=projectSun(p,shade0)+.5;
    vec3 q1=projectSun(p,shade1)+.5;
    float a=box(q0);
    float b=box(q1);
    float s=1.;
    float grazing=1.-abs(nd);
    float bias=.000049+.000155*grazing;
    if(a>.451&&b>.414){
        vec3 bank=projectSun(p,cascadeBanks)+.5;
        float c=box(bank);
        if(c>.445){
            vec3 island=projectSun(p,cascadeIsles)+.5;
            if(box(island)<.5){
                island.z-=.000047+.000088*grazing;
                s=mix(distantShade(shadowIsles,island,vec2(.0001302)),1.,smoothstep(.473,.5,box(island)));
            }
        }
        if(c<.5){
            bank.z-=.000044+.000101*grazing;
            s=mix(distantShade(shadowBanks,bank,vec2(.000148)),s,smoothstep(.445,.5,c));
        }
    }
    if(a<.5 && b>.414){
        q0.z-=bias;
        s=mix(distantShade(shadow0,q0,vec2(.000189)),s,smoothstep(.452,.5,a));
    }
    if(b<.486){
        q1.z-=bias*1.154;
        s=mix(distantShade(shadow1,q1,vec2(.000258)),s,smoothstep(.414,.486,b));
    }
    vec3 qm=projectSun(p,movingField)+.5;
    float m=box(qm);
    float boats=1.;
    if(m>.392){
        vec3 fleets=projectSun(p,fleetField);
        fleets.y*=fleetScale;
        fleets+=.5;
        float h=box(fleets);
        if(h<.5){
            fleets.z-=.000053+.000108*grazing;
            boats=mix(distantShade(shadowFleet,fleets,atlasStride),1.,smoothstep(.473,.5,h));
        }
    }
    if(m<.5){
        qm.z-=.000066+.000171*grazing;
        boats=mix(lineShade(shadowMoving,qm,.000308),boats,smoothstep(.392,.5,m));
    }
    return min(s,boats)*cloudLight(p);
}
