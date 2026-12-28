/* Time-varying early reflections of a point carried by the camera.
   The receiver sends a cosine-weighted secondary from each hit and checks
   the return segment with a separate visibility ray. Sound, not shadows.
   Sum broad-band energy in 8 angular sectors. Also record sky and shelter. */
#include "alley_irradiance.c"
static inline int impact(void*room,Cast cast,V o,V d,float range,int water,const unsigned char*mat,V *n,float *r,float *albedo){
    Query q;
    float plane=1.e6f;
    if(water && d.z<-.0001f && o.z>.001f)plane=-o.z/d.z;
    ray(&q,o,d,range);
    cast(room,&q,0);
    if(plane<q.far){
        *r=plane; *n=v3(0,0,1); *albedo=.448f; return 2;
    }
    if(q.geom==0xffffffffu)return 0;
    *r=q.far; *n=face(&q); *albedo=mat[q.prim]*(1.f/255.f);
    return 1;
}
static inline void save_time(float*dst,float len,float p){
    float time=len/343.f;
    // Variable bin width, 4 ms at the start, up to 19 ms near 270 ms.
    float k=logf(1.f+time*16.f)*15.f;
    if(k>=25.f){dst[25]+=p;return;}
    int a=(int)k;float f=k-a;
    dst[a]+=p*(1.f-f);dst[a+1]+=p*f;
}
API int soundpath(void*room,Cast cast,Cast test,const unsigned char*mat,
    const V*camera,int first,int last,const V*unitvec,const V*samples,int ns,int water,float*out){
    for(int j=first;j<last;j++){
        const V eye=camera[j*4];
        const V x=camera[j*4+1],y=camera[j*4+2],z=camera[j*4+3];
        float*scope=out+j*(26*8+4);
        for(int i=0;i<ns;i++){
            uint32_t state=(0xec87551u^((uint32_t)i+1)*0x48c91be3u)|1u;
            V v=unitvec[i];
            V d=unit(add(add(scale(x,v.x),scale(y,v.y)),scale(z,v.z)));
            V o=eye,n;
            int bucket=(v.x>0.f?1:0)+(v.y>0.f?2:0)+(v.z<0.f?4:0);
            float*dst=scope+bucket*26;
            float len=0.f,loss=1.f;
            for(int k=0;k<3;k++){
                float r,alb;
                int kind=impact(room,cast,o,d,93.f-len,water,mat,&n,&r,&alb);
                if(!kind){
                    if(k==0)scope[208]+=1.f;
                    break;
                }
                if(k==0){
                    if(kind==2)scope[209]+=1.f;
                    else{
                        scope[210]+=expf(-r/17.f);
                        scope[211]+=expf(-r/5.f);
                    }
                }
                len+=r;
                V p=add(add(o,scale(d,r)),scale(n,.035f));
                V back=sub(eye,p);
                float dist=sqrtf(dot(back,back));
                V ret=unit(back);
                float cosR=dot(n,ret);
                loss*=alb;
                if(cosR>0.001f && dist>.089f){
                    int visible=1;
                    if(k>0){
                        Query sh;
                        ray(&sh,p,ret,dist-.043f);
                        test(room,&sh,0);
                        visible=(sh.far>0.f);
                    }
                    if(visible){
                        float w=cosR*loss/(1.f+dist*dist*.081f);
                        if(kind==2)w*=.52f;
                        save_time(dst,len+dist,w);
                    }
                }
                if(len>89.f)break;
                o=p;
                d=unit(add(samples[randstep(&state)&65535u],n));
            }
        }
        for(int i=0;i<212;i++)scope[i]/=(float)ns;
    }
    return last-first;
}
