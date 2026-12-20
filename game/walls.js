// City reader, terrain and routes adapted from the supplied Windward Citadel (aib-abc, MIT).
window.wallWorld=async function(id,k,s){
'use strict';
const {sin,cos,atan2,hypot,PI,min,max,abs}=Math, clamp=(x,a,b)=>max(a,min(x,b));
const scene=k.root,V=THREE.Vector3,things=[],moving=[],materials=new Map(),spots=[],houses=[],guns=[];
let carriage;
const expanded=id==='citadel',farm=expanded||id==='wheat';
function surface(name){
 if(materials.has(name))return materials.get(name);
 const glow=name==='灯芯',river=name==='河水';
 const m=new THREE.MeshLambertMaterial({vertexColors:true,flatShading:true,side:THREE.DoubleSide,
   emissive:glow?0xffbd5a:river?0x0f4055:0x060608,color:river?0x97e1ff:0xffffff});
 materials.set(name,m);return m
}
const destinations=[
 ['红瓦长街','穿过旗帜与挑檐，抬头看北门上方的金轮。',[-.72,90.35,2.45],[1,202,24]],
 ['屋脊之上','越过钟楼，俯瞰街坊和城门。',[-39,36,24.5],[-4,158,35],1],
 ['麦香工坊','橱窗、秤砣与清早出炉的面包。',[9.32,114.05,1.68],[14,113,1.68]],
 ['泉水广场','沿双弧廊向北，可以步入教堂。',[59,48,2.5],[56,69,8]],
 ['星顶礼堂','中殿深处有烛光和一扇玫瑰窗。',[56,71.2,1.89],[56,85,5.55]],
 ['水磨石桥','听河水从粮仓的檐下流过。',[-3.1,-45.94,4.02],[4.3,-59,3.1],1],
 ['运河西埠','从码头望向对岸的候船廊。',[4.1,-168,2.59],[-7,-178.5,3.26],1],
 ['东岸船坞','木棚、船肋与晾晒的帆布。',[7.3,-176.49,5.43],[15.4,-186,2],1],
 ['风车麦田','城外小径穿过金色麦浪。',[-29,296.5,6.9],[-34,332,16.7]],
 ['北门回望','沿车辙回望高墙和远方的尖塔。',[-30,325,14.51],[-3,221,14],1],
 ['金轮观星台','在北墙看星环与山麓小镇。',[0,217,52.1],[116,705,185]],
 ['云顶石城','东边层叠的石阶上立着一座高城。',[215,0,52.1],[685,100,167]],
 ['辰星大殿','隔着南方的丘陵看大殿。',[0,-217,52.1],[-110,-702,160]],
 ['双层拱渠','沿西墙眺望跨越谷地的高架水道。',[-216,0,52.1],[-685,80,125]],
 ['云间全景','向南飞过风车和环城高墙。',[-112,449,123],[-8,236,55],1],
 ['东郊钟村','沿青田与白杨之间的驿道飞向石城。',[242,5,24],[340,18,16],1],
 ['南麓梯田','从村镇上空看南方教堂的穹顶。',[-24,-248,39],[-80,-366,41],1],
 ['西岭古道','从金色麦田望向拱渠与山城。',[-248,16,35],[-394,40,48],1]
];
// Each of the six exported meshes packs twelve copies of the same painted
// carriage. Split the first copy at the source's geometry boundaries and
// instance its deck, swivel and barrel separately across both circular tracks.
function mountGuns(){
 const T=THREE,base=[],swivel=[],pipes=[],count=72;
 function add(list,geometry,material){
   const mesh=new T.InstancedMesh(geometry,material,count);
   mesh.userData.cannon=true;mesh.receiveShadow=true;mesh.castShadow=true;
   scene.add(mesh);list.push(mesh)
 }
 function part(list,g,material,first,end){
   const geom=new T.BufferGeometry(),c=g.attributes.color,index=[];
   const v=g.attributes.position.array.slice(first*3,end*3);
   geom.setAttribute('position',new T.BufferAttribute(v,3));
   geom.setAttribute('color',new T.BufferAttribute(c.array.slice(first*4,end*4),4,c.normalized));
   const ix=g.index.array;
   for(let i=0;i<ix.length/12;i+=3){
     if(ix[i]>=first&&ix[i]<end)index.push(ix[i]-first,ix[i+1]-first,ix[i+2]-first)
   }
   geom.setIndex(index);geom.applyMatrix4(carriage.matrix);geom.translate(-7.4,-50.36,214.5);
   if(list===pipes){
     // Remove the fixed upward tilt baked into the original mesh.
     geom.translate(0,-1.55,0);geom.rotateX(Math.atan(.115))
   }
   add(list,geom,material)
 }
 for(const [g,m] of carriage.parts){
   if(g.attributes.position.count===104*12){
     part(base,g,m,0,56);part(swivel,g,m,56,104)
   }else if(g.attributes.position.count===664*12){
     part(base,g,m,0,328);part(swivel,g,m,328,384);part(pipes,g,m,384,664)
   }
   g.dispose()
 }
 carriage=null;
 // Raise the mount above the parapet. Copper bands mark the moving assembly.
 const profile=[[.9,.92],[.92,1.01],[.87,1.08],[.76,1.1],[.74,1.18],[.67,1.2],
  [.63,1.72],[.75,1.76],[.75,1.86],[.83,1.9],[.83,2.07],[.76,2.07]];
 const collar=new T.LatheGeometry(profile.map(v=>new T.Vector2(...v)),20);
 const paint=[];
 for(let i=0;i<collar.attributes.position.count;i++){
   let j=i%profile.length;
   paint.push(...([3,4,7,8].includes(j)?[.72,.37,.085]:[.072,.089,.117]))
 }
 collar.setAttribute('color',new T.Float32BufferAttribute(paint,3));
 add(base,collar,surface('锻铁'));
 const mat=new T.Matrix4(),tip=new V(),target=new V();
 const set=(arr,i)=>{for(const o of arr){o.setMatrixAt(i,mat);o.instanceMatrix.needsUpdate=true}};
 for(let i=0;i<count;i++){
   // Same order and placement on every city map and both LAN peers.
   const n=(Math.floor(i/2)+2)%36,j=i%2,angle=-n*PI/18;
   const x=(j?-7.4:7.4)+4*sin(n*7),r=j?219.5:214.5;
   const pos=new V(x*cos(angle)-r*sin(angle),50.36,-x*sin(angle)-r*cos(angle));
   mat.makeRotationY(angle+j*PI).setPosition(pos);set(base,i);
   // Pick a nearby visible roof in the inner district as the initial aim point.
   const preferred=pos.clone().multiplyScalar(.42);preferred.y=7;
   let best=Infinity;
   for(const box of houses){
     const p=box.getCenter(tip),score=p.distanceToSquared(preferred);
     if(score<best){best=score;target.copy(p);target.y=box.max.y-2}
   }
   const yaw=atan2(target.x-pos.x,pos.z-target.z),run=hypot(target.x-pos.x,target.z-pos.z);
   const pitch=Math.atan2(target.y-pos.y-2.7+5.5*(run/67)**2,run);
   function aim(yaw,pitch,recoil=0){
     const slide=.32*clamp(recoil,0,1),pivot=tip.set(pos.x,pos.y+2.7,pos.z);
     mat.makeRotationY(PI-yaw).setPosition(pos.x,pos.y+1.15,pos.z);set(swivel,i);
     mat.makeRotationFromEuler(new T.Euler(-pitch,PI-yaw,0,'YXZ')).setPosition(pivot);
     const e=mat.elements;
     e[12]-=slide*e[8];e[13]-=slide*e[9];e[14]-=slide*e[10];set(pipes,i);
     return new V(0,0,2.61).applyMatrix4(mat)
   }
   guns.push({pos,yaw,pitch,aim});aim(yaw,pitch)
 }
}
function importModel(buf,distant){
 const dv=new DataView(buf),size=dv.getUint32(12,true),start=28+size;
 const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,size)));
 const accessor=i=>{
   const a=doc.accessors[i],b=doc.bufferViews[a.bufferView],k={VEC3:3,VEC4:4,SCALAR:1}[a.type];
   const T={5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType];
   return new THREE.BufferAttribute(new T(buf,start+(b.byteOffset||0)+(a.byteOffset||0),a.count*k),k,!!a.normalized);
 };
 const groups=new Map(),curves=new Map();
 for(const a of doc.animations||[])for(const channel of a.channels){
  const node=doc.nodes[channel.target.node],k=channel.target.path;
  if(node.mesh===undefined)continue;
  const sampler=a.samplers[channel.sampler],time=accessor(sampler.input).array,values=accessor(sampler.output).array;
  const frames=k==='rotation'?new THREE.QuaternionKeyframeTrack('q',time,values):new THREE.VectorKeyframeTrack('v',time,values);
  if(!curves.has(node.name))curves.set(node.name,[]);
  curves.get(node.name).push([k,frames.createInterpolant()]);
 }
 for(const n of doc.nodes){
   if(n.camera!=null){
    const mat=new THREE.Matrix4();
    if(n.matrix)mat.fromArray(n.matrix);
    else mat.compose(new V(...n.translation||[0,0,0]),new THREE.Quaternion(...n.rotation||[0,0,0,1]),new V(1,1,1));
    const pos=new V().setFromMatrixPosition(mat),d=new V(0,0,-1).transformDirection(mat);
    if(pos.length()>1)spots.push([n.name.replace(/^[A-Z0-9 ｜]+/,''),pos.x,pos.z,atan2(d.x,-d.z)*180/PI,Math.asin(d.y)*180/PI,pos.y-1.56,true])
   }
   if(n.mesh===undefined)continue;
   const matrix=n.matrix?new THREE.Matrix4().fromArray(n.matrix):new THREE.Matrix4().compose(
     new V(...n.translation||[0,0,0]),new THREE.Quaternion(...n.rotation||[0,0,0,1]),new V(...n.scale||[1,1,1]));
   const key=n.mesh;
   if(!groups.has(key))groups.set(key,[]);
   groups.get(key).push([matrix,n.name]);
 }
 for(const [key,nodes] of groups){
   const mesh=doc.meshes[key],bounds=new THREE.Box3();
   const cart=nodes[0][1].startsWith('壁上炮车');
   if(cart&&nodes[0][1]!=='壁上炮车 01')continue;
   const parts=mesh.primitives.map(p=>{
    const g=new THREE.BufferGeometry();
    g.setAttribute('position',accessor(p.attributes.POSITION));g.setAttribute('color',accessor(p.attributes.COLOR_0));
    g.setIndex(accessor(p.indices));g.computeBoundingBox();g.computeBoundingSphere();bounds.union(g.boundingBox);
    return [g,surface(doc.materials[p.material].name)];
   });
   if(cart){carriage={parts,matrix:nodes[0][0]};continue}
   const batches=new Map();
   for(const [matrix,name] of nodes){
    const box=bounds.clone().applyMatrix4(matrix),p=box.getCenter(new V());
    if(/^(街屋|东街 \d|西街 \d)/.test(name)){
      const a=box.min,b=box.max;
      if(b.x-a.x>1.3&&b.z-a.z>1.3)k.block(p.x,p.z,b.x-a.x-1.26,b.z-a.z-1.26,a.y,b.y-.2);
      houses.push(box);
    }else if(/^(钟楼|山坡村舍|[东西]翼宿舍|主堂|西塔|麦坊 · 人字山墙|农庄 · 悬臂粮仓|风车 · 石塔|东岸船坞 · 修船木棚|西港 · (候船廊|后巷|钟铃仓)|水磨 · (石砌|粮仓))/.test(name)){
      houses.push(box)
    }
    let range=0;
    if(/坡地林带|行道树/.test(name)) range=225;
    if(/野花|路旁山花|风中麦穗|草叶/.test(name))range=58;
    if(/金麦田/.test(name)) range=155;
    if(/麦坊|教堂 · |中殿|交叉穹顶/.test(name))range=60;
    if(/橡木桶|街角灯|果蔬摊|飞沫/.test(name))range=97;
    const sector=nodes.length<5||curves.has(name)?name:[Math.floor(p.x/53),Math.floor(p.z/53),range].join('/');
    if(!batches.has(sector))batches.set(sector,{items:[],range,extent:new THREE.Box3()});
    const group=batches.get(sector);group.items.push([matrix,name]);group.extent.union(box);
   }
   for(const {items,range,extent} of batches.values()){
    const group=new THREE.Group(),[matrix,name]=items[0];
    group.name=name;
    for(const [g,material] of parts){
     if(items.length===1)group.add(new THREE.Mesh(g,material));
     else{
       const inst=new THREE.InstancedMesh(g,material,items.length);
       items.forEach(([m],i)=>inst.setMatrixAt(i,m));inst.computeBoundingSphere();group.add(inst);
     }
    }
    if(items.length===1)matrix.decompose(group.position,group.quaternion,group.scale);
    const movingPart=items.length===1&&curves.has(name);
    if(movingPart)moving.push([group,curves.get(name)]);
    else{group.updateMatrix();group.matrixAutoUpdate=false;}
    for(const o of group.children){
     o.castShadow=!distant&&range!==58&&o.geometry.index.count<125000;
     o.receiveShadow=!distant
    }
    scene.add(group);
    things.push({group,range,center:extent.getCenter(new V()),radius:extent.getSize(new V()).length()/2,distant});
   }
 }
}
const smooth=u=>{u=clamp(u,0,1);return u*u*(3-2*u);};
function level(x,y){
 const r=hypot(x,y);
 if(r<211){
   if(x>50&&x<62&&y>69&&y<88)return .25;
   if(abs(x)<8&&[-163,-107,-43,12].some(c=>abs(y-c)<3.2))return clamp((8-abs(x))/3,0,1)*1.04;
   return .045;
 }
 if(r<223)return 50.36;
 if(y<185||abs(x)>260)return -.33-(r-228)*.01721;
 const a=smooth((r-222)/75),w=smooth(max(abs(x+38)-26,abs(y-333)-42)/35);
 const terrain=5.2+1.65*sin(x*.05+y*.024)+1.7*cos(y*.073)+2.6*sin((x+y)*.028)+.6*sin(y*.2+x*.083)
    +smooth((y-350)/96)*(13+6*sin(x*.052)+4*cos(x*.081+y*.041));
 return (1-w)*5.2+w*((1-a)*(-.035)+a*terrain);
}

