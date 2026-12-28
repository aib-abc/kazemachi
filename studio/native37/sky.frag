in vec2 uv;
out vec4 color;
void main(){
    vec2 p=(uv*2.-1.-jitter)/focal;
    vec3 ray=normalize(p.x*ratio*rightV+p.y*upV+forwardV);
    color=vec4(mode==1?mix(vec3(.078,.141,.188),vec3(.367,.51,.603),uv.y):sky(ray),6000.);
}
