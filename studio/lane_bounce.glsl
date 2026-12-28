// Directional diffuse transfer. The lattice follows the grade of the street.
// Both the lookup and normal bias are in world units, including during a dive.
uniform sampler3D returnedSun,returnedDir;
uniform vec3 gridBase,gridSpan;
uniform float pitchRoad,sideStep;
vec3 borrowedLight(vec3 point,vec3 N){
    vec3 q=point+(.674*sideStep)*N;
    q.z-=1.627+pitchRoad*(92.-q.y);
    vec3 uvw=(q-gridBase)/gridSpan;
    vec3 box=abs(uvw-.5);
    float window=1.-smoothstep(.435,.499,max(box.x,max(box.y,box.z)));
    if(window<.0001)return vec3(0.);
    vec4 energy=textureLod(returnedSun,uvw,0.);
    vec4 direction=textureLod(returnedDir,uvw,0.);
    vec3 flux=energy.rgb*energy.rgb;
    float cosine=clamp(1.+1.83*dot(N,2.*direction.xyz-1.),.047,2.74);
    vec3 warmth=vec3(1.,.792,.547);
    return warmth*flux*(cosine*window*1.676);
}
