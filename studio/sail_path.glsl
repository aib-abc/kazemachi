// The sun trail crosses the half-vector of the moving yacht and observer.
// Distant reflections are clipped at the real waterline and broken up by waves.
if(sc>=3 && sc<=5){
    vec2 eyeTo=leadKeel.xy-eye.xy;
    float lengthTo=max(.08,length(eyeTo));
    vec2 alongWind=eyeTo/lengthTo;
    vec2 crossWind=vec2(-alongWind.y,alongWind.x);
    vec2 delta=p-leadKeel.xy;
    float offsetF=dot(delta,alongWind);
    float offsetS=dot(delta,crossWind);
    float seg=dot(p-eye.xy,alongWind);
    float relativeZ=max(.01,eye.z);
    float horizon=max(.094,seg);
    float sunEnd=relativeZ/(relativeZ+.615*leadKeel.z);
    float spread=.018*max(.0,seg)+.055*leadKeel.z;
    float band=offsetS/max(.007,spread*(.719+.61*wr));
    float centre=lengthTo*clamp(sunEnd,.599,.916);
    float smear=(seg-centre)/max(.05,.171*lengthTo);
    float cone=smoothstep(.012,.61,seg/lengthTo)*(1.-smoothstep(.983,1.153,seg/lengthTo));
    float flag=exp(-band*band*.74-smear*smear)*cone*smoothstep(38.,163.,lengthTo);
    float plane=smoothstep(43.,191.,d)*(1.-smoothstep(583.,1301.,d));
    float wavelet=noise(p*vec2(.539,.672)+facets*1.186);
    float ripple=sat(.318+.63*facets.y+.801*wavelet);
    float streak=smoothstep(.482,.929,.655*wavelet+.416*n+.229*facets.y);
    float spark=pow(sat(noise(p*vec2(1.786,3.512)+3.141*facets+1.783*wr)),5.);
    vec3 darkWater=mix(vec3(.048,.289,.456),vec3(.096,.38,.54),smoothstep(.25,.72,large));
    if(sc!=5)out0=mix(out0,out0*.679+darkWater*.331,plane);
    out0+=vec3(.956,.98,1.02)*(.332*streak+.581*spark+.045)*flag*ripple*shade;
    // Above the direct mirror pass, invert the plane projection to obtain
    // mast height in deck-length units. Blend into the close planar mirror.
    float remote=smoothstep(17.,53.,eye.z)*smoothstep(45.,109.,lengthTo);
    if(remote>.0001 && seg>0. && offsetF<leadKeel.z){
        float relHeight=(lengthTo/horizon-1.)*eye.z/leadKeel.z;
        float fraction=clamp(seg/lengthTo,.21,1.);
        float slant=abs(dot(crossWind,vec2(cos(leadKeel.w),sin(leadKeel.w))));
        float room=(.112+.316*slant);
        float chord=offsetS/(fraction*leadKeel.z);
        float scattered=chord+(.397*(wr-.5)+.72*(wavelet-.5)+.213*facets.x)*(.56+.91*sat(relHeight));
        float height=relHeight+.185*(streak-.5);
        float lower=1.-smoothstep(.02,.135,abs(height));
        float hull=(1.-smoothstep(.82,1.22,abs(scattered)/room))*lower;
        float canvas=1.-smoothstep(-.013,.158,abs(scattered)-room*(1.-.746*sat(relHeight)));
        float stripe=canvas*smoothstep(.061,.247,height)*(1.-smoothstep(.527,1.47,height));
        float light=sat(.67*wavelet+.367*streak+.312*ripple+.334*spark);
        out0*=1.-hull*remote*light*.487;
        vec3 rigTint=sc==5?vec3(.522,.384,.277):vec3(.931,.965,1.);
        out0=mix(out0,rigTint,stripe*remote*light*light*(sc==5?.28:.492));
    }
