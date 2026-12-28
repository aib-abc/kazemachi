// Above the Tide. Local shoreline, sailing fleet and terraced paths.
(()=>{
const T=THREE,rad=Math.PI/180;
async function openArchive(key){
 const raw=await realmInflate(await realmBytes('realms/tide-'+key+'.bin'));
 const n=new DataView(raw).getUint32(0,true);
 const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,n)));
 let at=(n+7)&~3;
 return {doc,read(C,len){const a=new C(raw,at,len);at+=(a.byteLength+3)&~3;return a},
   check(){if(at!==raw.byteLength)throw Error('场景数据不完整')}}
}
async function palette(){
 const {doc,read,check}=await openArchive('paint'),out={};
 await Promise.all(Object.entries(doc).map(async([name,size])=>{
  const url=URL.createObjectURL(new Blob([read(Uint8Array,size)],{type:'image/webp'})),img=new Image();
  try{img.src=url;await img.decode()}finally{URL.revokeObjectURL(url)}
  const t=new T.Texture(img);t.flipY=false;t.needsUpdate=true;
  // The material shader receives the unmodified painted sRGB values.
  t.anisotropy=2;out[name]=t;
 }));
 check();return out
}
// Index only surfaces which can support the player. Face indices stay in typed
// arrays shared with the renderer. Do not duplicate the town in the JS heap.
function paths(){
 const bins=new Map(),groups=[];
 const cell=v=>Math.floor(v/3);
 function add(v,f,kind){
   if(!['rock','bone','skull','street','pier','tower','prop','cave','bridge','far'].includes(kind))return;
   const part=groups.length;groups.push([v,f]);
   for(let j=0;j<f.length;j+=3){
     const a=f[j]*3,b=f[j+1]*3,c=f[j+2]*3;
     const x=v[a],z=v[a+2],u=v[b],w=v[b+2],r=v[c],h=v[c+2];
     const det=(u-x)*(h-z)-(w-z)*(r-x);
     if(Math.abs(det)<(kind==='street'?.027:.082)||Math.max(v[a+1],v[b+1],v[c+1])<.018)continue;
     const lo=cell(Math.min(x,u,r)),hi=cell(Math.max(x,u,r)),top=cell(Math.min(z,w,h)),bottom=cell(Math.max(z,w,h));
     if((hi-lo)*(bottom-top)>580)continue;
     for(let l=lo;l<=hi;l++)for(let m=top;m<=bottom;m++){
       const idx=l*65536+m;
       let bucket=bins.get(idx);
       if(!bucket){bucket=[];bins.set(idx,bucket)}
       bucket.push((part<<18)|j)
     }
   }
 }
 function support(x,z,y=0){
   let floor=.022,ceiling=Infinity;
   const list=bins.get(cell(x)*65536+cell(z));
   if(list)for(let item of list){
     const g=groups[item>>>18],v=g[0],f=g[1],j=item&262143;
     const a=f[j]*3,b=f[j+1]*3,c=f[j+2]*3;
     const X=v[a],Z=v[a+2],u=v[b]-X,w=v[b+2]-Z,r=v[c]-X,h=v[c+2]-Z;
     const det=u*h-w*r,alpha=((x-X)*h-(z-Z)*r)/det;
     if(alpha<0||alpha>1)continue;
     const beta=(u*(z-Z)-w*(x-X))/det;
     if(beta<0||alpha+beta>1)continue;
     const height=v[a+1]*(1-alpha-beta)+v[b+1]*alpha+v[c+1]*beta;
     if(height<y+.355)floor=Math.max(floor,height);
     else ceiling=Math.min(ceiling,height)
   }
   return {floor,ceiling}
 }
 return {add,support}
}
// Natural cubic interpolation matches the seven channels in trajectory.py,
// including unwrapped headings, bank, altitude and vertical field of view.
function lens(points){
 const n=points.length;
 const second=Array.from({length:7},(_,channel)=>{
   const c=new Float64Array(n),d=new Float64Array(n),i=channel+1;
   for(let j=1;j<n-1;j++){
     const a=points[j-1],b=points[j],f=points[j+1],L=b[0]-a[0],R=f[0]-b[0];
     const pivot=2*(L+R)-L*c[j-1];
     c[j]=R/pivot;d[j]=(6*((f[i]-b[i])/R-(b[i]-a[i])/L)-L*d[j-1])/pivot
   }
   for(let j=n-2;j>0;j--)d[j]-=c[j]*d[j+1];
   return d
 });
 return seconds=>{
   let k=0;while(k<n-2&&points[k+1][0]<seconds)k++;
   const left=points[k],right=points[k+1],gap=right[0]-left[0],t=(seconds-left[0])/gap,a=1-t;
   return second.map((v,j)=>a*left[j+1]+t*right[j+1]+gap*gap/6*((a*a*a-a)*v[k]+(t*t*t-t)*v[k+1]))
 }
}
const stops=[null,
 [['天门望城',14.48],['云上海湾',3.1],['浪尖双帆',21.3],['港湾全景',26.5],['铜钟回声',37.6],['红瓦与山城',44],['钟楼背光',50.7],['回望巨拱',58]],
 [['龙脊长堤',8.35],['肋间掠水',22.3],['迎风入港',13.25],['潮穴',31.88],['瞳中白帆',37.82],['白垩外岬',43.41],['暮帆归港',49.31],['小镇上空',58.6]],
 [['花巷见帆',22.94],['百家屋顶',4.87],['晾衣巷',10.96],['石廊',15.7],['紫藤下阶',27.2],['远眺骨桥',30.48],['出海口',32.84],['回看山城',55.2]],
 [['白阶望海',35.6],['双牙海湾',6.69],['进港',10.4],['逆风上阶',19.28],['教堂俯瞰',25.9],['帆影与花',39],['海面低飞',46.38],['云端回首',58.7]],
 [['洞中见龙',22.46],['暗河光井',3.8],['地底蓝湾',11.26],['迎风出洞',25.84],['近身振翼',29.17],['三桅船',34.87],['穿海蚀门',43.51],['飞上群岛',55.78]]
];
const arenas=[null,[0,0,-86,90,18],[5,0,-87,0,15],[0,0,-131,90,15],[-9,0,-145,90,15],[0,0,-52,0,15]];
window.tideWorld=async function(id,k,s){
 const which=Number(id.slice(4)),[pack,paints,score]=await Promise.all([
   openArchive(which),palette(),realmBytes('realms/tide-score'+which+'.bin')
 ]);
 const {doc:h,read,check}=pack,ground=paths(),track=lens(h.rail),boats=[],pieces=[];
 for(const [name,kind,n,ct,lo,span,params] of h.meshes){
   const g=new T.BufferGeometry();
   const q=read(Uint16Array,3*n),v=new Float32Array(3*n),norm=read(Int8Array,n*3),st=read(Int16Array,n*2);
   const uv=new Float32Array(n*2),tint=read(Uint8Array,n*3),code=read(Uint8Array,n),ix=read(Uint16Array,ct);
   for(let j=0;j<n;j++){
     v[j*3]=lo[0]+span[0]*q[j]/65535;
     v[j*3+1]=lo[1]+span[1]*q[j+n]/65535;
     v[j*3+2]=lo[2]+span[2]*q[j+n*2]/65535;
     uv[j*2]=st[j]/1024;uv[j*2+1]=st[j+n]/1024
   }
   for(let j=1;j<ct;j++)ix[j]+=ix[j-1];
   g.setAttribute('position',new T.BufferAttribute(v,3));
   g.setAttribute('normal',new T.BufferAttribute(norm.slice(),3,true));
   g.setAttribute('uv',new T.BufferAttribute(uv,2));
   g.setAttribute('tint',new T.BufferAttribute(tint.slice(),3,true));
   g.setAttribute('ink',new T.BufferAttribute(code.slice(),1));
   g.setIndex(new T.BufferAttribute(ix.slice(),1));
   g.computeBoundingSphere();
   ground.add(v,g.index.array,kind);pieces.push([g,name,kind,params]);
 }
 const packed=read(Uint8Array,2*2048*2048),depth=new Uint8Array(packed.length);
 for(let j=0;j<packed.length/2;j++){depth[j*2]=packed[j];depth[j*2+1]=packed[j+packed.length/2]}
 const shore=read(Uint8Array,1024*1024).slice();check();
 const light=tideLight(k,s,h,paints,depth,shore,which);
 for(let [g,name,kind,params] of pieces){
   let obj=new T.Mesh(g,light.land);
   obj.name='tide/'+kind+'/'+name;
   if(kind==='boat')boats.push([obj,params]);
   else{obj.matrixAutoUpdate=false;obj.updateMatrix()}
   k.root.add(obj)
 }
 for(let row of h.obstacles)k.block(...row);
 const dragon=which===5?await tideDragon(k.root):null;
 const times=stops[which].map(r=>r[1]);
 const spots=stops[which].map(([label,t])=>{
   const [x,y,z,heading,elev]=track(t);
   const feet=z-1.5;
   const floor=ground.support(x,-y,feet).floor;
   const onFoot=floor>.18&&Math.abs(feet-floor)<1.35;
   return [label,x,-y,heading,elev,onFoot?floor:Math.max(floor+1.62,feet),!onFoot]
 });
 const scoreUrl=URL.createObjectURL(new Blob([score],{type:'audio/mpeg'}));
 const music=new Audio(scoreUrl);
 function animate(t,runTime=t){
   light.clock.value=runTime;
   for(const [o,[x,y,angle,L,type,speed,seed]] of boats){
     const wave=1.34*runTime+seed,run=speed*t;
     o.position.set(x+Math.cos(angle)*run,-.03+.064*Math.sin(wave)+.026*Math.sin(runTime*2.07+.73*seed),-y-Math.sin(angle)*run);
     o.rotation.set(.022*Math.sin(wave+.784)+.013*Math.cos(2.41*runTime+seed)+(type===1?.07:0),angle+.034*Math.sin(runTime*.377+seed),-.024*Math.cos(.81*wave),'YXZ')
   }
   if(dragon)dragon(runTime%60)
 }
 let t=times[0];
 return {spots,noBatch:true,far:3240,fog:.00135,arena:arenas[which],skyMaterial:light.skyMaterial,
   music,dispose(){music.pause();music.removeAttribute('src');music.load();URL.revokeObjectURL(scoreUrl);light.skyMaterial.dispose()},
   ground:(x,z,y)=>ground.support(x,z,y).floor,surface:ground.support,
   onPlace(i){t=times[i]??times[0];animate(t)},
   update(dt){
     t+=dt;
     const sailing=60-Math.abs(t%120-60);
     animate(sailing,t)
   },
   flight(sec,cam){
     const [x,y,z,yaw,pitch,bank,fov]=track(sec);
     cam.position.set(x,z,-y);
     cam.rotation.set(pitch*rad,-yaw*rad,-bank*rad,'YXZ');
     cam.fov=fov*(cam.aspect>1.2?.775:1);cam.updateProjectionMatrix();cam.updateMatrixWorld();
     animate(sec)
   }};
};
})();
