uniform sampler2D scene;
uniform vec2 screen;
uniform float fade;
in vec2 uv;
out vec4 color;
const vec3 luma=vec3(.213,.716,.071);
float diff(vec2 xy,float z,float scale){
    vec4 s=textureLod(scene,xy,.0);
    float d=(z-s.a)*scale;
    return smoothstep(.12,1.02,d)*(1.-smoothstep(1.35,8.,d));
}
float lum(vec3 c){return dot(c,luma);}
vec3 shoulder(vec3 c){
    const float a=.825;
    vec3 d=max(vec3(0.),c-a);
    return min(c,vec3(a))+d/(1.+d/(1.058-a));
}
void main(){
    vec4 base=textureLod(scene,uv,.0);
    vec3 c=base.rgb;
    float z=max(.08,base.a);
    vec2 px=1./screen;
    float h=screen.y;
    float detail=log2(max(1.,h/740.));
    if(z<282.){
        float o=0.;
        vec2 dir=vec2(.969632,.24457);
        mat2 rota=mat2(-.7374,.6755,-.6755,-.7374);
        for(int i=0;i<12;i++){
            float rad=(float(i)+1.)*1.053;
            float size=rad*max(.69,h/1512.);
            o+=diff(uv+px*size*dir,z,focal*h/(2.*z*size+.023));
            dir=rota*dir;
        }
        c*=1.-.0253*o*(1.-smoothstep(62.,282.,z));
    }
    vec3 s1=textureLod(scene,uv,detail+1.49).rgb;
    vec3 s2=textureLod(scene,uv,detail+3.77).rgb;
    vec3 s3=textureLod(scene,uv,detail+5.48).rgb;
    vec3 g=.297*s1+.417*s2+.286*s3;
    float g1=lum(s1),g2=lum(s2),g3=lum(s3);
    c+=vec3(1.,.936,.818)*(.071*max(.0,g1-.762)+.101*max(.0,g2-.694)+.084*max(.0,g3-.662));
    float bloom=smoothstep(.654,1.143,lum(g));
    c=mix(c,g,.016+.114*bloom);
    vec2 q=2.*uv-1.;
    vec3 ray=normalize(forwardV+q.y*upV/focal+q.x*rightV*ratio/focal);
    if(sc==5 && eye.y<141.){
        // The same sun vector and coordinates that carved the eight slits.
        float mu=dot(ray,sun);
        vec3 q=ray-mu*sun;
        float q2=max(.002413,dot(q,q));
        float beams=0.;
        for(int j=0;j<8;j++){
            vec3 rel=eye-opening(j);
            float along=-dot(rel,q)/q2;
            float rad=windows[j].z;
            float span=rad/sqrt(q2);
            float cover=smoothstep(-.86,.542,(z-along)/span)*smoothstep(-.742,.566,along/span);
            if(cover<.00071)continue;
            float dist=clamp(along,.0,z);
            vec3 pos=eye+ray*dist;
            vec3 alt=pos-opening(j);
            vec3 off=(alt-dot(alt,sun)*sun)/rad;
            vec2 l=vec2(dot(off,sx),dot(off,sy));
            l.y*=1.67;
            float shell=dot(l,l);
            float w=exp(-shell*1.135);
            float lit=.64+.163*noise(l*13.+float(j))+.224*noise(l*4.+float(j)*.17)+.071*noise(l*49.);
            float bleed=smoothstep(-.3,2.9,pos.z)*(1.-smoothstep(23.,42.,pos.z));
            float depth=1.-exp(-.112*min(z,span*2.1));
            float fall=exp(-dist*.013);
            beams+=w*lit*cover*bleed*depth*fall*(j==7?.793:1.);
        }
        float fwd=pow(sat(mu),6.);
        vec3 shaft=mix(vec3(.482,.746,.839),vec3(1.08,.889,.646),.359+.641*fwd);
        c+=shaft*(.216+.379*fwd)*beams;
    }
    airspace(c,ray,z);
    float sv=dot(sun,forwardV);
    if(sv>.175){
        vec2 at=vec2(dot(sun,rightV)/ratio,dot(sun,upV))*focal/sv*.5+.5;
        vec2 da=at-uv;
        float f=0.;
        for(int i=1;i<=10;i++){
            vec2 coord=uv+da*(.031*float(i));
            float dz=textureLod(scene,clamp(coord,vec2(.001),vec2(.999)),detail+1.52).a;
            f+=smoothstep(488.,3618.,dz);
        }
        float mu=clamp(dot(ray,sun),.0,1.);
        c+=vec3(1.,.895,.713)*f*.011*(pow(mu,5.)+.7*pow(mu,37.));
    }
    float y=lum(c);
    c=mix(vec3(y),c,1.078);
    c=mix(vec3(.0),c,1.);
    c=(c-.407)*1.078+.414;
    c+=vec3(.0032,.0113,.023)*(1.-smoothstep(.125,.62,y));
    c*=1.-.061*pow(min(1.,dot(q,q)*.578),1.73);
    c=shoulder(max(vec3(.003),c));
    float grain=fract(52.982*fract(.06711056*gl_FragCoord.x+.00583715*gl_FragCoord.y))-.5;
    c+=grain*.0047;
    color=vec4(c*fade,1.);
}
