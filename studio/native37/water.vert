in vec2 planar;
out vec3 worldP;
out vec2 baseXY;
void main(){
    vec2 xy=eye.xy+planar;
    float d=length(planar);
    vec3 sea=swell(xy,d);
    
    baseXY=xy;
    worldP=vec3(xy+sea.yz*mix(vec2(.247,.179),vec2(.116,.117),1.-smoothstep(14.,44.,d)),sea.x);
    gl_Position=camera(worldP);
}
