"""Tileable 3D cloud eroder generated once on the GPU for every scene."""
import moderngl as gl
def volume(ctx):
    shader=ctx.compute_shader("""#version 430
    layout(local_size_x=8,local_size_y=8,local_size_z=8)in;
    layout(rgba8,binding=0) writeonly uniform image3D vapour;
    float hash33(ivec3 n,int period){
        uvec3 v=uvec3(n)&uvec3(period-1);
        v=v*1664525u+1013904223u;
        v.x+=v.y*v.z; v.y+=v.z*v.x; v.z+=v.x*v.y;
        v=(v^(v>>16u))*2246822519u;
        return float(v.x^v.y^v.z)/4294967296.;
    }
    float field(vec3 q,int period){
        vec3 p=q*float(period);
        ivec3 a=ivec3(floor(p));
        vec3 t=fract(p);t=t*t*(3.-2.*t);
        vec4 r=vec4(0);
        for(int i=0;i<4;i++){
            ivec3 n=a+ivec3(0,i&1,i>>1);
            r[i]=mix(hash33(n,period),hash33(n+ivec3(1,0,0),period),t.x);
        }
        return mix(mix(r.x,r.y,t.y),mix(r.z,r.w,t.y),t.z);
    }
    void main(){
        ivec3 a=ivec3(gl_GlobalInvocationID);
        vec3 q=(vec3(a)+.5)/128.;
        float f=field(q,4);
        float m=field(q+vec3(.57,.23,.11),8);
        float l=field(q+vec3(.61,.13,.58),16);
        float h=field(q,32);
        float s=field(q,64);
        float fine=field(q,128);
        imageStore(vapour,a,vec4(.44*f+.267*m+.161*l+.079*h+.038*s+.015*fine,.573*l+.27*h+.107*s+.05*fine,m,fine));
    }""")
    tex=ctx.texture3d((128,128,128),4)
    tex.bind_to_image(0,read=False,write=True)
    shader.run(16,16,16)
    ctx.memory_barrier()
    tex.filter=gl.LINEAR,gl.LINEAR
    tex.repeat_x=tex.repeat_y=tex.repeat_z=True
    shader.release()
    return tex
