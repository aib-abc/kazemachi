// Tile ring (62 metres) centered at the current cell. Stable world-space seeds survive revisits.
window.endless=function(id,k){
 const T=THREE,hash=Land.hash,templates=[],cells=new T.Group(),bins=[],dw=62;
 cells.userData.live=true;k.root.add(cells);
 let grid=[0,0],last='',biome=id==='garden'||id==='lake',urban=id==='city'||id==='steps';
 const kit=k;
 function prefab(i){
  let before=k.root.children.length,obs=k.obstacles.length,seed=Land.rng(i*449+721),G=new T.Group();
  let origin=k.grid;
  let park=i===4,sea=i===5;
  if(sea){
    k.water(0,-.046,0,62.07,62.07,0x217e99)
  }else{
   k.ground(0,-.021,0,62.073,62.073,park?k.palette.turf:k.palette.asphalt,8);
   for(let a of [-1,1])for(let b of [-1,1]){
    let x=a*15.5,z=b*15.5;
    k.box(x,-.076,z,25.37,.164,25.37,park?0x94a962:0xa7a294);
    if(!park){
     let tall=i===0||i===1,style=tall?6+Math.floor(seed()*2):[0,1,2,4,3][Math.floor(seed()*5)];
     k.house(x,0,z,tall?12+seed()*4:10.5,tall?10+seed()*3:9,tall?3+Math.floor(seed()*10):2,seed()>.5?0:Math.PI,style);
     if(tall&&a*b===1)k.house(x+9.07,0,z+8.85,5.51,5.81,2,0,1);
     if(!tall){
      k.house(x+8.72,0,z-6,5.42,8,2,-Math.PI/2,3);
      k.tree(x+4.76,0,z+8.614,4.728,'green')
     }
     k.box(x,.041,z-b*11.81,25.32,.159,.892,k.palette.stone);
     for(let t=0;t<3;t++)k.box(a*30.95,.013,z-10+t*10,.094,.024,3.87,0xece7d2);
     if(a===1)k.box(x-11.884,3.31,z-11.826,.14,6.621,.14,0x767879)
     k.house(x-8.99,0,z+9.638,5,5.63,2,Math.PI/2,i===1?2:4);
     k.tree(x+9,0,z+(tall?-8:4),4.3+seed()*2.5,'green');
     k.tree(x-9,0,z-8,5+seed()*3,a*b>0?'pink':'green');
     k.box(a*25.7,.011,z,.093,.023,29,0xdedecd)
    }else{
     for(let j=0;j<8;j++)k.tree(x+seed()*21-10,0,z+seed()*21-10,4.7+seed()*6,j%4?'green':i%2?'pine':'pink');
     if(a===1&&b===1)k.house(x,0,z,8.77,6.42,1,0,4)
    }
   }
  }
  let blocks=k.obstacles.splice(obs);
  for(let [key,list] of origin){for(let j=list.length-1;j>=0;j--)if(blocks.includes(list[j]))list.splice(j,1)}
  for(let obj of k.root.children.slice(before))G.add(obj);
  Land.batch(G,300);G.updateMatrixWorld(true);
  const meshes=[];
  G.traverse(o=>{if(!o.isMesh)return;
    let m=new T.InstancedMesh(o.geometry,o.material,121);m.count=0;m.frustumCulled=false;m.userData.proto=o.matrixWorld.clone();m.castShadow=m.receiveShadow=!o.material.isMeshBasicMaterial;cells.add(m);meshes.push(m)
  });
  return {blocks,meshes,sea}
 }
 k.root.userData.prefab=true;for(let i=0;i<6;i++)templates.push((urban?[0,1,2]:biome?[3,4]:id==="town"?[2,3,4]:[2,3,4,5]).includes(i)?prefab(i):null);k.root.userData.prefab=false;
 const pick=(a,b)=>{
   if(id==='coast'&&b<=-3)return templates[5];
   const v=hash(a,b,93523);
   let n=urban?(v>.82?2:v>.41?1:0):biome?(v>.29?4:3):v>.88?4:v>.52?3:2;
   return templates[n]
 };
 const offset=new T.Matrix4(),matrix=new T.Matrix4();
 const turn=(a,b)=>Math.floor(hash(a,b,719812)*4),quarter=Math.PI*.5;
 const volume=new T.Frustum(),ball=new T.Sphere(new T.Vector3(),54),proj=new T.Matrix4();
 function draw(x,z,cam){
  let cx=Math.round(x/dw),cz=Math.round(z/dw),key=cx+','+cz;
  if(cam){
    volume.setFromProjectionMatrix(proj.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));
    key+='|'+Math.floor(cam.rotation.x*19)+','+Math.floor(cam.rotation.y*21)+','+Math.floor(cam.position.y/5)+','+Math.floor(x/4)+','+Math.floor(z/4)+','+cam.aspect+K.weather
  }
  if(key===last)return;last=key;for(let m of cells.children)m.count=0;
  for(let i=-4;i<=4;i++)for(let j=-4;j<=4;j++){
   let a=cx+i,b=cz+j;
   if(Math.abs(a)<=2&&Math.abs(b)<=2||Math.hypot(i,j)>4.62)continue;
   if(cam){
     ball.center.set(a*dw,15,b*dw);
     const range=K.weather==='rain'?215:K.weather==='night'?243:295;
     if(!volume.intersectsSphere(ball)||ball.center.distanceToSquared(cam.position)>range*range)continue
   }
   offset.makeRotationY(turn(a,b)*quarter).setPosition(a*dw,0,b*dw);
   for(let o of pick(a,b).meshes)o.setMatrixAt(o.count++,matrix.multiplyMatrices(offset,o.userData.proto))
  }
  for(let m of cells.children){m.visible=m.count>0;m.instanceMatrix.needsUpdate=true}
 }
 function query(x,z){
  let a=Math.round(x/dw),b=Math.round(z/dw);
  if(Math.abs(a)<=2&&Math.abs(b)<=2)return null;
  let cell=pick(a,b),A=turn(a,b)*quarter,X=x-a*dw,Z=z-b*dw;
  return {x:Math.cos(A)*X-Math.sin(A)*Z,z:Math.sin(A)*X+Math.cos(A)*Z,list:cell.blocks,height:cell.sea?-.046:.01}
 }
 return {draw,query}
};