async function unpack(label,outer=false){
 const raw=await realmInflate(await realmBytes('realms/wall-'+label+'.bin'));
 importModel(raw,outer)
}
await unpack(farm?'wheat':id);
if(expanded)await unpack('outer',true);
if(carriage)mountGuns();
const route={gate:[0,1],day:[3,5,0],wheat:[8,6,7,2,4,9],citadel:[10,11,12,13,14,15,16,17]}[id];
spots.unshift(...route.map(i=>{
 let [name,,[x,y,h],[x2,y2,h2],fly]=destinations[i];
 return [name,x,-y,atan2(x2-x,y2-y)*180/PI,atan2(h2-h,hypot(x2-x,y2-y))*180/PI,fly?h-1.58:level(x,y),!!fly]
}));
if(id==='wheat')spots.unshift(['风车山坡',-23,-291,-14,-4,10,true]);
if(guns.length){
 const {pos,yaw}=guns[0],x=pos.x-1.64*cos(yaw)-1.32*sin(yaw),z=pos.z-1.64*sin(yaw)+1.32*cos(yaw);
 spots.splice(1,0,['城墙炮位',x,z,yaw*180/PI+.28*180/PI,-6,pos.y,false])
}
function update(dt,t){
 for(const [o,tracks]of moving)for(const [key,curve]of tracks){
   const target=key==='rotation'?o.quaternion:key==='translation'?o.position:o.scale;
   target.fromArray(curve.evaluate(t%(farm?48:26)))
 }
 for(const {group,range,center,radius,distant} of things){
   if(range)group.visible=center.distanceToSquared(s.pos)<(range+radius+max(0,s.pos.y-12))**2;
   else if(distant)group.visible=s.pos.y>21||hypot(s.pos.x,s.pos.z)>150
 }
}
const arena={gate:[0,.05,-110,0,16],day:[57,.05,-46,90,13],wheat:[-32,5.2,-300,90,14],citadel:[0,50.36,-217,90,14]}[id];
return {spots,ground:(x,z)=>level(x,-z),arena,guns,houses,noBatch:true,update,
 far:expanded?2600:1320,fog:expanded?.00096:.00185};
};
