uniform int sc;
uniform vec3 eye,rightV,upV,forwardV;
uniform float t,focal,ratio,skyTurn;
uniform vec2 jitter;
uniform vec3 sun,sx,sy;
uniform vec4 shade0,shade1;
uniform mat3 rotation;
uniform vec3 offset;
uniform int reflection,mode;
uniform float gameTime;
uniform sampler2D farMap,rockMap;
uniform sampler2D skyMap,surfaceMap,wallMap,foliageMap,randoms,shoal,mirrorMap;
uniform sampler2DShadow shadow0,shadow1,shadowMoving;
uniform vec4 movingField;
uniform vec3 coast,volume0,volumeSize,probeStep;
uniform sampler3D probes;
uniform float reflectionAmount;
const float pi=3.14159265358979;
const float twopi=6.28318530718;
vec4 camera(vec3 p){
    vec3 delta=p-eye;
    float z=dot(delta,forwardV);
    vec2 xy=vec2(dot(delta,rightV)*focal/ratio,dot(delta,upV)*focal);
    return vec4(xy+jitter*z,z*1.0000051-.125002,z);
}
float sat(float x){return clamp(x,0.,1.);}
vec3 safeUnit(vec3 v){return v*inversesqrt(max(1.e-10,dot(v,v)));}
vec3 projectSun(vec3 p,vec4 field){
    vec3 v=p-field.xyz;
    return vec3(dot(v,sx),dot(v,sy),-.42*dot(v,sun))/field.w;
}
float noise(vec2 p){return textureLod(randoms,(p+.5)/512.,0.).r;}
vec2 noise2(vec2 p){return textureLod(randoms,(p+.5)/512.,0.).rg;}
float roughness(vec2 p){
    return noise(p)*.517+.273*noise(p*vec2(1.58,2.61)+.61*p.yx)+noise(p*4.278+2.37)*.146+.064*noise(p*7.308);
}
// A passing patch of cloud attenuates direct illumination in world space.
float cloudLight(vec3 p){
    vec2 q=(p.xy-p.z*sun.xy/sun.z)-t*vec2(1.74,.613);
    float a=.75*roughness(q*.0083+vec2(27.31,47.76))+.25*noise(q*.026);
    float w=smoothstep(.507,.758,a);
    return 1.-.317*w;
}
float lineShade(sampler2DShadow atlas,vec3 q,float r){
    vec2 px=vec2(r,0.);
    vec2 py=vec2(0.,r);
    float s=texture(atlas,q)*2.;
    s+=texture(atlas,q+vec3(px+.41*py,0.));
    s+=texture(atlas,q+vec3(py-.41*px,0.));
    s+=texture(atlas,q-vec3(px+.41*py,0.));
    s+=texture(atlas,q-vec3(py-.41*px,0.));
    return s/6.;
}
float shadow(vec3 p,float nd){
    vec3 q0=projectSun(p,shade0)+.5;
    vec3 q1=projectSun(p,shade1)+.5;
    float a=max(abs(q0.x-.5),abs(q0.y-.5));
    float b=max(abs(q1.x-.5),abs(q1.y-.5));
    float s=1.;
    float bias=.000066+.000235*(1.-abs(nd));
    q0.z-=bias;
    q1.z-=bias*1.15;
    if(a<.50 && b>.414)s=mix(lineShade(shadow0,q0,.000322),1.,smoothstep(.463,.5,a));
    if(b<.486 && q1.z>.01 && q1.z<.99)s=mix(lineShade(shadow1,q1,.000361),s,smoothstep(.414,.486,b));
    vec3 qm=projectSun(p,movingField)+.5;
    float m=max(abs(qm.x-.5),abs(qm.y-.5));
    if(m<.50 && qm.z>.0 && qm.z<1.){
        qm.z-=bias*.99;
        float v=lineShade(shadowMoving,qm,.000491);
        s=min(s,mix(v,1.,smoothstep(.404,.50,m)));
    }
    return s*cloudLight(p);
}
vec2 diskUV(vec3 d){
    float bearing=atan(d.x,d.y);
    float elev=asin(clamp(d.z,-.99999,.99999));
    float u=.573+.318309886* bearing+skyTurn;
    if(sc==3)u+=.026+.047*sin(2.*bearing);
    if(sc==4)u-=.044;
    if(sc==1)u+=.016;
    float v=.933-elev*(sc==1?1.237:(sc==5?1.59:(sc==3?2.19:(sc==4?1.71:1.351))));
    u-=.000113*t*(.76+.4*v);
    return vec2(u,v);
}
vec3 sky(vec3 d){
    vec2 uv=diskUV(d);
    float x=fract(uv.x+.5)-.5;
    float v=clamp(uv.y,.003,.997);
    float skyMip=5.62*(1.-smoothstep(-.153,.036,uv.y));
    vec3 raw;
    vec2 coord=vec2(.5+.837*(fract(uv.x)-.5),v);
    float l=fract(uv.x*.5);
    bool farSky=(l>.50);
    if(!farSky)raw=textureLod(skyMap,coord,skyMip).rgb;
    else raw=textureLod(farMap,coord,skyMip).rgb;
    if(abs(x)<.097){
        vec2 left=vec2(.0815+.837*x,v);
        vec2 right=vec2(.9185+.837*x,v);
        vec3 value0=farSky?textureLod(skyMap,right,skyMip).rgb:textureLod(farMap,right,skyMip).rgb;
        vec3 value1=farSky?textureLod(farMap,left,skyMip).rgb:textureLod(skyMap,left,skyMip).rgb;
        bool before=x<.0;
        vec3 evenSeam=mix(textureLod(farMap,right,skyMip).rgb,textureLod(skyMap,left,skyMip).rgb,smoothstep(-.097,.097,x));
        vec3 oddSeam=mix(textureLod(skyMap,right,skyMip).rgb,textureLod(farMap,left,skyMip).rgb,smoothstep(-.097,.097,x));
        raw=l<.25||l>.75?evenSeam:oddSeam;
    }
    vec3 az=mix(vec3(.548,.748,.926),vec3(.106,.316,.616),smoothstep(.0,.91,d.z));
    float topfill=smoothstep(.43,.999,d.z);
    vec3 c=mix(raw,vec3(.172,.361,.633),smoothstep(-.056,.836,-uv.y));
    float mist=1.-smoothstep(.184,.807,c.r);
    c=mix(c,az,topfill*mist*.281);
    c=mix(c,vec3(.561,.691,.811),mist*.146);
    c+=vec3(.034,.027,.02)*(1.-mist);
    c=mix(c,vec3(.738,.827,.916),.92*(1.-smoothstep(-.033,.093,d.z)));
    float a=sat(dot(d,sun));
    float gleam=pow(a,16.)*.136+pow(a,94.)*.168+pow(a,680.)*.59+pow(a,4799.)*2.;
    c+=vec3(1.,.931,.795)*gleam;
    c+=.023*vec3(1.,.921,.719)*smoothstep(.34,.848,c.r);
    return c;
}
vec3 haze(vec3 c,vec3 d,float distance,float altitude){
    float mu=sat(dot(d,sun));
    float depth=max(0.,distance-11.);
    vec3 vapor=mix(vec3(.468,.658,.836),vec3(.793,.837,.894),.39+.59*pow(mu,3.));
    vapor=mix(vapor,vec3(.99,.875,.744),.48*pow(mu,11.));
    float f=1.-exp(-.000674*depth-.000000556*depth*depth);
    f*=1.02-.16*smoothstep(1.,161.,altitude);
    float veil=smoothstep(296.,1393.,distance);
    vapor=mix(vapor,mix(vec3(.315,.509,.717),vec3(.741,.824,.899),pow(mu,3.7)),.31*veil+.294*veil*smoothstep(11.,126.,altitude));
    f*=1.-.218*veil*(1.-smoothstep(1928.,2982.,distance));
    // Light scattered by spray bridges the sea and the foot of remote cliffs.
    // Maintain a lit and unlit face in the high country at telephoto distances.
    float distant=smoothstep(514.,1754.,distance);
    float foot=1.-smoothstep(4.,58.,altitude);
    vapor=mix(vapor,vec3(.498,.641,.784),distant*foot*.296);
    f*=1.-.093*distant*smoothstep(28.,133.,altitude);
    return mix(c,vapor,sat(f))+.051*(1.-exp(-.0063*depth))*pow(mu,13.)*vec3(1.,.774,.471);
}
float caustics(vec2 p,float tempo){
    vec2 q=p+vec2(sin(.84*p.y-.82*tempo),cos(p.x*.71+.53*tempo))*.863;
    q+=.582*(noise2(p*.94+tempo*.57)-.5);
    float a=sin(q.x*2.32+tempo*.8)+.91*cos(q.y*2.684+tempo*.71+.83*sin(q.x+tempo*.41));
    float b=sin(q.x*1.441-q.y*2.754-tempo*.75)+.67*cos(q.x*2.436+tempo*.17);
    float v=min(abs(a),abs(b));
    return .67*exp(-11.*v)+.33*exp(-3.*v);
}
float ambientLight(vec3 p,vec3 n){
    vec3 u=(p+.752*n*probeStep-volume0)/volumeSize;
    float edge=smoothstep(.417,.499,max(abs(u.x),max(abs(u.y),abs(u.z))));
    vec4 vis=textureLod(probes,u+.5,.0);
    float flux=max(.005,.516*vis.a+.87*dot(n,vis.xyz));
    float open=.513+.437*max(.0,n.z)+.281*min(.0,n.z);
    float g=clamp(flux/open,.06,1.);
    g*=clamp(.59+.74*vis.a,.5,1.);
    return mix(g,.956,edge);
}
vec2 foliageUV(vec2 p){return p;}
const vec3 windows[8]=vec3[8](
    vec3(-.7,-191.,8.87),vec3(13.,-137.,7.93),vec3(-11.,-89.,5.76),
    vec3(-14.,-47.,6.3),vec3(6.,-16.,8.71),vec3(13.,14.6,4.371),vec3(-6.,46.21,5.173),
    vec3(-7.4,106.,8.7));
