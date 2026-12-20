// Kōenji Station, after norio/tokyo-platform (MIT). The companion exporter
// bakes the two eras' meshes, platform furniture and artwork without an avatar.
// See NOTICE.md for credits. One unit is one metre. The platform is at y=0.
window.stationWorld=async function(id,k,s){
 'use strict';
 const T=THREE,late=id==='future',surfaces=new Map(),root=k.root;
 const decode=b=>new TextDecoder().decode(b);
 const bitmap=async(src,u=T.RepeatWrapping,v=u,flip=true)=>{
   const image=new Image();image.src=src;await image.decode();
   const tex=new T.Texture(image);
   tex.wrapS=u;tex.wrapT=v;tex.flipY=flip;tex.anisotropy=2;
   tex.colorSpace=T.SRGBColorSpace;tex.needsUpdate=true;return tex
 };
 const tileFiles=JSON.parse(decode(await realmBytes('realms/station-surfaces.bin')));
 await Promise.all(Object.entries(tileFiles).map(async([name,src])=>surfaces.set(name,await bitmap(src))));
 const load=async(label,parent)=>{
   const data=await realmInflate(await realmBytes('realms/station-'+label+'.bin'));
   const size=new DataView(data).getUint32(0,true);
   const h=JSON.parse(decode(new Uint8Array(data,4,size)));
   let p=(size+7)&~3;
   function read(C,n){
     const a=new C(data,p,n);p+=(a.byteLength+3)&~3;return a
   }
   const pages=await Promise.all(h.textures.map(a=>bitmap(...a)));
   for(const part of h.parts){
     const g=new T.BufferGeometry(),n=part.n;
     g.setAttribute('position',new T.BufferAttribute(read(Float32Array,n*3),3));
     g.setAttribute('normal',new T.BufferAttribute(read(Int8Array,n*3),3,true));
     if(part.hasColor)g.setAttribute('color',new T.BufferAttribute(read(Uint8Array,n*3),3,true));
     if(part.hasUV)g.setAttribute('uv',new T.BufferAttribute(read(Float32Array,n*2),2));
     let index;
     if(part.wide)index=read(Uint32Array,part.count);
     else{
       const delta=read(Int16Array,part.count);
       index=n>65535?new Uint32Array(part.count):new Uint16Array(part.count);
       for(let i=0,j=0;i<part.count;i++)index[i]=(j+=delta[i])
     }
     g.setIndex(new T.BufferAttribute(index,1));g.computeBoundingSphere();
     const map=typeof part.map==='string'?surfaces.get(part.map):pages[part.map]||null;
     const color=new T.Color().fromArray(part.color);
     if(typeof part.map==='string')color.multiplyScalar(1.26);
     const mat=new T.MeshLambertMaterial({
       color,vertexColors:part.hasColor,map,side:part.side,
       opacity:part.opacity,transparent:part.transparent,depthWrite:!part.transparent,
       alphaTest:part.cut,polygonOffset:!!part.offset,polygonOffsetUnits:part.offset||0,
       emissiveMap:part.glow?map:null,emissive:part.glow?color:0,
       emissiveIntensity:part.glow*(label==='train'?.39:.31)
     });
     if((part.finish==='groundcover'||part.finish==='crown')&&part.hasUV)mat.userData.foliage=1;
     if(part.glow&&!map&&part.hasColor){
       // The painted luminaires carry their own per-vertex light colour.
       mat.emissive.setHex(0);
       mat.onBeforeCompile=q=>{q.fragmentShader=q.fragmentShader.replace('#include <opaque_fragment>',
         'outgoingLight+=diffuseColor.rgb*.83;\n#include <opaque_fragment>')};
       mat.customProgramCacheKey=()=> 'station-light'
     }
     let mesh;
     if(part.instances){
       mesh=new T.InstancedMesh(g,mat,part.instances);
       mesh.instanceMatrix.array.set(read(Float32Array,part.instances*16));mesh.computeBoundingSphere()
     }else mesh=new T.Mesh(g,mat);
     mesh.castShadow=label!=='train'&&!part.transparent&&part.finish!=='pond'&&part.finish!=='groundcover';
     mesh.receiveShadow=!part.transparent;
     mesh.matrix.fromArray(part.matrix);mesh.matrixAutoUpdate=false;
     parent.add(mesh)
   }
   if(label==='future'){
     const shore=new T.DataTexture(read(Uint8Array,128*1728),128,1728,T.RedFormat);
     shore.minFilter=shore.magFilter=T.LinearFilter;shore.needsUpdate=true;
     const pool=k.water(0,.012,0,8.5,108,0x337784),m=pool.material;
     m.uniforms.shore={value:shore};m.userData.maps=[shore];
     m.fragmentShader='uniform sampler2D shore;\n'+m.fragmentShader.replace('void main(){',`
       void main(){
         vec2 bank=p.xz/vec2(8.5,108.)+.5;
         if(texture2D(shore,bank).r<.51)discard;
       `);
     m.transparent=true;m.depthWrite=false;
     m.fragmentShader=m.fragmentShader.replace('vec4(c,1.)','vec4(c,.57)');
     k.water(-3.75,-.5,0,24.1,359.8,0x24636c)
   }
   if(p!==data.byteLength)throw Error('高圆寺场景资源长度不匹配');
   return h
 };
 const h=await load(id,root);
 for(const {x,z,w,d,height} of h.obstacles)k.block(x,z,w*2,d*2,0,height);
 for(const [x,z,X,Z,y] of h.boxes)k.block((x+X)/2,(z+Z)/2,X-x,Z-z,-7.52,y);
 // Model the solid platforms and canopy, leaving the track ends and
 // surrounding ground fully accessible. A flyer can land on either roof.
 for(let z=-48;z<=48;z+=8)k.block(-12.075,z,.43,.43,0,3.625);
 for(const [x,w,length] of [[0,8.49,108],[-12.075,7.45,112]]){
   k.block(x,0,w,length,-1.79,0);
   k.block(x,0,w-.13,99,3.85,4.11)
 }
 if(!late)for(const x of [-3.9,3.9])k.block(x,0,.1,107.25,0,1.14);
 if(late)k.block(-5.99,-23,2.86,42,-1.2,2.32);
 function ground(x,z,y=0){
   if(Math.abs(z)<=180&&x>=-15.88&&x<=8.34&&y>=-2.14){
     if(Math.abs(x)<4.25&&Math.abs(z)<54||Math.abs(x+12.075)<3.73&&Math.abs(z)<56)return 0;
     return late?-.5:-1.12
   }
   return -7.49
 }
 let train=null,elapsed=0;
 if(!late){
   train=new T.Group();root.add(train);await load('train',train)
 }
 function update(dt){
   elapsed+=dt;
   if(train){
     // 12 carriages on the central line, on the original 58-second loop.
     const front=((elapsed+9.25)%58)*14.85-180;
     train.position.set(-5.99,0,front);train.visible=front<420
   }
 }
 const spots=[
   [late?'百年后的站台':'中央线站台',2.36,10.26,-2.64,-6,0],
   [late?'遗落的车厢':'快速列车',-2.13,5,-19,-4,0],
   [late?'苔痕与藤蔓':'高圆寺站牌',-1.7,-24,169,-1,0],
   ['总武线站台',-10.48,-33,179,-4,0],
   ['站台北端',2,-48.4,177,-3,0],
   [late?'水没的轨道':'铁道远望',-5.2,68,-1,-24,19,true],
   ['高架东街',13.8,8.9,1,-2,-7.49],
   ['西口街道',-23.67,-12,175,-3,-7.49],
   ['高圆寺上空',-31,69,21,-24,37,true]
 ];
 return {spots,ground,update,noBatch:true,far:600,fog:late?.005:.0062,arena:[2.08,0,19,0,14]}
};
