// Metric geometry, material palettes, static sector batching, surfaces and world extensions.
(() => {
const T=THREE,pi=Math.PI,clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),V=T.Vector3;
const hash=(x,z,s=0)=>{let i=Math.imul(x,374761393)+Math.imul(z,668265263)+s|0;i=Math.imul(i^(i>>>13),1274126177);return ((i^(i>>>16))>>>0)/4294967296};
const rng=s=>()=>((s=(Math.imul(1664525,s)+1013904223)>>>0)/4294967296);
function tex(w,h,fn){
 let c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);
 let m=new T.CanvasTexture(c);m.colorSpace=T.SRGBColorSpace;m.wrapS=m.wrapT=T.RepeatWrapping;m.anisotropy=2;return m
}
function batch(group,sector=55){
 let bags=new Map(),taken=[],drop=new Set(),used=new Set();
 group.updateMatrixWorld(true);let inverse=group.matrixWorld.clone().invert();
 function scan(o){
  if(o.userData.live||!o.visible)return;
  if(!o.isMesh||Array.isArray(o.material)||o.isInstancedMesh||o.isSkinnedMesh){o.children.forEach(scan);return}
  let m=o.material,g=o.geometry;
  if(m.transparent||m.isShaderMaterial||m.userData.keep||!g.attributes.position||o.userData.fx||m.userData.spray)return;
  let vc=!m.map&&!m.emissive?.getHex()&&!m.userData.glow&&!m.alphaTest&&(m.isMeshLambertMaterial||m.isMeshBasicMaterial);
  const mo=new T.Matrix4().multiplyMatrices(inverse,o.matrixWorld),p=mo.elements;
  let tag=(vc?m.type+'-'+m.side:m.uuid)+'|'+(m.map||!vc?'':Math.floor(p[12]/sector+.5)+','+Math.floor(p[14]/sector+.5));
  if(!bags.has(tag))bags.set(tag,{vc,list:[],m});
  bags.get(tag).list.push([g,mo,m]);taken.push(o);drop.add(g);
 }
 scan(group);
 let ink=new Map();
 for(let {vc,list,m} of bags.values()){
  let n=0,l=0;
  for(let [g] of list){let q=g.attributes.position.count;n+=q;l+=g.index?g.index.count:q}
  let pos=new Float32Array(n*3),normal=new Float32Array(n*3),uv=m.map?new Float32Array(n*2):null;
  let col=vc||m.vertexColors?new Float32Array(n*3):null,idx=n>65535?new Uint32Array(l):new Uint16Array(l);
  let b=0,f=0;
  for(let [g,mo,mat] of list){
   let a=g.attributes,src=a.position.array,nrm=a.normal?.array,co=a.color?.array,u=a.uv?.array,count=a.position.count;
   let M=mo.elements,N=new T.Matrix3().getNormalMatrix(mo).elements,rev=mo.determinant()<0;
   for(let i=0;i<count;i++){
    let j=3*i,k=(b+i)*3,x=src[j],y=src[j+1],z=src[j+2];
    for(let d=0;d<3;d++) pos[k+d]=M[d]*x+M[4+d]*y+M[8+d]*z+M[12+d];
    if(nrm){x=nrm[j];y=nrm[j+1];z=nrm[j+2];let X=N[0]*x+N[3]*y+N[6]*z,Y=N[1]*x+N[4]*y+N[7]*z,Z=N[2]*x+N[5]*y+N[8]*z,L=Math.hypot(X,Y,Z)||1;normal[k]=X/L;normal[k+1]=Y/L;normal[k+2]=Z/L}else normal[k+1]=1;
    if(col){col[k]=mat.color.r*(co?.[j]??1);col[k+1]=mat.color.g*(co?.[j+1]??1);col[k+2]=mat.color.b*(co?.[j+2]??1)}
    if(uv&&u){uv[2*(b+i)]=u[i*2];uv[2*(b+i)+1]=u[i*2+1]}
   }
   let e=g.index?.array,len=e?e.length:count;
   for(let i=0;i<len;i+=3){idx[f++]=b+(e?e[i]:i);idx[f++]=b+(e?e[i+(rev?2:1)]:i+(rev?2:1));idx[f++]=b+(e?e[i+(rev?1:2)]:i+(rev?1:2))}
   b+=count
  }
  let geom=new T.BufferGeometry();for(let [key,v,d] of [['position',pos,3],['normal',normal,3],['uv',uv,2],['color',col,3]])if(v)geom.setAttribute(key,new T.BufferAttribute(v,d));
  geom.setIndex(new T.BufferAttribute(idx,1));
  if(vc){
   let id=m.type+m.side;
   if(!ink.has(id))ink.set(id,new (m.isMeshLambertMaterial?T.MeshLambertMaterial:T.MeshBasicMaterial)({vertexColors:true,side:m.side}));
   m=ink.get(id)
  }
  let o=new T.Mesh(geom,m);group.add(o);o.castShadow=o.receiveShadow=!m.isMeshBasicMaterial;
 }
 for(let o of taken)o.removeFromParent();
 function trim(g){for(let i=g.children.length-1;i>=0;i--){let c=g.children[i];if(c.isGroup&&!c.userData.live){trim(c);if(!c.children.length)c.removeFromParent()}}}
 trim(group);group.traverse(o=>{if(o.isMesh&&o.material.userData?.spray){o.castShadow=true;o.receiveShadow=true}});
}
function artTextures(){
 if(window.kazePlates?.wall0){const palette={};for(let [key,plate] of Object.entries(window.kazePlates))if(plate[0]===-1){const t=new T.Texture(plate[4]);t.needsUpdate=true;t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=T.SRGBColorSpace;t.anisotropy=2;let leaves=["green","pine","gold","pink","maple","willow"].includes(key),m=palette[key]=new T.MeshLambertMaterial({map:t,side:leaves?T.DoubleSide:T.FrontSide,alphaTest:leaves?.42:0});if(leaves)m.userData.foliage=1;if(/^wall[0-9]/.test(key))m.userData.windows=1}return palette}
 let r=rng(3344),set={};
 for(let k=0;k<8;k++){
  const map=tex(512,384,(c,w,h)=>{
   let light=['#eee2ce','#f3f0e5','#b7c7c2','#ebc09d','#695247','#fff7e1','#c5d3d7','#8ca7b4'][k], dark=k===4?'#211f24':'#435261';
   const rect=(s,x,y,a,b)=>{c.fillStyle=s;c.fillRect(x,y,a,b)};
   rect(light,0,0,w,h);for(let i=0;i<h;i+=k===4?37:20){rect('#5d576420',0,i,w,1);rect('#fffbe646',0,i+2,w,1)}
   let ct=k>=6?4:k===4?4:2;
   for(let j=0;j<ct;j++){
    let a=(w-24)/ct,b=a-(k>=6?8:35),x=13+j*a+(a-b)*.5,y=k>=6?36:74,d=k>=6?278:201;
    let glass=c.createLinearGradient(x,y,x+b/3,y+d);glass.addColorStop(0,'#27465c');glass.addColorStop(.61,r()<.45?'#6189a2':'#57758e');glass.addColorStop(1,'#abcadd');
    rect('#39405233',x-3,y-2,b+8,d+19);rect(dark,x-5,y-5,b+10,d+11);rect(glass,x,y,b,d);
    if(r()>.35||k===4){
     let color=['#f7f6ec93','#e8edf1a1','#dfd6caae','#f1d8c399'][j%4];
     for(let side of [-1,1]){
      let width=b*(.13+r()*.19),sx=side<0?x:x+b-width;
      rect(color,sx,y,width,d);for(let q=0;q<width;q+=7)rect('#54586922',sx+q,y,2,d)
     }
    }
    if(k<6)rect(dark,x+b*.5-3,y,6,d);
    if(k===4)for(let m=7;m<b;m+=10)rect('#402f27',x+m,y,4,d);
    rect(dark,x,y+d*.24,b,4);rect('#fffbe5ae',x-8,y+d+3,b+16,4);
    rect('#29324832',x,y,b,d*.12);
    if(k<6){rect('#2b334144',x-16,y-23,b+32,13);rect('#465458',x-14,y-24,b+28,6)}
   }
   rect('#23304244',0,0,w,21);rect('#71695c',0,h-10,w,10);rect('#f8f8f4b0',0,h-16,w,5)
  });
  let mat=new T.MeshLambertMaterial({map});mat.userData.windows=1;set['wall'+k]=mat
 }
 for(let k of ['green','pine','pink','gold','maple','willow']){
  let color={pink:['#b45380','#ef90ac','#ffcfdf','#fff4f7'],green:['#134839','#2c7446','#69a539','#c4da4c'],pine:['#123a31','#135047','#256646','#6e994f'],gold:['#ae561f','#ee8d25','#ffc444','#ffe498'],maple:['#9d3130','#c44521','#ff6739','#ffb048'],willow:['#1c755f','#398b55','#72b657','#b1db7b']}[k];
  let map=window.drawLeaf(k,r,color);
  let m=new T.MeshLambertMaterial({side:T.DoubleSide,map,alphaTest:.42});m.userData.foliage=1;set[k]=m
 }
 for(let type of ['asphalt','sand','turf','wall','stone','tile','earth','cedar','water']){
  let base={asphalt:'#777c82',sand:'#ecd4a2',turf:'#89a957',wall:'#aaa7a3',stone:'#b6b3ab',tile:'#415362',earth:'#c4ac87',cedar:'#90573b',water:'#97daed'}[type];
  let map=tex(512,512,(c,w,h)=>{
   c.fillStyle=base;c.fillRect(0,0,w,h);
   for(let i=0;i<16000;i++){
    c.fillStyle=r()>.5?'#fffad021':'#15344e18';
    c.fillRect(r()*w,r()*h,r()*(type==='cedar'?55:type==='water'?68:3)+1,r()*2+1)
   }
   if(['stone','wall','tile','cedar'].includes(type)){
    let dy=type==='wall'?64:type==='stone'?128:32;
    for(let i=0;i<h;i+=dy){
     c.fillStyle='#20304363';c.fillRect(0,i,w,3);
     c.fillStyle='#fffac04a';c.fillRect(0,i+4,w,2);
     for(let x=type==='tile'?0:i%(dy*2);x<w;x+=type==='tile'?32:dy*2){
      c.fillStyle='#17223444';c.fillRect(x,i,3,dy);c.fillStyle='#f8fbff40';c.fillRect(x+4,i,1,dy)
     }
    }
   }
  });
  set[type]=new T.MeshLambertMaterial({map})
 }
 if(window.savePlate)for(let [key,m] of Object.entries(set))window.savePlate(key,m.map.image,-1,0,m.map.image.width,m.map.image.height);
 return set
}
function newKit(id,seed){
 const root=new T.Group(),mats=new Map(),cache=new Map(),random=rng(seed),palette=artTextures(),obstacles=[],grid=new Map(),waterMats=[],signs=new Map();
 const mat=c=>{if(c?.isMaterial)return c;if(!mats.has(c))mats.set(c,new T.MeshLambertMaterial({color:c}));return mats.get(c)};
 function memo(k,fn){if(!cache.has(k))cache.set(k,fn());return cache.get(k)}
 const facade=avenue();
 const cube=new T.BoxGeometry(),flat=new T.PlaneGeometry();
 function put(g,x,y,z,c,ry=0,rx=0,rz=0,parent=root){let o=new T.Mesh(g,mat(c));o.position.set(x,y,z);o.rotation.set(rx,ry,rz,'YXZ');parent.add(o);return o}
 function box(x,y,z,w,h,d,c,ry=0,rx=0,rz=0,parent=root){let o=put(cube,x,y,z,c,ry,rx,rz,parent);o.scale.set(w,h,d);return o}
 function sheet(x,y,z,w,h,c,ry=0,rx=0){let o=put(flat,x,y,z,c,ry,rx);o.scale.set(w,h,1);return o}
 function ground(x,y,z,w,d,c,pitch=5,ry=0){
  let geom=new T.PlaneGeometry(w,d);let a=geom.attributes.uv;
  for(let i=0;i<4;i++)a.setXY(i,a.getX(i)*w/pitch,a.getY(i)*d/pitch);
  return put(geom,x,y,z,c,ry,-pi/2)
 }
 function ball(x,y,z,a,b,c,col,n=8){let g=memo('b'+n,()=>new T.SphereGeometry(1,n,Math.max(4,n>>1)));let o=put(g,x,y,z,col);o.scale.set(a,b,c);return o}
 function tube(a,b,r,c,n=8,r2=r){
  let d=new V().fromArray(b).sub(new V().fromArray(a)),h=d.length(),key='t'+n+'_'+Math.round(r2/r*100);
  let o=put(memo(key,()=>new T.CylinderGeometry(r2/r,1,1,n)),(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,c);o.scale.set(r,h,r);o.quaternion.setFromUnitVectors(new V(0,1,0),d.normalize());return o
 }
 function block(x,z,w,d,b,t,ry=0){
  const c=Math.cos(ry),s=Math.sin(ry),dx=.5*(Math.abs(w*c)+Math.abs(d*s))+.4,dz=.5*(Math.abs(w*s)+Math.abs(d*c))+.4;
  const q={x,z,w:w/2,d:d/2,b,t,c,s};obstacles.push(q);
  for(let i=Math.floor((x-dx)/8);i<=Math.floor((x+dx)/8);i++)for(let j=Math.floor((z-dz)/8);j<=Math.floor((z+dz)/8);j++){
   let k=i+','+j;if(!grid.has(k))grid.set(k,[]);grid.get(k).push(q)
  }
 }
 function tree(x,y,z,h,type='green',width=1){
  let tall=type==='pine',w=h*width*(tall?.19:.34),m=palette[type]||palette.green;
  let R=rng(hash(Math.floor(x*100),Math.floor(z*100),181)*4294967295);
  let sx=x+h*(R()-.5)*.089,sz=z+h*(R()-.5)*.084;
  tube([x,y-.075,z],[sx,y+h*.389,sz],.035*h,0x4f3931,7,.022*h);
  tube([sx,y+h*.389,sz],[x+h*.019,y+h*.766,z],.023*h,0x543e33,6,.008*h);
  if(h>2.7)block(x,z,.041*h,.041*h,y,y+h*.52);
  let branches=root.userData.prefab?3:tall?4:6;
  for(let j=0;j<branches;j++){
   let a=2.4*j+.23+.42*R(),b=(j===0?0:.36+.52*R())*w,xx=x+Math.sin(a)*b,zz=z+Math.cos(a)*b,Y=y+h*(j===0?.895:.65+random()*.12);
   if(tall){Y=y+h*(.5+j*.116);xx=x;zz=z}
   let s=w*(tall?2-j*.29:1.14+random()*.47);
   if(j>0&&!tall&&!root.userData.prefab) {
    let mid=[(sx+xx)*.5+.12*(R()-.5),y+h*.51,(sz+zz)*.5+.137*(R()-.5)];
    tube([sx,y+h*(.304+R()*.12),sz],mid,.014*h,0x473633,5,.01*h);
    tube(mid,[xx,Y,zz],.01*h,0x543d34,4,.004*h)
   }
   for(let k=0;k<4;k++){
    let angle=a+k*1.685,size=s*(.76+.39*R());
    let o=sheet(xx+(R()-.5)*s*.48,Y+(R()-.5)*s*.43,zz+(R()-.5)*s*.48,size,size*(type==='willow'?1.58:tall?1.21:.921),m,angle,k===3?-.78-R()*.41:random()*.83-.71);
    o.rotation.z=(random()-.5)*1.25
   }
   if(type==='willow'&&j)for(let i=0;i<3;i++)sheet(xx+.12*i,Y-h*.27,zz-.2*i,h*.174,h*.57,m,i*1.26,-.09)
  }
 }
 function sign(x,y,z,str,w,h,bg,fg,ry=0,vert=false){
  let k=[str,bg,fg,w/h].join('/');
  if(!signs.has(k)){
   let W=vert?144:512,H=vert?720:Math.round(512*h/w);
   let map=tex(W,H,(c)=>{
    c.fillStyle=bg;c.fillRect(0,0,W,H);c.strokeStyle=fg;c.lineWidth=3;c.strokeRect(6,6,W-12,H-12);c.fillStyle=fg;c.textAlign='center';c.textBaseline='middle';
    c.font='bold '+(vert?Math.min(104,630/str.length):Math.floor(H*.65))+'px "Yu Gothic","Microsoft YaHei",sans-serif';
    if(vert)[...str].forEach((ch,i)=>c.fillText(ch,W*.5,27+(H-54)*(i+.5)/str.length,W*.76));else c.fillText(str,W/2,H*.535,W*.88)
   });signs.set(k,new T.MeshBasicMaterial({map,side:T.DoubleSide}))
  }
  return sheet(x,y,z,w,h,signs.get(k),ry)
 }
 function house(x,y,z,w,d,floors,ry=0,style=0){
  let H=3*floors,flatRoof=style===6||style===7||floors>3,col=[0xf2dec7,0xe1e1db,0xe2ebdc,0xc58f78,0xb18b6d,0xf4ebd7,0xd2d6d5,0x7794a8][style];
  let ax=Math.cos(ry),az=-Math.sin(ry),P=(u,v,l)=>[x+ax*u-az*l,y+v,z+az*u+ax*l], B=(u,v,l,a,b,c,m,rx=0)=>box(...P(u,v,l),a,b,c,m,ry,rx);
  B(0,H/2,0,w-.035,H,d-.035,col);
  block(x,z,w-.035,d-.035,y,y+H+.09,ry);
  const wall=palette['wall'+style];
  let alt=rng(99883+Math.floor(x*3289+z*1573+y*230+style*563));
  const theme=Math.floor(alt()*8);
  let upscale=flatRoof&&!root.userData.prefab;
  for(let j=0;j<4;j++){
   let a=ry+j*pi/2,W=j%2?d:w,L=(j%2?w:d)*.5,n=Math.max(1,Math.round(W/6));
   if(!upscale){
    let g=new T.PlaneGeometry(W,H),uv=g.attributes.uv;
    for(let i=0;i<4;i++)uv.setXY(i,uv.getX(i)*n,uv.getY(i)*floors);
    put(g,x+L*Math.sin(a),y+H/2,z+L*Math.cos(a),wall,a)
   }else{
    for(let layer=0;layer<floors;layer++)for(let u=0;u<n;u++){
      let offset=W*((u+.5)/n-.5),v=theme*4+Math.floor(alt()*4);
      let ob=put(facade.floors[v],x+L*Math.sin(a)+offset*Math.cos(a),y+layer*3+1.5,z+L*Math.cos(a)-offset*Math.sin(a),facade.elevation,a);
      ob.scale.set(W/n+.006,3.002,1)
    }
   }
  }
  if(upscale){
   let c=[0x839098,0xe0d6c0,0xd3cec8,0xe2c2a4,0xb7bab5,0xa1a8ad,0xffedd8,0xbfb3a3][theme];
   for(let s of [-1,1]){
    B(0,H+.216,s*(d*.5-.116),w,.272,.215,c);
    B(s*(w*.5-.104),H+.216,0,.211,.27,d,c);
    for(let a of [-1,1])B(a*w*.498,H*.5,s*d*.498,.203,H,.203,c)
   }
   if(theme===1||theme===6||theme===7){
    for(let layer=1;layer<floors;layer++){
     B(0,layer*3+.081,d*.5+.372,w+.063,.226,.785,c);
     B(0,layer*3+.589,d*.5+.734,w,.701,.091,c);
     B(0,layer*3+1.089,d*.5+.735,w+.043,.078,.116,0x69777f)
    }
    for(let i=0;i<4;i++)B(w*(i/3-.5)*.989,H*.5,d*.5+.342,.159,H,.705,c)
   }else{
    for(let j=1;j<floors;j+=theme===2?1:3)B(0,j*3+.046,0,w+.248,.134,d+.26,c);
    for(let s of [-1,1])B(w*.48*s,H*.5,d*.5+.114,.086,H,.095,0x647274)
   }
   if(alt()<.73){
    const X=-w*.192,Z=-d*.292;
    for(let s of [-1,1])B(X+s*.548,H+.49,Z,.102,.92,1.26,0x586a72);
    B(X,H+.964,Z,1.597,.106,1.48,0x66757d);
    tube(P(X,H+1.01,Z),P(X,H+2.28,Z),.634,0xd7d1c5,10);
    for(let i of [1.08,1.67,2.26])tube(P(X,H+i,Z),P(X,H+.049+i,Z),.66,0x707879,10)
   }
   if(alt()<.74){
    let s=alt()>.5?1:-1,l=2.6+alt()*3;
    B(w*s*.391,H+l/2,d*.31,.065,l,.066,0x4a5965);
    for(let j=0;j<4;j++)B(w*s*.391,H+l-.3-j*.21,d*.31,.89-.082*j,.037,.056,0x394455)
   }
  }
  B(0,.158,0,w+.09,.32,d+.09,0x87877f);
  B(0,H-.06,0,w+.27,.197,d+.24,0x5d6669);
  if(flatRoof){
   B(0,H+.02,0,w+.175,.141,d+.18,0xb6b5ae);
   B(w*.22,H+.801,-d*.148,2.18,1.61,2.3,0x878b8a);
   B(w*.22,H+1.622,-d*.148,2.35,.12,2.49,0x454e56);
   B(-w*.22,H+.37,d*.136,1.74,.7,1.39,0xbbbbb5)
  }else{
   let pitch=.32,run=d*.5+.38,rise=run*Math.tan(pitch);
   let rColor=[0x384c5d,0x3e555c,0x74473c,0x41484a,0x455461,0x485366][style];
   for(let j of [-1,1]){
    let o=B(0,H+rise*.5,j*run*.5,w+.74,.138,run/Math.cos(pitch)+.06,palette.tile,j*pitch);
    B(0,H+.004,j*run,w+.86,.13,.112,rColor);
    let geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute([-d*.5,0,0,d*.5,0,0,0,rise,0],3));geo.computeVertexNormals();
    put(geo,...P(j*w*.5,H,0),col,ry+j*pi*.5)
   }
   B(0,H+rise+.079,0,w+.86,.181,.193,rColor)
  }
  let u=w*.262;B(u,1.148,d*.5+.066,1.288,2.31,.121,0x484347);B(u,1.139,d*.5+.144,1.109,2.206,.05,style===4?0x6e4d36:0x795847);
  B(u+.15,1.59,d*.5+.179,.45,.742,.034,0x8ba3ac);B(u-.39,1.012,d*.5+.19,.075,.32,.046,0xd8b77d);
  B(u,2.47,d*.5+.32,1.88,.102,.87,0x555960,.101);
  B(u,.083,d*.5+.278,1.663,.169,.69,0xb5b0a2);
  if(root.userData.prefab)return;
  if(style===5){
   let label=['珈琲 とき','青葉書房','風見青果','みなと食堂','花と風','日和薬局'][Math.floor(random()*6)];
   B(0,2.898,d*.5+.34,w*.91,.761,.257,0x494440);sign(...P(0,2.91,d*.5+.478),label,w*.891,.701,random()<.45?'#287478':'#a84437','#ffefce',ry);
   for(let i=0;i<10;i++)B(w*(i-4.5)*.092,2.38,d*.5+.618,w*.092,.106,1.358,i%2?0xf3e8ca:0xcc634d,.24)
  }else if(floors>1){
   let X=-w*.127;if(flatRoof)return;
   B(X,3.085,d*.5+.293,w*.63,.135,.821,0xa3a19b);B(X,3.933,d*.5+.68,w*.627,.063,.084,0x525961);
   for(let i=0;i<=12;i++)B(X+w*.052*(i-6),3.5,d*.5+.68,.035,.838,.035,0x636870)
  }
  if(style<6){
   B(-w*.461,H*.5,d*.5+.084,.074,H,.07,0x646463);
   B(-w*.29,.497,d*.5+.239,.92,.718,.461,0xd4d0c4);
   B(-w*.272,.53,d*.5+.48,.457,.457,.032,0x68757a);
   for(let i=0;i<6;i++)B(-w*.272,.31+i*.079,d*.5+.5,.50,.031,.029,0xcbc8b7);
   B(-w*.22,H+1.42,0,.044,2.83,.044,0x434958);
   B(-w*.22,H+2.516,0,1.035,.055,.047,0x5a6166)
  }
 }
 function water(x,y,z,w,d,color=0x468e95){
  let m=new T.ShaderMaterial({uniforms:{tone:{value:new T.Color(color)},t:{value:0},light:{value:1},fog:{value:new T.Color(0xaccfec)}},side:T.DoubleSide,vertexShader:`
   varying vec3 p;void main(){vec4 pt=vec4(position,1.);
    #ifdef USE_INSTANCING
    pt=instanceMatrix*pt;
    #endif
    p=(modelMatrix*pt).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
   fragmentShader:`varying vec3 p;uniform vec3 tone,fog;uniform float t,light;
    float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*46172.58);}
    float noise(vec2 p){vec2 u=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(u),hash(u+vec2(1,0)),f.x),mix(hash(u+vec2(0,1)),hash(u+1.),f.x),f.y);}
    void main(){vec3 view=normalize(cameraPosition-p);vec2 a=p.xz*vec2(.7,4.4);float n=noise(a+t*vec2(.29,.56))*.6+noise(a*1.95-t*.56)*.4;
     float s=pow(1.-abs(view.y),2.);vec3 c=mix(tone*.91,fog,s*.84+.12+n*.11);
     c+=vec3(.84,.93,1.)*(smoothstep(.697,.778,n)*.46+smoothstep(.81,.92,n)*1.2);
     c*=light;c=mix(c,fog,smoothstep(60.,237.,length(p-cameraPosition)));
     gl_FragColor=vec4(c,1.);
     #include <colorspace_fragment>
    }`});waterMats.push(m);return sheet(x,y,z,w,d,m,0,-pi/2)
 }
 return {root,box,ball,tube,block,ground,water,waterMats,house,tree,grid,obstacles,palette,random,sign,sheet,mat,tex,THREE:T}
}
window.Land={newKit,batch,rng,hash,tex};
})();
