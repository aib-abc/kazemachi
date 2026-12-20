// Swept projectiles use the actual scene meshes, independent of character colliders.
// Chunk bounds belong to geometry, so all instances share a single narrow phase.
window.kazeTrace=function(s){
 const T=THREE,V=T.Vector3,B=T.Box3,M=T.Matrix4,block=128*3;
 const ray=new T.Ray(),a=new V(),b=new V(),c=new V(),hit=new V(),localBox=new B();
 const segment=new B(),worldDelta=new V(),instance=new M(),transform=new M();
 const foliage=/野花|路旁山花|风中麦穗|草叶|金麦田|飞沫|林间草花/;
 let closest,origin,endPoint;
 // No strong reference to a previous map stays alive after a map switch.
 const shapes=new WeakMap(),transforms=new WeakMap(),frames=new WeakMap();

 function shape(g){
   const v=g.attributes.position,index=g.index;
   let info=shapes.get(g);
   if(!info||info.v!==v||info.version!==v.version||info.index!==index||info.idxVersion!==index?.version){
     if(info||!g.boundingBox)g.computeBoundingBox();
     info={v,index,version:v.version,idxVersion:index?.version,box:g.boundingBox,blocks:null};
     shapes.set(g,info)
   }
   return info
 }
 // Only partition large meshes when a segment first reaches their bounding box.
 function partition(info){
   const v=info.v,idx=info.index?.array,n=idx?idx.length:v.count,blocks=[];
   const xyz=v.itemSize===3&&!v.isInterleavedBufferAttribute&&!v.normalized?v.array:null;
   for(let i=0;i<n;i+=block){
     const box=new B(),last=Math.min(n,i+block);
     if(n<=block)box.copy(info.box);
     else if(xyz){
       let x=Infinity,y=Infinity,z=Infinity,X=-Infinity,Y=-Infinity,Z=-Infinity;
       for(let j=i;j<last;j++){
         const pos=(idx?idx[j]:j)*3,u=xyz[pos],w=xyz[pos+1],h=xyz[pos+2];
         if(u<x)x=u;if(u>X)X=u;
         if(w<y)y=w;if(w>Y)Y=w;
         if(h<z)z=h;if(h>Z)Z=h
       }
       box.min.set(x,y,z);box.max.set(X,Y,Z)
     }
     else for(let j=i;j<last;j++)box.expandByPoint(a.fromBufferAttribute(v,idx?idx[j]:j));
     blocks.push(box)
   }
   return info.blocks=blocks
 }
 function collect(o,info,world,i,cannon,candidates){
   let cache=transforms.get(o);
   if(!cache){cache=[];transforms.set(o,cache)}
   let entry=cache[i];
   if(!entry)entry=cache[i]={world:new M(),box:new B(),inv:new M(),o};
   if(entry.info!==info||!entry.world.equals(world)){
     entry.world.copy(world);entry.info=info;
     entry.box.copy(info.box).applyMatrix4(world);
     entry.inv.copy(world).invert()
   }
   entry.cannon=cannon;candidates.push(entry)
 }
 function test(entry){
   const {o,info}=entry;
   const p=ray.origin,d=ray.direction;
   p.copy(origin).applyMatrix4(entry.inv);
   d.copy(endPoint).applyMatrix4(entry.inv);
   localBox.makeEmpty().expandByPoint(p).expandByPoint(d);
   if(!localBox.intersectsBox(info.box))return;
   d.sub(p);
   const length2=d.lengthSq();
   if(!length2)return;
   const v=info.v,idx=info.index?.array,blocks=info.blocks||partition(info);
   const {start,count}=o.geometry.drawRange,stop=Math.min(start+count,idx?idx.length:v.count);
   for(let j=Math.floor(start/block);j*block<stop;j++){
     const bounds=blocks[j];
     if(!localBox.intersectsBox(bounds)||!ray.intersectsBox(bounds))continue;
     const last=Math.min(stop,(j+1)*block);
     for(let k=Math.max(start,j*block);k+2<last;k+=3){
       a.fromBufferAttribute(v,idx?idx[k]:k);
       b.fromBufferAttribute(v,idx?idx[k+1]:k+1);
       c.fromBufferAttribute(v,idx?idx[k+2]:k+2);
       if(!ray.intersectTriangle(a,b,c,false,hit))continue;
       // The local segment fraction survives rotation and non-uniform scaling.
       const t=hit.sub(p).dot(d)/length2;
       if(t>=0&&t<=1+1e-8&&t<closest)closest=Math.min(1,t)
     }
   }
 }
 function solid(m){
   return m&&m.visible&&!m.transparent&&!m.userData.spray&&!m.userData.botanical&&!m.userData.foliage
 }
 function visit(o,cannon,candidates){
   if(!o.visible||o.userData.fx||foliage.test(o.name))return;
   cannon=cannon||!!o.userData.cannon;
   if(o.isMesh&&!o.isSkinnedMesh&&o.geometry.attributes.position&&
      (Array.isArray(o.material)?o.material.some(solid):solid(o.material))){
     const info=shape(o.geometry);
     if(o.isInstancedMesh){
       for(let i=0;i<o.count;i++){
         o.getMatrixAt(i,instance);transform.multiplyMatrices(o.matrixWorld,instance);
         collect(o,info,transform,i,cannon,candidates)
       }
     }else collect(o,info,o.matrixWorld,0,cannon,candidates)
   }
   for(let i=0;i<o.children.length;i++)visit(o.children[i],cannon,candidates)
 }
 return function trace(start,end,ignoreCannon=false){
   const root=s.mapData?.root;
   if(!root||!worldDelta.subVectors(end,start).lengthSq())return null;
   let frame=frames.get(root);
   if(!frame){frame={t:null,candidates:[]};frames.set(root,frame)}
   const candidates=frame.candidates;
   origin=start;endPoint=end;closest=Infinity;
   segment.makeEmpty().expandByPoint(start).expandByPoint(end);
   // A cannon volley and dragon substeps can share a single transform pass.
   if(frame.t!==s.t||!Number.isFinite(s.t)){
     frame.t=s.t;candidates.length=0;
     root.updateWorldMatrix(true,true);visit(root,false,candidates)
   }
   for(let i=0;i<candidates.length;i++){
     const e=candidates[i];
     if(!(ignoreCannon&&e.cannon)&&segment.intersectsBox(e.box))test(e)
   }
   return closest===Infinity?null:start.clone().addScaledVector(worldDelta,closest)
 }
};