vec3 opening(int k){return vec3(windows[k].xy,1.8);}
float poolLight(vec3 p){
    if(sc!=5 || p.y>146.)return .0;
    vec2 footprint=p.xy-(p.z-1.8)*sun.xy/sun.z;
    float a=.0;
    for(int j=0;j<8;j++){
        vec2 a0=(footprint-windows[j].xy)/windows[j].z;
        float r=dot(a0,a0);
        a+=exp(-1.51*r)*.706+.37*exp(-.312*r);
    }
    return sat(a);
}
vec3 animate(vec3 a,float material,vec2 uv,vec4 fx){
    if(material>10.5 && material<14.5){
        float gust=sin(a.x*.51+a.y*.28-t*2.17)+.43*sin(a.x*1.71+a.z-t*3.91);
        a.xy+=vec2(.045,.033)*gust*(1.-min(1.,uv.y));
    }else if(material>15.5 && material<16.5){
        float e=fx.x;
        float phase=t*3.4+fx.y+uv.x*6.99+uv.y*2.56;
        float curl=.54*sin(phase)+.32*sin(phase*1.67+uv.y*5.9)+.16*cos(phase*2.78+uv.x*3.71);
        a+=e*vec3(fx.z*curl,fx.w*curl,.31-.293*sin(phase+uv.x*3.));
    }else if(material>16.5 && material<17.5){
        float term=.118*fx.x*sin(t*2.9+uv.x*5.59-uv.y*4.11+fx.y);
        a.xy+=fx.zw*term;
    }
    return rotation*a+offset;
}
