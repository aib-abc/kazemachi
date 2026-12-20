// Local FBX meshes retain their own material splits and authored viewpoints.
window.ainWorld=async function(id,k,s){
 const T=THREE,raw=await realmInflate(await realmBytes('realms/ain-'+id+'.bin'));
 const n=new DataView(raw).getUint32(0,true),doc=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,n)));
 let p=4+n;
 function read(C,len){
   const start=p;p+=len*C.BYTES_PER_ELEMENT;
   return start%C.BYTES_PER_ELEMENT?new C(raw.slice(start,p)):new C(raw,start,len)
 }
 const mat=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide,flatShading:true});
 mat.onBeforeCompile=q=>{
   q.vertexShader='attribute float glow; varying float vGlow;\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvGlow=glow;');
   q.fragmentShader='varying float vGlow;\n'+q.fragmentShader.replace('#include <opaque_fragment>',
     'outgoingLight+=diffuseColor.rgb*(vGlow*3.2+'+(id==='labyrinth'?'0.46':'0.125')+');\n#include <opaque_fragment>')
 };
 const castle=id==='castle',cell=castle?6:1.5,tiles=new Map(),floorBase=castle?-180:id==='cabin'?-1.2:0;
 // Index horizontal faces once. Select the nearest surface below the feet,
 // including the suspended bridges, without snapping up to roofs.
 function index(v,tr){
   const tile=x=>Math.floor(x/cell);
   for(let j=0;j<tr.length;j+=3){
     let a=tr[j]*3,b=tr[j+1]*3,c=tr[j+2]*3,x=v[a],z=v[a+2],u=v[b]-x,w=v[b+2]-z,r=v[c]-x,h=v[c+2]-z;
     let det=u*h-w*r;
     if(det>-.002||Math.abs(v[b+1]-v[a+1])>Math.hypot(u,w)||Math.abs(v[c+1]-v[a+1])>Math.hypot(r,h))continue;
     const X=tile(x+Math.max(0,u,r)),Z=tile(z+Math.max(0,w,h));
     for(let i=tile(x+Math.min(0,u,r));i<=X;i++)for(let l=tile(z+Math.min(0,w,h));l<=Z;l++){
       let key=i*65536+l,bucket=tiles.get(key);
       if(!bucket){bucket=[];tiles.set(key,bucket)}
       bucket.push(x,z,u,w,r,h,det,v[a+1],v[b+1]-v[a+1],v[c+1]-v[a+1])
     }
   }
 }
 function ground(x,z,y=0){
   const bucket=tiles.get(Math.floor(x/cell)*65536+Math.floor(z/cell));let floor=floorBase;
   if(bucket)for(let i=0;i<bucket.length;i+=10){
     let u=x-bucket[i],w=z-bucket[i+1],d=bucket[i+6],a=(u*bucket[i+5]-w*bucket[i+4])/d;
     if(a<0||a>1)continue;
     let b=(w*bucket[i+2]-u*bucket[i+3])/d;
     if(b<0||a+b>1)continue;
     let f=bucket[i+7]+a*bucket[i+8]+b*bucket[i+9];if(f>floor&&f<y+.38)floor=f
   }
   return floor
 }
 for(const [len,count,lo,span,name] of doc.chunks){
   const g=new T.BufferGeometry(),src=read(Uint16Array,len*3),rgba=read(Uint8Array,len*4),tri=read(len>65535?Uint32Array:Uint16Array,count);
   const v=new Float32Array(len*3),paint=new Uint8Array(len*3),light=new Uint8Array(len);
   for(let i=0;i<len;i++){
    light[i]=rgba[i*4+3];
    for(let j=0;j<3;j++){let a=i*3+j;v[a]=lo[j]+span[j]*src[a]/65535;paint[a]=Math.round(rgba[i*4+j]**2/255)}
   }
   g.setAttribute('position',new T.BufferAttribute(v,3));g.setAttribute('color',new T.BufferAttribute(paint,3,true));
   g.setAttribute('glow',new T.BufferAttribute(light,1,true));g.setIndex(new T.BufferAttribute(tri.slice(),1));
   g.computeBoundingSphere();index(v,tri);
   const mesh=new T.Mesh(g,mat);mesh.name=name;mesh.receiveShadow=true;mesh.castShadow=!castle&&len<150000;k.root.add(mesh)
 }
 const deg=180/Math.PI;
 const spots=doc.views.map(({name,p,f})=>[name.replace(/^[\d\s|]+/,''),p[0],-p[1],Math.atan2(f[0],f[1])*deg,Math.asin(f[2])*deg,p[2]-1.57,true]);
 const arenas={origin:[0,.1,18,90,14],labyrinth:[0,.1,0,0,15],cabin:[0,.1,15,90,11],castle:[184,3.5,0,-90,15]};
 if(id==='origin')spots.unshift(['广场入口',-9,24,21,12,.06]);
 if(id==='labyrinth')spots.unshift(['青焰长廊',0,12,0,5,.1]);
 if(id==='cabin')spots.unshift(['林间小径',6,19,-17,4,ground(6,19,1)]);
 if(castle){spots[0][1]=38;spots[0][2]=650;spots[0][5]=45;spots.push(['云桥东段',185,0,-90,6,3.5])}
 return {spots,ground,arena:arenas[id],noBatch:true,far:castle?3300:820,fog:castle?.00059:id==='labyrinth'?.014:.003,
   skyColor:id==='labyrinth'?0x183457:undefined}
};
