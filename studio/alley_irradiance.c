/* Two diffuse bounces in the three-dimensional flights. Embree 4 supplies
   triangle intersections. The tables describe a spherical equal-area set
   and independent directions for cosine weighted secondary rays. */
#include <stdint.h>
#include <math.h>
#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API __attribute__((visibility("default")))
#endif
typedef struct { float x,y,z; } V;
typedef struct __attribute__((aligned(16))) {
    V position; float near;
    V direction; float time;
    float far; uint32_t mask,id,flags;
    V normal; float u,v;
    uint32_t prim,geom,inst[36];
} Query;
typedef void (*Cast)(void*,Query*,void*);
static inline V v3(float a,float b,float c){return (V){a,b,c};}
static inline V add(V a,V b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline V sub(V a,V b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V scale(V a,float s){return v3(a.x*s,a.y*s,a.z*s);}
static inline V product(V a,V b){return v3(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V unit(V a){return scale(a,1.f/sqrtf(fmaxf(1.e-23f,dot(a,a))));}
static inline float keep(float x){return fminf(1.f,fmaxf(0.f,x));}
static inline float fall(float a){a=keep(a);return a*a*(3.f-2.f*a);}
static inline void ray(Query *r,V p,V d,float len){
    r->position=p;r->near=.017f;r->direction=d;r->time=0.f;r->far=len;
    r->mask=0xffffffffu;r->id=0;r->flags=0;r->prim=0xffffffffu;r->geom=0xffffffffu;
}
static inline float visible(void*scene,Cast test,V p,V n,V sun){
    float amt=dot(n,sun);
    if(amt<=.012f)return 0.f;
    Query light;
    ray(&light,p,sun,247.f);
    test(scene,&light,0);
    if(light.far<=0.f)return 0.f;
    return amt;
}
static inline V face(Query*r){
    V n=unit(r->normal);
    return dot(n,r->direction)<0.f?n:scale(n,-1.f);
}
static inline float fade(float t){return 1.f-fall((t-13.f)/15.f);}
static inline float energy(V c){return .283f*c.x+.606f*c.y+.111f*c.z;}
static inline unsigned char pack(float x){return (unsigned char)(255.f*keep(x)+.5f);}
static inline uint32_t randstep(uint32_t *x){
    uint32_t r=*x;r^=r<<13;r^=r>>17;r^=r<<5;*x=r;return r;
}
API int bake(void*scene, Cast cast,Cast test,const V*colors,int length,
   int nx,int ny,int nz,int first,int last,float xlo,float ylo,float zlo,float step,
   float slope,float ambient,const float*roads,const V*dirs,const V*samples,
   const V*sunset,int num,int variant,unsigned char*dst){
    const V sun=sunset[0];
    const V grey=v3(.70f,.84f,1.f);
    int hits=0;
    for(int z=first;z<last;z++)for(int y=0;y<ny;y++){
        float yy=ylo+step*(y+.5f);
        float street=1.627f+slope*(92.f-yy);
        float h=zlo+step*(z+.5f);
        for(int x=0;x<nx;x++){
            V p=v3(xlo+step*(x+.5f),yy,street+h);
            int ix=(z*ny+y)*nx+x;
            unsigned char *out=dst+ix*8;
            float away=fminf(fabsf(roads[y*2]-p.x),fabsf(roads[y*2+1]-p.x));
            if(away>=14.1f)continue;
            float window=(1.f-fall((away-10.6f)/3.47f))*(1.f-fall((h-17.1f)/4.14f));
            if(window<.004f)continue;
            uint32_t state=(0x7100561bu^(uint32_t)ix*0xa511e9b3u)|1u;
            V sum=v3(0,0,0),moment=v3(0,0,0);
            float openness=0.f;
            int group=(ix&31)*num;
            for(int j=0;j<num;j++){
                Query r;
                V d=dirs[group+j];
                ray(&r,p,d,28.f);
                cast(scene,&r,0);
                if(r.geom==0xffffffffu){openness+=1.f;continue;}
                if(r.geom!=0||r.prim>=(uint32_t)length)return -1;
                V n=face(&r);
                V pos=add(add(p,scale(d,r.far)),scale(n,.021f));
                float direct=visible(scene,test,pos,n,sun);
                V incoming=add(v3(direct,direct,direct),scale(grey,ambient*(.6f+.4f*n.z)));
                // First ray is uniform over the sphere. Adding N to a second
                // uniform direction and normalizing gives the diffuse cosine PDF.
                if(variant>=2){
                    V nd=unit(add(samples[randstep(&state)&65535],n));
                    Query next;
                    ray(&next,pos,nd,23.f);
                    cast(scene,&next,0);
                    if(next.geom!=0xffffffffu){
                        if(next.geom!=0||next.prim>=(uint32_t)length)return -2;
                        V nn=face(&next);
                        V point=add(add(pos,scale(nd,next.far)),scale(nn,.019f));
                        float light=visible(scene,test,point,nn,sun);
                        incoming=add(incoming,scale(colors[next.prim],fade(next.far)*light));
                    }
                }
                V power=scale(product(colors[r.prim],incoming),fade(r.far));
                sum=add(sum,power);
                moment=add(moment,scale(d,energy(power)));
            }
            float mag=energy(sum);
            V m=scale(moment,1.f/fmaxf(.0001f,mag));
            sum=scale(sum,window/(float)num);
            out[0]=pack(sqrtf(sum.x));out[1]=pack(sqrtf(sum.y));out[2]=pack(sqrtf(sum.z));
            out[3]=pack(openness/(float)num);
            out[4]=pack(.5f+.5f*m.x);out[5]=pack(.5f+.5f*m.y);out[6]=pack(.5f+.5f*m.z);
            out[7]=pack(window);
            ++hits;
        }
    }
    return hits;
}
