"""Static sky visibility. Hemisphere integration in a world-aligned volume.
Pack the zeroth and first moments of unblocked irradiance. This supports
smoothly varying illumination on the streets, under the ribs and in the cave.
"""
import numpy as np,math,time,moderngl as gl,json
from pathlib import Path
from surface import V,unit,UP
calc='''#version 430
layout(local_size_x=8,local_size_y=8,local_size_z=4) in;
layout(rgba16f,binding=0) uniform image3D probe;
uniform vec3 direction,side,top,volume;
uniform sampler2D zMap;
uniform float extent,weight;
uniform int init;
void main(){
    ivec3 ij=ivec3(gl_GlobalInvocationID);
    vec3 p=(vec3(ij)+.5)/vec3(imageSize(probe))-.5;
    p*=volume;
    vec3 coord=vec3(dot(side,p),dot(top,p),-.42*dot(direction,p))/extent+.5;
    float z=textureLod(zMap,coord.xy,0.).r;
    float block=(coord.z-z)*extent/.42;
    float v=smoothstep(.105,.473,block)*(1.-.665*smoothstep(6.5,37.7,block));
    float l=(1.-v)*weight;
    vec4 a=init==1?vec4(0.):imageLoad(probe,ij);
    imageStore(probe,ij,a+l*vec4(direction,1.));
}
'''
# Region of interest, extents and actual 3D sample counts.
regions={
    1:((0.,137.,34.),(288.,411.,84.),(312,456,96)),
    2:((-24.,143.,29.),(237.,442.,76.),(304,472,96)),
    3:((0.,9.,42.),(142.,270.,112.),(296,496,144)),
    4:((0.,10.,42.),(159.,278.,112.),(304,496,144)),
    5:((0.,61.,30.),(146.,239.,84.),(284,452,128))}
def ambient(parent,uni,num=32):
    ctx=parent.ctx
    start=time.time()
    origin,volume,dims=regions[parent.sc]
    origin=V(origin);volume=V(volume)
    unitwidth=np.linalg.norm(volume)*1.013
    result=ctx.texture3d(dims,4,dtype='f2')
    result.repeat_x=result.repeat_y=result.repeat_z=False
    result.filter=gl.LINEAR,gl.LINEAR
    result.bind_to_image(0,read=True,write=True)
    pr=ctx.compute_shader(calc)
    uni(pr,volume=volume,extent=float(unitwidth),weight=1./num,zMap=13)
    prog=parent.sdp
    uni(prog,ortho=(*origin,unitwidth),t=0.)
    n=2688
    tex=ctx.depth_texture((n,n))
    tex.compare_func='';tex.repeat_x=tex.repeat_y=False
    tex.filter=gl.LINEAR,gl.LINEAR
    plate=ctx.framebuffer(depth_attachment=tex)
    plate.use()
    ctx.enable(gl.DEPTH_TEST)
    objects=[]
    for o in parent.land:
        if not o.d['cast']:continue
        lower=V(o.d['low']);upper=V(o.d['high'])
        if np.all(upper>origin-volume*.5-16.) and np.all(lower<origin+volume*.5+16.):objects.append(o)
    for j in range(num):
        z=(j+.417)/num
        r=math.sqrt(1.-z*z)
        a=j*2.39996323+.173
        d=V([math.cos(a)*r,math.sin(a)*r,z])
        side=unit(np.cross(UP,d));up=np.cross(d,side)
        uni(prog,sun=d,sx=side,sy=up)
        plate.clear(depth=1.)
        for o in objects:o.draw(prog,True)
        tex.use(13)
        uni(pr,direction=d,side=side,top=up,init=int(j==0))
        pr.run(dims[0]//8,dims[1]//8,dims[2]//4)
        ctx.memory_barrier()
    tex.release();plate.release();pr.release()
    uni(parent.ob,volume0=origin,volumeSize=volume,probeStep=volume/V(dims))
    uni(parent.sea,volume0=origin,volumeSize=volume,probeStep=volume/V(dims))
    print('Skylight',dims,'%.2fs'%(time.time()-start),ctx.error,flush=True)
    return result
