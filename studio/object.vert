in vec3 pos;
in vec3 norm;
in vec2 uv_in;
in vec3 tint;
in float matid;
in vec4 params;
out vec3 worldP,worldN,base;
out vec2 st;
out vec4 fx;
flat out int mat;
uniform vec4 ortho;
void main(){
    mat=int(matid+.5);
    st=uv_in;fx=params;base=tint;
    worldP=animate(pos,matid,uv_in,params);
    worldN=rotation*norm;
    if(mat==34){
        float tick=fract(t*uv_in.y+params.w);
        float a=tick/uv_in.y;
        float life=.204*params.z;
        float f=max(0.,1.-a/life);
        float cap=uv_in.x*sqrt(f)*(.781+.219*cos(params.w+1.84*t));
        float burst=.863+.226*sin(params.w*3.37+1.797*t+.173*pos.x);
        vec3 velocity=vec3(params.xy,params.z*burst);
        worldP=pos+velocity*a-vec3(0.,0.,4.906*a*a);
        if(a>life || worldP.z<.017)cap=.0;
        worldP+=cap*norm*vec3(1.,1.,1.326);
    }else if(mat==35){
        float a=params.w+(.316+.153*uv_in.y)*t;
        float r=uv_in.x*smoothstep(-.263,.894,sin(a*2.13));
        float range=distance(eye,pos);
        r*=smoothstep(1.791,4.733,range);
        worldP=pos+params.xyz*vec3(sin(a),cos(a*1.36),.736*sin(a*1.671))+.15*vec3(cos(a),sin(a),.0)+norm*r;
    }
#ifdef SHADOW
    vec3 p=projectSun(worldP,ortho);
    gl_Position=vec4(p*2.,1.);
#else
    gl_Position=camera(worldP);
#endif
}
