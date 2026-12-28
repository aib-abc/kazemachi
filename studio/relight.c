/* One diffuse reflection plus direct sky, direct water and ambient
   accessibility on the actual triangle surfaces. The short ray favours
   contact in eroded seams. An unblocked sun test follows the first hit. */
#include "alley_irradiance.c"
API int measure(void*scene,Cast cast,Cast shadow,const unsigned char*material,
    const V*positions,const V*normals,int first,int last,const V*rays,
    int samples,const V*dir,int nRot,unsigned char*dst){
    V sun=dir[0];
    for(int j=first;j<last;j++){
        unsigned char*result=dst+j*4;
        V n=unit(normals[j]);
        V o=add(positions[j],scale(n,.027f));
        if(dot(n,n)<.98f||o.z<-.43f){
            result[0]=result[1]=185;result[2]=result[3]=0;continue;
        }
        // Low-discrepancy hemisphere, rotated in a repeatable way.
        uint32_t seed=0x93ed073u+(uint32_t)j*0x7e548b91u;
        const V*D=rays+samples*(randstep(&seed)%(unsigned)nRot);
        float cavity=.0f,sky=.0f,bounce=.0f,water=.0f;
        for(int i=0;i<samples;i++){
            V wi=unit(add(n,D[i]));
            float sea=10000.f;
            if(o.z>.01f&&wi.z<-.0001f)sea=-o.z/wi.z;
            Query q;
            ray(&q,o,wi,fminf(179.f,sea));cast(scene,&q,0);
            if(q.geom==0xffffffffu){
                cavity+=1.f;
                if(sea<179.f){
                    V x=add(o,scale(wi,sea));
                    float glow=visible(scene,shadow,add(x,v3(0.f,0.f,.061f)),v3(0.f,0.f,1.f),sun);
                    water+=(.28f+.72f*glow)/(1.f+.018f*sea);
                }else{
                    sky+=keep(.566f+.472f*wi.z);
                }
                continue;
            }
            float d=q.far;
            cavity+=keep(d/(.813f+d))*(1.f-.655f/(1.f+d*d*1.61f));
            V v=face(&q);
            V p=add(add(o,scale(wi,d)),scale(v,.037f));
            if(p.z<-.17f)continue;
            float cosine=visible(scene,shadow,p,v,sun);
            bounce+=cosine*(material[q.prim]*(1.f/255.f))/(1.f+.007f*d);
        }
        float k=1.f/samples;
        result[0]=pack(cavity*k);result[1]=pack(sky*k);
        result[2]=pack(sqrtf(bounce*k));result[3]=pack(sqrtf(water*k));
    }
    return last-first;
}
